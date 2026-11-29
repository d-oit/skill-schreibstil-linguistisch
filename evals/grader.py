#!/usr/bin/env python3
"""Custom grader for schreibstil-linguistisch (SkillEvaluator Tier 3, custom_only).

Contract:
- Read /logs/agent/trajectory.json (ATIF) for the agent trajectory.
- Read /tests/entry.json for the eval case metadata (id, prompt, expected_output).
- Read everything the agent wrote under /workspace (markdown artifacts).
- Write /logs/verifier/reward.json and /logs/verifier/reward.txt (numeric 0.0-1.0).

The grader is self-contained (stdlib only). It grades from the trajectory text
plus written markdown files, so it is robust to how the agent reaches the answer.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

TRAJECTORY_JSON = Path(os.environ.get("HARBOR_ATIF_PATH", "/logs/agent/trajectory.json"))
ENTRY_JSON = Path(os.environ.get("HARBOR_ENTRY_JSON", "/tests/entry.json"))
REWARD_JSON = Path(os.environ.get("HARBOR_REWARD_JSON", "/logs/verifier/reward.json"))
REWARD_TXT = Path(os.environ.get("HARBOR_REWARD_TXT", "/logs/verifier/reward.txt"))
WORKSPACE = Path("/workspace")


def collect_text() -> str:
    """All text the grader can see: trajectory plus written markdown artifacts."""
    parts: list[str] = []
    if TRAJECTORY_JSON.exists():
        try:
            parts.append(TRAJECTORY_JSON.read_text(encoding="utf-8"))
        except OSError:
            pass
    if WORKSPACE.exists():
        for p in WORKSPACE.rglob("*.md"):
            try:
                parts.append(f"\n===FILE: {p}===\n" + p.read_text(encoding="utf-8"))
            except OSError:
                pass
    return "\n".join(parts)


def grade_analysis(text: str) -> tuple[float, dict]:
    checks = [
        (
            "artefakte",
            all(name in text for name in ("korpus-index.md", "stilprofil.md", "register.md", "pruefpass.md")),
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
    passed = sum(1 for _, ok, _, _ in checks if ok)
    details = {"checks": {name: ok for name, ok, _, _ in checks}, "reasons": {name: (ye if ok else no) for name, ok, ye, no in checks}}
    return passed / len(checks), details


def main() -> None:
    text = collect_text()
    entry = {}
    if ENTRY_JSON.exists():
        try:
            entry = json.loads(ENTRY_JSON.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            entry = {}

    case_id = str(entry.get("id", ""))
    if case_id == "1":
        score, details = grade_analysis(text)
    elif case_id == "2":
        score, details = grade_writing(text)
    elif case_id == "3":
        score, details = grade_update(text)
    else:
        score, details = grade_analysis(text)
        details["unknown_case_id"] = case_id

    reward = {
        "overall": round(score, 4),
        "custom_metrics": {"skill_quality": round(score, 4)},
        "details": {"skill_quality": {"score": round(score, 4), "reason": json.dumps(details, ensure_ascii=False)}},
    }
    REWARD_JSON.parent.mkdir(parents=True, exist_ok=True)
    REWARD_JSON.write_text(json.dumps(reward, indent=2, ensure_ascii=False), encoding="utf-8")
    REWARD_TXT.write_text(f"{score:.4f}", encoding="utf-8")
    print(f"graded case {case_id!r}: overall={score:.4f}")


if __name__ == "__main__":
    main()