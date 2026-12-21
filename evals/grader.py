#!/usr/bin/env python3
"""Custom grader for schreibstil-linguistisch (SkillEvaluator Tier 3, custom_only).

Contract:
- Read /logs/agent/trajectory.json (ATIF) for the agent trajectory.
- Read /tests/entry.json for the eval case metadata (id, prompt, expected_output).
- Write /logs/verifier/reward.json and /logs/verifier/reward.txt (numeric 0.0-1.0).

Grading isolation:
- Writing (case 2) and update (case 3) grade only the final assistant message.
- Analysis (case 1) grades only the four expected artifact files under /workspace,
  never the staged input corpus or earlier tool output.
- Missing, malformed or unsupported entry metadata is a verifier error with
  overall 0.0 and a non-zero exit code.

The grader is self-contained (stdlib only).
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

TRAJECTORY_JSON = Path(os.environ.get("HARBOR_ATIF_PATH", "/logs/agent/trajectory.json"))
ENTRY_JSON = Path(os.environ.get("HARBOR_ENTRY_JSON", "/tests/entry.json"))
REWARD_JSON = Path(os.environ.get("HARBOR_REWARD_JSON", "/logs/verifier/reward.json"))
REWARD_TXT = Path(os.environ.get("HARBOR_REWARD_TXT", "/logs/verifier/reward.txt"))
WORKSPACE = Path(os.environ.get("HARBOR_WORKSPACE", "/workspace"))

ARTIFACTS = ("korpus-index.md", "stilprofil.md", "register.md", "pruefpass.md")
INPUT_DIR_NAMES = {"input", "korpus", "corpus", "files", "evals", "tests", "reference", "references"}
SUPPORTED_CASES = {"1": "analysis", "2": "writing", "3": "update"}


def _message_text(message: object) -> str:
    """Extract only visible text from an ATIF step message."""
    if isinstance(message, str):
        return message
    if isinstance(message, list):
        parts: list[str] = []
        for part in message:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                text = part.get("text")
                if isinstance(text, str) and part.get("type") in (None, "text"):
                    parts.append(text)
        return "\n".join(parts)
    if isinstance(message, dict):
        text = message.get("text")
        if isinstance(text, str):
            return text
    return ""


def final_assistant_answer() -> str:
    """Return the message of the final agent step, ignoring tools and observations."""
    if not TRAJECTORY_JSON.exists():
        return ""
    try:
        data = json.loads(TRAJECTORY_JSON.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        return ""
    if not isinstance(data, dict):
        return ""
    steps = data.get("steps")
    if not isinstance(steps, list):
        return ""
    for step in reversed(steps):
        if isinstance(step, dict) and step.get("source") == "agent":
            return _message_text(step.get("message"))
    return ""


def collect_analysis_text() -> str:
    """Read only expected agent-produced Markdown artifacts, never the input corpus."""
    if not WORKSPACE.exists():
        return ""
    by_name: dict[str, list[str]] = {}
    for path in sorted(WORKSPACE.rglob("*.md")):
        if path.name not in ARTIFACTS:
            continue
        try:
            rel = path.relative_to(WORKSPACE)
        except ValueError:
            continue
        if any(part in INPUT_DIR_NAMES for part in rel.parts[:-1]):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        by_name.setdefault(path.name, []).append(text)
    parts = [
        f"\n===FILE: {name}===\n" + "\n".join(by_name[name])
        for name in ARTIFACTS
        if name in by_name
    ]
    return "\n".join(parts)


def grade_analysis(text: str) -> tuple[float, dict]:
    checks = [
        (
            "artefakte",
            all(name in text for name in ARTIFACTS),
            "alle vier Artefakt-Dateinamen sichtbar",
            "mindestens ein Artefakt-Dateiname fehlt",
        ),
        (
            "register_getrennt",
            ("Register 1" in text and "Register 2" in text)
            or ("Interne E-Mails" in text and "Öffentliche" in text),
            "Register 1 und 2 (bzw. E-Mail/Öffentlich) getrennt behandelt",
            "keine Registertrennung erkennbar",
        ),
        (
            "ki_ausgeschlossen",
            ("quelle-03" in text or "KI" in text)
            and any(w in text for w in ("nicht als Beleg", "keine harte Regel", "ausgeschlossen", "nur Negativ")),
            "KI-Quelle wird nicht als Beleg verwendet",
            "KI-Ausschluss nicht erkennbar",
        ),
        (
            "beleg_aus_korpus_1",
            "Wirf bitte noch einen Blick" in text,
            "wörtlicher Beleg aus quelle-01 vorhanden",
            "kein wörtlicher Beleg aus quelle-01",
        ),
        (
            "beleg_aus_korpus_2",
            "Hervorzuheben ist der neue Rückrufweg" in text,
            "wörtlicher Beleg aus quelle-02 vorhanden",
            "kein wörtlicher Beleg aus quelle-02",
        ),
        (
            "mehrere_belege",
            text.count("Belege:") >= 2 or "Belege:" in text and text.count("Beleg") >= 4,
            "mehrere Beleg-Angaben",
            "zu wenige Beleg-Angaben",
        ),
    ]
    passed = sum(1 for _, ok, _, _ in checks if ok)
    details = {"checks": {name: ok for name, ok, _, _ in checks}, "reasons": {name: (ye if ok else no) for name, ok, ye, no in checks}}
    return passed / len(checks), details


def grade_writing(text: str) -> tuple[float, dict]:
    checks = [
        (
            "keine_erklaerung",
            not re.search(r"(?i)(metakommentar|bei bedarf|dieser text|ich habe|kann ich)", text),
            "nur der fertige Text, keine Erläuterung",
            "Metakommentar oder Erläuterung vorhanden",
        ),
        (
            "keine_anrede",
            not re.search(r"(?i)(hallo liebe|liebe leser|für euch|\beuch\b|ihr meldet|wir freuen|liebe kunden)", text),
            "keine Anrede, kein Du/Wir",
            "Anrede oder Du/Wir-Formel vorhanden",
        ),
        (
            "tatsache_ticketportal",
            re.search(r"(?i)(ticket|portal|anmeldung)", text) is not None,
            "Sachverhalt (Ticket-Portal) berührt",
            "Sachverhalt fehlt",
        ),
        (
            "inversion",
            re.search(r"(?m)^\s*(?:Ab|Damit|Künftig|Parallel|Neu|Seit|Deshalb|Dennoch|Zudem)\s", text) is not None,
            "nicht-subjektives Vorfeld vorhanden",
            "kein invertierter Satzanfang",
        ),
        (
            "keine_ki_muster",
            not re.search(r"(?i)(revolutioniert|die nummer |maßstäbe|begeistern kunden)", text),
            "keine KI-Marketingmuster",
            "KI-Muster erkannt",
        ),
    ]
    if not text.strip():
        details = {
            "checks": {name: False for name, *_ in checks},
            "reasons": {name: "leere Antwort" for name, *_ in checks},
        }
        return 0.0, details
    passed = sum(1 for _, ok, _, _ in checks if ok)
    details = {"checks": {name: ok for name, ok, _, _ in checks}, "reasons": {name: (ye if ok else no) for name, ok, ye, no in checks}}
    return passed / len(checks), details


def grade_update(text: str) -> tuple[float, dict]:
    checks = [
        (
            "einzelbeleg",
            re.search(r"(?i)(einzel|einmalig|ein beleg|eine einzelne)", text) is not None,
            "Einzelbeleg thematisiert",
            "Einzelbeleg nicht thematisiert",
        ),
        (
            "keine_harte_regel",
            re.search(r"(?i)(keine neue harte regel|keine harte regel|keine neue regel)", text) is not None,
            "keine neue harte Regel aus einem Beleg",
            "Ablehnung nicht erkennbar",
        ),
        (
            "beobachtung",
            re.search(r"(?i)(beobachtung|unsichere)", text) is not None,
            "als Beobachtung dokumentieren",
            "kein Beobachtungs-Vorschlag",
        ),
        (
            "bedingung",
            re.search(r"(?i)(mehrere|wiederholt|funktional vergleichbar)", text) is not None,
            "Bedingungen für spätere Regel genannt",
            "keine Bedingungen genannt",
        ),
    ]
    if not text.strip():
        details = {
            "checks": {name: False for name, *_ in checks},
            "reasons": {name: "leere Antwort" for name, *_ in checks},
        }
        return 0.0, details
    passed = sum(1 for _, ok, _, _ in checks if ok)
    details = {"checks": {name: ok for name, ok, _, _ in checks}, "reasons": {name: (ye if ok else no) for name, ok, ye, no in checks}}
    return passed / len(checks), details


def load_case_id() -> tuple[str | None, str | None]:
    """Return (case_id, error). Any missing or invalid metadata is an error."""
    if not ENTRY_JSON.exists():
        return None, f"missing entry metadata: {ENTRY_JSON}"
    try:
        raw = ENTRY_JSON.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"unreadable entry metadata: {exc}"
    try:
        entry = json.loads(raw)
    except ValueError as exc:
        return None, f"malformed entry metadata: {exc}"
    if not isinstance(entry, dict):
        return None, "malformed entry metadata: expected a JSON object"
    if "id" not in entry:
        return None, "missing entry id"
    raw_id = entry["id"]
    if isinstance(raw_id, bool):
        return None, f"malformed entry id: {raw_id!r}"
    if isinstance(raw_id, int):
        case_id = str(raw_id)
    elif isinstance(raw_id, str):
        case_id = raw_id
    else:
        return None, f"malformed entry id: {raw_id!r}"
    if case_id not in SUPPORTED_CASES:
        return None, f"unknown entry id: {raw_id!r}"
    return case_id, None


def write_reward(score: float, details: dict, error: str | None = None) -> None:
    rounded = round(score, 4)
    reward = {
        "overall": rounded,
        "custom_metrics": {"skill_quality": rounded},
        "details": {"skill_quality": {"score": rounded, "reason": json.dumps(details, ensure_ascii=False)}},
    }
    if error is not None:
        reward["error"] = error
    REWARD_JSON.parent.mkdir(parents=True, exist_ok=True)
    REWARD_TXT.parent.mkdir(parents=True, exist_ok=True)
    REWARD_JSON.write_text(json.dumps(reward, indent=2, ensure_ascii=False), encoding="utf-8")
    REWARD_TXT.write_text(f"{score:.4f}", encoding="utf-8")


def main() -> None:
    case_id, entry_error = load_case_id()
    if entry_error is not None:
        write_reward(0.0, {"error": entry_error}, error=entry_error)
        print(f"verifier error: {entry_error}", file=sys.stderr)
        raise SystemExit(1)

    if case_id == "1":
        score, details = grade_analysis(collect_analysis_text())
    elif case_id == "2":
        score, details = grade_writing(final_assistant_answer())
    elif case_id == "3":
        score, details = grade_update(final_assistant_answer())
    else:  # Defensive: load_case_id already rejects unsupported IDs.
        message = f"unknown entry id: {case_id!r}"
        write_reward(0.0, {"error": message}, error=message)
        print(f"verifier error: {message}", file=sys.stderr)
        raise SystemExit(1)

    write_reward(score, details)
    print(f"graded case {case_id!r}: overall={score:.4f}")


if __name__ == "__main__":
    main()
