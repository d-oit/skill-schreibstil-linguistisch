"""Acceptance tests for the Tier-3 evaluation workflow settings (stdlib unittest)."""

from __future__ import annotations

import unittest
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github" / "workflows" / "tier3-eval.yml"


class WorkflowDefaultsTest(unittest.TestCase):
    def test_gemini_default_model_fits_the_free_tier(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('model="${MODEL:-gemini-3.5-flash-lite}"', text)

    def test_gemini_rejects_models_that_cannot_finish_on_the_free_tier(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("gemini-helium|gemini-3.8-flash)", text)
        self.assertIn("hits the free-tier rate limit mid-run", text)

    def test_gemini_uses_the_local_thought_signature_proxy(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("GEMINI_PROXY_PORT: \"8787\"", text)
        self.assertIn("http://172.17.0.1:8787/v1beta/openai/", text)
        self.assertIn("/healthz", text)


if __name__ == "__main__":
    unittest.main()
