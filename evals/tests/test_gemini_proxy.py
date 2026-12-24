"""Acceptance tests for the Gemini thought-signature proxy request patching."""

from __future__ import annotations

import contextlib
import http.client
import importlib.util
import io
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROXY_PATH = Path(__file__).resolve().parents[2] / ".github" / "scripts" / "gemini_thought_signature_proxy.py"


def load_proxy():
    spec = importlib.util.spec_from_file_location("gemini_thought_signature_proxy", PROXY_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


proxy = load_proxy()


class AddDummySignaturesTest(unittest.TestCase):
    def test_adds_dummy_signature_to_unprotected_tool_call(self):
        payload = {
            "messages": [
                {"role": "user", "content": "hi"},
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {"id": "call_1", "type": "function", "function": {"name": "read", "arguments": "{}"}}
                    ],
                },
                {"role": "tool", "tool_call_id": "call_1", "content": "ok"},
            ]
        }
        patched, count = proxy.add_dummy_signatures(payload)
        self.assertEqual(count, 1)
        signature = patched["messages"][1]["tool_calls"][0]["extra_content"]["google"]["thought_signature"]
        self.assertEqual(signature, proxy.DUMMY_SIGNATURE)
        # The input payload is not changed.
        self.assertNotIn("extra_content", payload["messages"][1]["tool_calls"][0])

    def test_keeps_real_signature(self):
        payload = {
            "messages": [
                {
                    "role": "assistant",
                    "tool_calls": [
                        {
                            "id": "call_1",
                            "type": "function",
                            "function": {"name": "read", "arguments": "{}"},
                            "extra_content": {"google": {"thought_signature": "real-signature"}},
                        }
                    ],
                }
            ]
        }
        patched, count = proxy.add_dummy_signatures(payload)
        self.assertEqual(count, 0)
        self.assertIs(patched, payload)
        self.assertEqual(
            patched["messages"][0]["tool_calls"][0]["extra_content"]["google"]["thought_signature"],
            "real-signature",
        )

    def test_patches_every_unprotected_tool_call(self):
        payload = {
            "messages": [
                {
                    "role": "assistant",
                    "tool_calls": [
                        {"id": "a", "type": "function", "function": {"name": "one", "arguments": "{}"}},
                        {"id": "b", "type": "function", "function": {"name": "two", "arguments": "{}"}},
                    ],
                }
            ]
        }
        patched, count = proxy.add_dummy_signatures(payload)
        self.assertEqual(count, 2)
        for call in patched["messages"][0]["tool_calls"]:
            self.assertEqual(call["extra_content"]["google"]["thought_signature"], proxy.DUMMY_SIGNATURE)

    def test_ignores_non_assistant_messages(self):
        payload = {
            "messages": [
                {"role": "user", "content": "hi", "tool_calls": [{"id": "x", "type": "function"}]},
                {"role": "tool", "tool_call_id": "x", "content": "ok"},
            ]
        }
        patched, count = proxy.add_dummy_signatures(payload)
        self.assertEqual(count, 0)
        self.assertIs(patched, payload)

    def test_request_body_roundtrip(self):
        body = json.dumps(
            {
                "model": "gemini-3.5-flash-lite",
                "messages": [
                    {
                        "role": "assistant",
                        "tool_calls": [{"id": "c", "type": "function", "function": {"name": "f", "arguments": "{}"}}],
                    }
                ],
            }
        ).encode()
        patched_body, count = proxy.patch_request_body(body)
        self.assertEqual(count, 1)
        patched = json.loads(patched_body)
        self.assertEqual(
            patched["messages"][0]["tool_calls"][0]["extra_content"]["google"]["thought_signature"],
            proxy.DUMMY_SIGNATURE,
        )

    def test_request_body_without_tool_calls_is_unchanged(self):
        body = b'{"model":"gemini-3.5-flash-lite","messages":[{"role":"user","content":"hi"}]}'
        patched_body, count = proxy.patch_request_body(body)
        self.assertEqual(count, 0)
        self.assertIs(patched_body, body)

    def test_invalid_json_is_unchanged(self):
        body = b"not json"
        patched_body, count = proxy.patch_request_body(body)
        self.assertEqual(count, 0)
        self.assertIs(patched_body, body)


