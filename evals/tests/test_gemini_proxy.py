"""Acceptance tests for the Gemini thought-signature proxy request patching."""

from __future__ import annotations

import importlib.util
import json
import sys
import unittest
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
                "model": "gemini-helium",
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
        body = b'{"model":"gemini-helium","messages":[{"role":"user","content":"hi"}]}'
        patched_body, count = proxy.patch_request_body(body)
        self.assertEqual(count, 0)
        self.assertIs(patched_body, body)

    def test_invalid_json_is_unchanged(self):
        body = b"not json"
        patched_body, count = proxy.patch_request_body(body)
        self.assertEqual(count, 0)
        self.assertIs(patched_body, body)


if __name__ == "__main__":
    unittest.main()
