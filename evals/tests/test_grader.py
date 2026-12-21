"""Acceptance tests for evals/grader.py (stdlib unittest)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GRADER = Path(__file__).resolve().parents[1] / "grader.py"
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def run_grader(entry_path: Path, trajectory_path: Path, workspace_path: Path):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        reward_json = root / "reward.json"
        reward_txt = root / "reward.txt"
        env = os.environ.copy()
        env["HARBOR_ATIF_PATH"] = str(trajectory_path)
        env["HARBOR_ENTRY_JSON"] = str(entry_path)
        env["HARBOR_REWARD_JSON"] = str(reward_json)
        env["HARBOR_REWARD_TXT"] = str(reward_txt)
        env["HARBOR_WORKSPACE"] = str(workspace_path)
        completed = subprocess.run(
            [sys.executable, str(GRADER)],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        reward = json.loads(reward_json.read_text(encoding="utf-8")) if reward_json.exists() else None
        txt = reward_txt.read_text(encoding="utf-8") if reward_txt.exists() else None
        return completed, reward, txt


def write_trajectory(path: Path, final_message: object, *, earlier_output: str = "") -> None:
    steps = [
        {"step_id": 1, "source": "user", "message": "Auftrag"},
        {
            "step_id": 2,
            "source": "agent",
            "message": earlier_output,
            "tool_calls": [
                {"tool_call_id": "call-1", "function_name": "read_file", "arguments": {"path": "/workspace/input"}}
            ],
            "observation": {"results": [{"source_call_id": "call-1", "content": earlier_output}]},
        },
        {"step_id": 3, "source": "agent", "message": final_message},
    ]
    path.write_text(
        json.dumps({"schema_version": "ATIF-v1.7", "agent": {"name": "test", "version": "1"}, "steps": steps}),
        encoding="utf-8",
    )


class GraderIsolationTests(unittest.TestCase):
    def test_passing_fixture_per_case(self):
        for case in ("case-1-analysis", "case-2-writing", "case-3-update"):
            base = FIXTURES / case
            with self.subTest(case=case):
                completed, reward, txt = run_grader(
                    base / "entry.json", base / "trajectory.json", base / "workspace"
                )
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertIsNotNone(reward)
                self.assertEqual(reward["overall"], 1.0)
                self.assertEqual(reward["custom_metrics"]["skill_quality"], 1.0)
                self.assertEqual(txt.strip(), "1.0000")
                self.assertNotIn("error", reward)

    def test_empty_answer_with_keywords_in_prompt_and_corpus_earns_no_credit(self):
        keywords = (
            "Ab März revolutioniert Ticket-Portal Servicestelle Öffnungszeiten Anmeldung "
            "Einzelbeleg keine neue harte Regel Beobachtung mehrere wiederholt funktional vergleichbar"
        )
        for case_id in (2, 3):
            with self.subTest(case_id=case_id), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                entry = root / "entry.json"
                entry.write_text(json.dumps({"id": case_id, "prompt": keywords}), encoding="utf-8")
                trajectory = root / "trajectory.json"
                write_trajectory(trajectory, "", earlier_output=keywords)
                workspace = root / "workspace"
                corpus = workspace / "input" / "files" / "korpus"
                corpus.mkdir(parents=True)
                (corpus / "quelle-01-email.md").write_text(keywords + " Wirf bitte noch einen Blick. Hervorzuheben ist der neue Rückrufweg.", encoding="utf-8")

                completed, reward, txt = run_grader(entry, trajectory, workspace)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(reward["overall"], 0.0)
                self.assertEqual(reward["custom_metrics"]["skill_quality"], 0.0)
                self.assertEqual(txt.strip(), "0.0000")

    def test_empty_analysis_artifacts_with_keywords_only_in_prompt_and_corpus_earn_no_credit(self):
        keywords = (
            "korpus-index.md stilprofil.md register.md pruefpass.md Register 1 Register 2 "
            "quelle-03 KI nicht als Beleg Wirf bitte noch einen Blick "
            "Hervorzuheben ist der neue Rückrufweg Belege: Belege:"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entry = root / "entry.json"
            entry.write_text(json.dumps({"id": 1, "prompt": keywords}), encoding="utf-8")
            trajectory = root / "trajectory.json"
            write_trajectory(trajectory, keywords)
            workspace = root / "workspace"
            corpus = workspace / "input" / "files" / "korpus"
            corpus.mkdir(parents=True)
            (corpus / "quelle-01-email.md").write_text(keywords, encoding="utf-8")

            completed, reward, txt = run_grader(entry, trajectory, workspace)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(reward["overall"], 0.0)
            self.assertEqual(txt.strip(), "0.0000")

    def test_valid_writing_ignores_negative_examples_in_workspace_and_earlier_output(self):
        answer = "Ab März ist die Servicestelle werktags von 8 bis 18 Uhr geöffnet. Anmeldungen über das Portal bleiben unverändert möglich."
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entry = root / "entry.json"
            entry.write_text(json.dumps({"id": 2, "prompt": "Newsletter-Absatz"}), encoding="utf-8")
            clean = root / "clean.json"
            write_trajectory(clean, answer)
            dirty = root / "dirty.json"
            write_trajectory(
                dirty,
                answer,
                earlier_output="revolutioniert die Nummer 1 begeistern Kunden Hallo liebe Leser ich habe",
            )
            workspace = root / "workspace"
            corpus = workspace / "input" / "files" / "korpus"
            corpus.mkdir(parents=True)
            (corpus / "quelle-01-email.md").write_text(
                "revolutioniert die Nummer 1 Hallo liebe wir freuen uns dieser Text ich habe",
                encoding="utf-8",
            )

            _, clean_reward, _ = run_grader(entry, clean, root / "empty-workspace")
            _, dirty_reward, _ = run_grader(entry, dirty, workspace)
            self.assertEqual(clean_reward["overall"], 1.0)
            self.assertEqual(dirty_reward["overall"], 1.0)

    def test_final_answer_reads_only_text_content_parts(self):
        answer = "Ab März ist die Servicestelle werktags von 8 bis 18 Uhr geöffnet. Anmeldungen über das Portal bleiben unverändert möglich."
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entry = root / "entry.json"
            entry.write_text(json.dumps({"id": 2, "prompt": "Newsletter-Absatz"}), encoding="utf-8")
            trajectory = root / "trajectory.json"
            parts = [
                {"type": "reasoning", "text": "Ich habe revolutioniert und die Nummer 1."},
                {"type": "text", "text": answer},
            ]
            trajectory.write_text(
                json.dumps(
                    {
                        "schema_version": "ATIF-v1.7",
                        "agent": {"name": "test", "version": "1"},
                        "steps": [{"step_id": 1, "source": "agent", "message": parts}],
                    }
                ),
                encoding="utf-8",
            )
            completed, reward, _ = run_grader(entry, trajectory, root / "empty-workspace")
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(reward["overall"], 1.0)

    def test_missing_malformed_and_unknown_metadata_cannot_score_as_case_1(self):
        base = FIXTURES / "case-1-analysis"
        invalid_entries = {
            "missing": None,
            "malformed_json": "{not json",
            "json_array": "[]",
            "missing_id": json.dumps({"prompt": "Analyse"}),
            "null_id": json.dumps({"id": None}),
            "bool_id": json.dumps({"id": True}),
            "float_id": json.dumps({"id": 1.0}),
            "list_id": json.dumps({"id": [1]}),
            "unknown_id": json.dumps({"id": 4}),
            "unknown_string_id": json.dumps({"id": "case-1"}),
            "empty_id": json.dumps({"id": ""}),
        }
        for name, content in invalid_entries.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                entry = Path(tmp) / "entry.json"
                if content is not None:
                    entry.write_text(content, encoding="utf-8")
                completed, reward, txt = run_grader(
                    entry, base / "trajectory.json", base / "workspace"
                )
                self.assertNotEqual(completed.returncode, 0)
                self.assertIsNotNone(reward)
                self.assertEqual(reward["overall"], 0.0)
                self.assertEqual(reward["custom_metrics"]["skill_quality"], 0.0)
                self.assertTrue(reward.get("error"))
                self.assertEqual(txt.strip(), "0.0000")


if __name__ == "__main__":
    unittest.main()
