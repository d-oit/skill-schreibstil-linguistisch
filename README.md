# skill-schreibstil-linguistisch

Linguistische Schreibstil-Analyse für AI-Agents: aus eigenem Korpus ein belegtes, registergetrenntes Stilprofil erstellen und neue Texte im eigenen Stil schreiben.

> Frontmatter-getriggert — lade diesen Skill bei „analysiere meinen Schreibstil", „Stilprofil", „in meinem Stil". `Use when 'analysiere meinen Schreibstil', 'Stilprofil', 'in meinem Stil'.`

**Version 1.5.1** · Validiert: `asm eval` **93/100 PASS** · `skillevaluator` Tier-1 **10/11** (Security nur `incomplete`, fehlendes Extra — kein Inhaltsfehler).

## Was der Skill tut

- **Analysieren:** bereinigten Korpus nach Herkunftsklassen trennen (manuell / redigiert / KI / fremd), Register trennen, Konstruktionen von Wortbildung bis Informationsstruktur belegen.
- **Schreiben:** neue Inhalte mit dokumentierter Dosierung im passenden Register formulieren, Satz für Satz gegen den Prüfpass kontrollieren.
- **Aktualisieren:** neue harte Regeln nur bei mehreren sicher manuellen Belegen; Einzelbelege als Beobachtung.

Jede Regel enthält Funktion, wörtliche Belege (per Volltextsuche verifizierbar), Geltungsgrenze, Dosierung und Gegenbeispiele. Eine reine Verbotsliste ersetzt niemals das Positivprofil.

## Installation

```bash
npx skills add d-oit/skill-schreibstil-linguistisch --yes
```

oder als Git-Submodule / Copy: `SKILL.md` + `references/` + `agents/` ins Projekt übernehmen.

Keine API-Schlüssel, keine externen Dienste nötig. Funktioniert u. a. mit der freien [opencode CLI](https://opencode.ai) (getestet: `opencode run --model opencode/nemotron-3.5-lightning-free`).

## Dateilayout

```
SKILL.md                  Hauptanleitung (Analyse-, Schreib-, Update-Modus)
references/               Progressive Disclosure: Korpus-Vorbereitung, Analyse-Methodik, Stilprofil-/Register-Vorlagen, Prüfpass-Methodik
agents/openai.yaml        Agent-Anbindung (Display-Name, Default-Prompt)
evals/evals.json          3 wiederholbare Testfälle (Analyse, Schreiben, Update)
evals/grader.py           Custom Grader (stdlib only, ATIF + Markdown-Artefakte)
evals/tests/              Abnahmetests für Grader, Proxy und Workflow (stdlib unittest, Fixtures je Fall)
evals/files/korpus/       Beispielkorpus (E-Mail, Newsletter, KI-Entwurf als Negativbeispiel)
```

## Verwendung

1. Korpustexte mit Herkunft (manuell / redigiert / KI / fremd) bereitstellen.
2. Agent: `references/` in vorgegebener Reihenfolge lesen, dann `korpus-index.md`, `stilprofil.md`, `register.md`, `pruefpass.md` erzeugen.
3. Schreibaufträge: passendes Register wählen, Positivkonstruktionen dosiert verwenden, Prüfpass einhalten.
4. Profilpflege: Einzelkorrekturen als Beobachtung, erst wiederholte Belege als Regel.

Abnahmekriterien pro Modus stehen in `SKILL.md` unter `## Acceptance Criteria`.

## Evaluierung

```bash
npx -y -p agent-skill-manager@2.15.0 asm eval .
skillevaluator validate .
python3 evals/grader.py  # braucht HARBOR_ATIF_PATH / HARBOR_ENTRY_JSON (Tier-3)
python3 -m unittest discover -s evals/tests -v  # Abnahmetests für Grader, Proxy und Workflow (ohne Sandbox)
```

Volle Tier-3-Evaluierung in GitHub Actions: Actions → „Tier-3 Evaluation“ → „Run workflow“. Standard-Provider ist `gemini` und braucht den Key `GEMINI_API_KEY` als Repository-Secret. Standardmodell und einziges Free-Tier-Modell ist `gemini-3.5-flash-lite` (offizielle Gemini-Doku; sein Tageskontingent reicht für einen vollen Lauf mit 6 Versuchen, zuletzt bestätigt mit Lauf 51397243641 von `main`). Die Evals laufen nur im Free Tier. `gemini-helium` (20 Anfragen pro Tag) und `gemini-3.8-flash` (etwa 9 Anfragen) sind im Free Tier nach wenigen Anfragen erschöpft (HTTP 429) und werden deshalb nicht verwendet; der Workflow bricht bei diesen Modellen sofort ab. Judge-Modell und Modell sind als Eingaben überschreibbar. Ergebnisse liegen als Artifact `tier3-results-*` vor.

Gemini 3 und neuer verlangen eine Thought Signature an jedem Tool-Call der Assistant-Historie. OpenCode verliert diese Signatur über seine OpenAI-kompatible Schnittstelle. Der Workflow startet deshalb `.github/scripts/gemini_thought_signature_proxy.py` auf dem Runner (Port 8787, `0.0.0.0`) und leitet Agent und Judge über `http://172.17.0.1:8787/v1beta/openai/` (Docker-Bridge-Adresse des Runners). Der Proxy ergänzt fehlende Signaturen mit dem laut Google-Doku gültigen Dummy `skip_thought_signature_validator`; echte Signaturen bleiben erhalten. Ein Schritt prüft vor dem Lauf, ob ein Container den Proxy erreicht.

Bewusste Abweichungen von Validator-Empfehlungen (dokumentiert, kein Fehler):

- `README.md`/`CHANGELOG.md`/`LICENSE` bleiben im Repo-Root (GitHub-Best-Practice), obwohl `SKILL.md` damit nicht das einzige Root-Dokument ist.
- Version/Autor/Tags stehen unter `metadata.*` (SKILL_SPEC) statt als Top-Level-Keys — `asm eval` verlangt das so; die `QUALITY`-Warnung (`version` fehlt top-level) ist ein Widerspruch zwischen beiden Validatoren und wird zugunsten von `asm` entschieden.
- Standalone-Repo statt `skills/<name>/`-Monorepo-Layout (`folder_hierarchy`-Hinweis trifft auf Publish-Repos nicht zu).

## Lizenz

CC-BY-4.0 — siehe `LICENSE`.
