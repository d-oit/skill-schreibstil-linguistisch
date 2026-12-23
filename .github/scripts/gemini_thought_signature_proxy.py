#!/usr/bin/env python3
"""Local OpenAI-compatible proxy for the Gemini API that fills in thought signatures.

Gemini 3 and newer models require a thought signature on every assistant
tool call that is sent back in the conversation history. OpenCode's
OpenAI-compatible transport drops ``extra_content.google.thought_signature``,
so the next request fails with HTTP 400.

Google documents two dummy signatures that skip validation when a trace has
no real signature (FAQ in https://ai.google.dev/gemini-api/docs/thought-signatures):

    "skip_thought_signature_validator" or "context_engineering_is_the_way_to_go"

This proxy forwards requests unchanged, except that assistant tool calls
without a signature get the dummy signature. Real signatures are kept.
"""

from __future__ import annotations

import http.client
import json
import os
import ssl
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

DUMMY_SIGNATURE = "skip_thought_signature_validator"
DEFAULT_UPSTREAM = "https://generativelanguage.googleapis.com"
HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
}


def add_dummy_signatures(payload):
    """Add the dummy thought signature to assistant tool calls that lack one.

    Returns a new payload (the input is not changed) and the number of
    tool calls that were patched.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("messages"), list):
        return payload, 0
    patched_total = 0
    messages = []
    for message in payload["messages"]:
        if not isinstance(message, dict):
            messages.append(message)
            continue
        if message.get("role") not in ("assistant", "model"):
            messages.append(message)
            continue
        tool_calls = message.get("tool_calls")
        if not isinstance(tool_calls, list) or not tool_calls:
            messages.append(message)
            continue
        new_tool_calls = []
        for call in tool_calls:
            if not isinstance(call, dict):
                new_tool_calls.append(call)
                continue
            extra = call.get("extra_content")
            google = extra.get("google") if isinstance(extra, dict) else None
            if isinstance(google, dict) and google.get("thought_signature"):
                new_tool_calls.append(call)
                continue
            call = dict(call)
            extra = dict(extra) if isinstance(extra, dict) else {}
            google = dict(google) if isinstance(google, dict) else {}
            google["thought_signature"] = DUMMY_SIGNATURE
            extra["google"] = google
            call["extra_content"] = extra
            new_tool_calls.append(call)
            patched_total += 1
        message = dict(message)
        message["tool_calls"] = new_tool_calls
        messages.append(message)
    if not patched_total:
        return payload, 0
    payload = dict(payload)
    payload["messages"] = messages
    return payload, patched_total


def patch_request_body(raw: bytes) -> tuple[bytes, int]:
    """Return the patched request body and the number of patched tool calls."""
    if not raw:
        return raw, 0
    try:
        payload = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return raw, 0
    patched, count = add_dummy_signatures(payload)
    if not count:
        return raw, 0
    return json.dumps(patched, ensure_ascii=False, separators=(",", ":")).encode("utf-8"), count


def make_handler(upstream: str):
    parts = urlsplit(upstream)
    upstream_host = parts.hostname or "generativelanguage.googleapis.com"
    upstream_port = parts.port or (443 if parts.scheme == "https" else 80)
    use_tls = parts.scheme == "https"

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "GeminiThoughtSignatureProxy/1.0"

        def log_message(self, fmt, *args):
            message = fmt % args
            if "?" in message:
                # Never write query strings (they can carry the API key) to logs.
                message = message.replace(self.path, self.path.split("?", 1)[0])
            sys.stderr.write("[gemini-proxy] " + message + "\n")

        def _read_body(self) -> bytes:
            if (self.headers.get("Transfer-Encoding") or "").lower() == "chunked":
                chunks = []
                while True:
                    line = self.rfile.readline().strip()
                    size = int(line.split(b";", 1)[0] or b"0", 16)
                    if size == 0:
                        while self.rfile.readline().strip():
                            pass
                        break
                    chunks.append(self.rfile.read(size))
                    self.rfile.read(2)
                return b"".join(chunks)
            length = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(length) if length else b""

        def _forward(self) -> None:
            if self.path.split("?", 1)[0] == "/healthz":
                body = b"ok\n"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            body = self._read_body()
            if self.command in ("POST", "PUT", "PATCH"):
                new_body, patched = patch_request_body(body)
                if patched:
                    self.log_message("added dummy thought signature to %d tool call(s)", patched)
                    body = new_body

            headers = {
                name: value
                for name, value in self.headers.items()
                if name.lower() not in HOP_BY_HOP
            }
            headers["Host"] = parts.netloc or upstream_host
            if body or self.command in ("POST", "PUT", "PATCH"):
                headers["Content-Length"] = str(len(body))

            connection_cls = http.client.HTTPSConnection if use_tls else http.client.HTTPConnection
            kwargs = {}
            if use_tls:
                kwargs["context"] = ssl.create_default_context()
            upstream_conn = connection_cls(upstream_host, upstream_port, timeout=600, **kwargs)
            try:
                upstream_conn.request(self.command, self.path, body=body or None, headers=headers)
                response = upstream_conn.getresponse()
                self.send_response(response.status, response.reason)
                content_length = response.getheader("Content-Length")
                chunked = content_length is None
                for name, value in response.getheaders():
                    if name.lower() in HOP_BY_HOP:
                        continue
                    self.send_header(name, value)
                if chunked:
                    self.send_header("Transfer-Encoding", "chunked")
                else:
                    self.send_header("Content-Length", content_length)
                self.send_header("Connection", "close")
                self.end_headers()
                while True:
                    data = response.read1(65536)
                    if not data:
                        break
                    if chunked:
                        self.wfile.write(b"%x\r\n%s\r\n" % (len(data), data))
                    else:
                        self.wfile.write(data)
                    self.wfile.flush()
                if chunked:
                    self.wfile.write(b"0\r\n\r\n")
                    self.wfile.flush()
                self.close_connection = True
            except Exception as exc:  # noqa: BLE001 - proxy must report upstream failures as HTTP 502
                self.log_message("upstream error: %s", exc)
                try:
                    message = json.dumps({"error": {"message": f"proxy upstream error: {exc}"}}).encode("utf-8")
                    self.send_response(502)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(message)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(message)
                    self.close_connection = True
                except OSError:
                    pass
            finally:
                upstream_conn.close()

        do_GET = _forward
        do_POST = _forward
        do_PUT = _forward
        do_PATCH = _forward
        do_DELETE = _forward
        do_OPTIONS = _forward

    return Handler


def main() -> int:
    host = os.environ.get("GEMINI_PROXY_HOST", "127.0.0.1")
    port = int(os.environ.get("GEMINI_PROXY_PORT", "8787"))
    upstream = os.environ.get("GEMINI_PROXY_UPSTREAM", DEFAULT_UPSTREAM)
    server = ThreadingHTTPServer((host, port), make_handler(upstream))
    server.daemon_threads = True
    sys.stderr.write(f"[gemini-proxy] listening on http://{host}:{port} -> {upstream}\n")
    sys.stderr.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
