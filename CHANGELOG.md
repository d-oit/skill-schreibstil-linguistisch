# Changelog

Alle nennenswerten Änderungen nach [Keep a Changelog](https://keepachangelog.com/de/1.0.0/).

## [1.5.1] - 2026-12-25

### Fixed

- Fehlende Referenz `references/pruefpass.md` ergänzt: Methodik für Profilprüfung mit korpusfremden Mustern (Vorwärts-/Blindtest), die in `SKILL.md` referenziert wurde, aber nicht existierte.

## [1.5.0] - 2026-12-24

### Added

- Proxy-HTTP-Tests mit Stub-Upstream: `/healthz`, Durchreichen von 429/503 samt Body und `Retry-After`, SSE-Streaming, Signatur-Patching vor dem Weiterleiten, kein API-Key in Logs.
- Workflow-Tests (`evals/tests/test_workflow_config.py`): Default-Modell `gemini-3.5-flash-lite`, Proxy-Verdrahtung, Abbruch bei nicht free-tier-fähigen Modellen.
- Workflow bricht bei `model=gemini-helium` oder `model=gemini-3.8-flash` sofort mit Fehlermeldung ab.

### Changed

- Gemini-Evals sind auf das Free Tier beschränkt dokumentiert; Billing-Hinweis entfernt.
- `SKILL.md` Analysemodus: Korpusdateien über gängige Pfadpräfixe wie `korpus/`, `files/korpus/` oder `input/files/korpus/` suchen.
- `SKILL.md` Profil aktualisieren: ein einzelner neuer abgenommener Text mit einmaligem Vorkommen wird ausdrücklich als unsichere Beobachtung eingeordnet.

## [1.4.0] - 2026-12-23

### Added

- Custom Grader isoliert die Eingaben: Fall 2/3 prüfen nur die finale Antwort, Fall 1 nur die Artefakte (`korpus-index.md`, `stilprofil.md`, `register.md`, `pruefpass.md`) samt Metadaten.
- Metadata-Validierung im Grader: fehlende, fehlerhafte oder unbekannte Metadaten ergeben einen Verifier-Fehler ohne positiven Reward.
- Tier-3-Eval-Workflow (`.github/workflows/tier3-eval.yml`) mit manuellem Dispatch, Gemini-Provider und Docker-Ausführung.
- Lokaler Proxy `.github/scripts/gemini_thought_signature_proxy.py`: ergänzt fehlende `thought_signature` für Gemini über die OpenAI-kompatible Schnittstelle und unterstützt Streaming.
- Unit-Tests für Grader (`evals/tests/test_grader.py`) und Proxy (`evals/tests/test_gemini_proxy.py`).

### Changed

- Default-Modell für Gemini-Evals ist `gemini-3.5-flash-lite` (`gemini-helium` erlaubt im Free-Tier nur 20 Requests pro Tag und Modell).
- README: Eval-Abschnitt um Proxy, Docker-Bridge-URL und Modellhinweis erweitert.

## [1.1.0] - 2026-11-29

### Fixed

- Frontmatter-`description` auf ~150 Zeichen gekürzt (Validator: QUALITY/quality_discoverability).
- `description` nennt jetzt explizit WHEN-Trigger („analysiere meinen Schreibstil", „Stilprofil", „schreib in meinem Stil").
- Frontmatter bereinigt: doppeltes `version` in `metadata` entfernt, `author` top-level, keine redundanten Felder.
- Repo-Layout auf Best Practice umgestellt: `SKILL.md` + `references/` + `agents/` + `evals/` am Repo-Root (Validator: SCHEMA/folder_hierarchy).
- `README.md`, `LICENSE` (CC-BY-4.0), `CHANGELOG.md`, `.gitignore` ergänzt; `evals/results/` und `reports/` nicht publiziert.

## [1.0.0] - 2026-08-25

- Initialer Skill: Analyse-/Schreib-/Update-Modus, 4 Referenzen, Register-Vorlage, Prüfpass, 3 Evals + Custom Grader.

## [1.2.0] - 2026-11-29

### Fixed

- `name` an Repo angeglichen (`skill-schreibstil-linguistisch`); `metadata.version`/`metadata.author`/`metadata.tags` nach SKILL_SPEC; Description imperativ + `Use when` (asm 62 -> 93/100 PASS, skillevaluator Tier-1 10/11, Security nur `incomplete` wegen fehlendem Extra).
- `reports/` aus Repo entfernt und ignoriert (Validator-Artefakt).

## [1.3.0] - 2026-11-29

### Added

- `## Acceptance Criteria` in `SKILL.md`: prüfbare Abnahmekriterien je Modus (Analyse/Schreiben/Update), u. a. Volltextsuch-Pflicht für Belege.
- README: Version + Validierungsstatus, korrigiertes Install-Kommando, Doku der bewussten Validator-Abweichungen.

### Fixed

- Install-Anleitung zeigte falschen `--skill`-Wert; verifiziert: `npx skills add d-oit/skill-schreibstil-linguistisch --yes`.

## [1.3.1] - 2026-11-29

### Added

- Zweiter unabhängiger Korpustext je Register (`quelle-04-email.md`, `quelle-05-public.md`, funktional vergleichbar zu Quelle 01/02): Damit sind erstmals harte Regeln nach Skill-Kriterien möglich (vorher nur Beobachtungen).