class StubUpstream:
    """Minimal upstream HTTP server that records requests and sends fixed replies."""

    def __init__(self):
        self.requests = []
        self.status = 200
        self.response_body = b'{"ok":true}'
        self.response_headers = {"Content-Type": "application/json"}
        self.close_delimited = False
        stub = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, fmt, *args):
                pass

            def _handle(self):
                length = int(self.headers.get("Content-Length") or 0)
                body = self.rfile.read(length) if length else b""
                stub.requests.append(
                    {
                        "method": self.command,
                        "path": self.path,
                        "headers": dict(self.headers.items()),
                        "body": body,
                    }
                )
                self.send_response(stub.status)
                for name, value in stub.response_headers.items():
                    self.send_header(name, value)
                if stub.close_delimited:
                    self.send_header("Connection", "close")
                    self.close_connection = True
                else:
                    self.send_header("Content-Length", str(len(stub.response_body)))
                self.end_headers()
                self.wfile.write(stub.response_body)
                self.wfile.flush()

            do_GET = _handle
            do_POST = _handle

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


class ProxyHttpTest(unittest.TestCase):
    def setUp(self):
        self.stub = StubUpstream()
        self.addCleanup(self.stub.stop)
        handler = proxy.make_handler(f"http://127.0.0.1:{self.stub.port}")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self._stop_proxy)

    def _stop_proxy(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_healthz_does_not_call_upstream(self):
        status, _, body = self.request("GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"ok\n")
        self.assertEqual(self.stub.requests, [])

    def test_error_statuses_and_bodies_pass_through_unchanged(self):
        cases = [
            (429, b'{"error":{"code":429,"message":"quota exceeded"}}'),
            (503, b'{"error":{"code":503,"message":"service overloaded"}}'),
        ]
        for status_code, error_body in cases:
            with self.subTest(status=status_code):
                self.stub.requests.clear()
                self.stub.status = status_code
                self.stub.response_body = error_body
                self.stub.response_headers = {
                    "Content-Type": "application/json",
                    "Retry-After": "12",
                }
                status, headers, body = self.request(
                    "POST",
                    "/v1beta/openai/chat/completions",
                    body=b'{"model":"gemini-3.5-flash-lite","messages":[{"role":"user","content":"hi"}]}',
                    headers={"Content-Type": "application/json"},
                )
                self.assertEqual(status, status_code)
                self.assertEqual(body, error_body)
                self.assertEqual(headers.get("Retry-After"), "12")
                self.assertEqual(len(self.stub.requests), 1)

    def test_streaming_response_is_relayed(self):
        events = b'data: {"choices":[{"delta":{"content":"Ab"}}]}\n\ndata: [DONE]\n\n'
        self.stub.status = 200
        self.stub.response_headers = {"Content-Type": "text/event-stream"}
        self.stub.response_body = events
        self.stub.close_delimited = True
        status, headers, body = self.request(
            "POST",
            "/v1beta/openai/chat/completions",
            body=b'{"model":"gemini-3.5-flash-lite","stream":true,"messages":[]}',
            headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Content-Type"), "text/event-stream")
        self.assertEqual((headers.get("Transfer-Encoding") or "").lower(), "chunked")
        self.assertEqual(body, events)

    def test_post_body_gets_dummy_signature_before_forwarding(self):
        payload = {
            "model": "gemini-3.5-flash-lite",
            "messages": [
                {"role": "user", "content": "hi"},
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {"id": "call_1", "type": "function", "function": {"name": "read", "arguments": "{}"}}
                    ],
                },
                {"role": "tool", "tool_call_id": "call_1", "content": "ok"},
            ],
        }
        self.stub.status = 200
        self.stub.response_headers = {"Content-Type": "application/json"}
        self.stub.response_body = b'{"id":"chatcmpl-1"}'
        status, _, body = self.request(
            "POST",
            "/v1beta/openai/chat/completions",
            body=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(body, b'{"id":"chatcmpl-1"}')
        self.assertEqual(len(self.stub.requests), 1)
        forwarded = json.loads(self.stub.requests[0]["body"])
        signature = forwarded["messages"][1]["tool_calls"][0]["extra_content"]["google"]["thought_signature"]
        self.assertEqual(signature, proxy.DUMMY_SIGNATURE)
        # Headers are kept, but hop-by-hop headers are not forwarded.
        self.assertEqual(self.stub.requests[0]["headers"].get("Content-Type"), "application/json")

    def test_query_string_api_key_is_not_written_to_logs(self):
        self.stub.status = 200
        self.stub.response_headers = {"Content-Type": "application/json"}
        self.stub.response_body = b"{}"
        captured = io.StringIO()
        with contextlib.redirect_stderr(captured):
            status, _, _ = self.request(
                "GET",
                "/v1beta/openai/models?key=TOP_SECRET_KEY_123",
            )
        self.assertEqual(status, 200)
        self.assertNotIn("TOP_SECRET_KEY_123", captured.getvalue())
        self.assertNotIn("key=", captured.getvalue())
        # The upstream still gets the original query string.
        self.assertEqual(
            self.stub.requests[0]["path"], "/v1beta/openai/models?key=TOP_SECRET_KEY_123"
        )


if __name__ == "__main__":
    unittest.main()
