# Changelog

Alle nennenswerten Änderungen nach [Keep a Changelog](https://keepachangelog.com/de/1.0.0/).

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
