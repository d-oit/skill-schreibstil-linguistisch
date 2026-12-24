---
name: skill-schreibstil-linguistisch
description: "Analysiere eigenen Schreibstil aus Korpus zu belegtem Stilprofil. Use when 'analysiere meinen Schreibstil', 'Stilprofil', 'in meinem Stil'."
license: CC-BY-4.0
metadata:
  version: 1.4.0
  author: d-oit <d-oit@users.noreply.github.com>
  tags:
    - schreiben
    - stil
    - linguistik
    - textproduktion
    - korrektur
---

# Schreibstil linguistisch analysieren und anwenden

Ein persönlicher Schreibstil besteht aus wiederkehrenden sprachlichen Konstruktionen und ihrer kommunikativen Funktion. Eine Wortliste oder eine Tonalitätsbeschreibung bildet ihn nicht ab. Dieser Skill extrahiert die Konstruktionen belegt aus eigenen Texten und wendet sie auf neue Texte an.

## Purpose (Zweck)

- Aus einem bereinigten Korpus ein belegtes, registergetrenntes Stilprofil erstellen.
- Neue Texte im belegten eigenen Stil schreiben oder überarbeiten.
- Das Profil anhand neuer, abgenommener Texte aktualisieren.

## When to Use (Wann verwenden)

Verwenden bei Aufträgen wie:

- „Analysiere meinen Schreibstil", „Erstelle ein Stilprofil"
- „Schreib in meinem Stil" oder „Überarbeite diesen Text im Stil meiner Texte"
- „Aktualisiere mein Stilprofil" anhand neuer bzw. korrigierter Texte

Nicht verwenden für: Faktenrecherche, Übersetzungen oder allgemeine Sprachkorrektur ohne Stilbezug.

## Prerequisites (Voraussetzungen)

- Zugriff auf eigene, zugeordnete Texte (Dateien im Projektordner oder als Anhang).
- Herkunft der Texte möglichst angebbar (manuell, redigiert/abgenommen, KI-gestützt, fremd).
- Mindestens 2 unabhängige Texte je Register für eine harte Regel; quantifizierte Kennzahlen erst ab etwa 5 Texten je Register.
- Keine API-Schlüssel und keine externen Dienste; die Standard-Werkzeuge des Agents genügen.

## Instructions (Anleitung)

### Analysemodus

Vor jeder neuen Korpusanalyse in dieser Reihenfolge vollständig lesen:

1. `references/korpus-vorbereitung.md`
2. `references/analyse-methodik.md`
3. `references/stilprofil-vorlage.md`
4. `references/register-vorlage.md`

Danach folgendermaßen arbeiten:

1. Korpusdateien flexibel über gängige Pfadpräfixe wie `korpus/`, `files/korpus/` oder `input/files/korpus/` suchen, nicht nur unter einem festen Pfad.
2. Herkunft, Textsorte, Adressat, Zweck, Datum und Freigabestatus jedes Textes erfassen.
3. Sicher manuelle bzw. ausdrücklich redigierte oder abgenommene Texte von möglicherweise KI-gestützten Texten und Fremdmaterial trennen.
4. Zitate, Prompts, Briefings, Tabellen, Metadaten, automatisch eingefügte Rahmen und andere Fremdpassagen vor der Stilanalyse entfernen.
5. Texte nach Kommunikationssituation und Register getrennt analysieren. Einen Mittelwert über ungleiche Textsorten vermeiden.
6. Die linguistischen Ebenen aus `references/analyse-methodik.md` von der Wortbildung bis zur Informationsstruktur untersuchen.
7. Quantitative Marker nur zusammen mit Originalbelegen und ihrer pragmatischen Funktion bewerten. Belege immer als kurze wörtliche Zitate mit Auslassungspunkten (…) wiedergeben, niemals paraphrasieren.
8. Jede Regel mit Funktion, mehreren Belegen, Geltungsgrenze, Dosierung und Gegenbeispielen dokumentieren.
9. Ein Positivprofil und einen ergänzenden Prüfpass erzeugen. Eine Verbotsliste darf niemals das Positivprofil ersetzen.

Als Ergebnis im Projektordner anlegen oder aktualisieren:

- `korpus-index.md` mit Herkunft und Status aller Quellen
- `stilprofil.md` mit registerübergreifenden und registerspezifischen Regeln
- `register.md` mit den belegten Kommunikationssituationen
- `pruefpass.md` mit wiederholt nachgewiesenen Fremdmustern und Autorenkorrekturen

Unsichere Herkunft oder fehlende Registerabdeckung transparent benennen. Nur nachfragen, wenn die fehlende Information die Zuordnung oder das Ergebnis tatsächlich verändern würde.

### Schreibmodus

Vor einem Schreibauftrag `stilprofil.md`, `register.md`, `pruefpass.md` und eine passende freigegebene Korpusprobe lesen.

1. Textsorte, Adressat, Zweck und Textniveau bestimmen.
2. Das passende Register wählen. Stil und fachliches Niveau getrennt behandeln.
3. Den Inhalt vollständig und ohne neue Tatsachen formulieren.
4. Positive Konstruktionen mit ihrer dokumentierten Dosierung verwenden.
5. Den Entwurf Satz für Satz gegen den Prüfpass kontrollieren.
6. Bei Unsicherheit eine schlichte, vollständige Konstruktion wählen, statt ein vermeintliches Stilmerkmal zu erfinden.

Bei Schreib- und Überarbeitungsaufträgen ausschließlich den fertigen Text ausgeben, sofern keine Erläuterung verlangt wurde. Zitate bleiben wörtlich unverändert.

### Profil aktualisieren

Neue harte Regeln nur übernehmen, wenn sie durch mehrere sicher manuelle oder ausdrücklich redigierte bzw. abgenommene Texte belegt sind. Ein einzelner neuer abgenommener Text, der eine Konstruktion nur einmal enthält, wird ausdrücklich als unsichere Beobachtung eingeordnet und nicht als harte Regel. Die Antwort sagt dies klar und schlägt vor, die Beobachtung im Abschnitt „Unsichere Beobachtungen“ des Profils zu führen. Erst wiederholte, funktional vergleichbare Korrekturen begründen eine allgemeine oder registerspezifische Regel.

Möglicherweise KI-gestützte oder in der Entstehung unklare Texte dürfen vorhandene Regeln bestätigen, aber keine neue harte Regel allein begründen. Flüchtigkeitsfehler werden dokumentiert und niemals reproduziert.

Für die Prüfung eines neuen oder geänderten Profils `references/pruefpass.md` vollständig lesen und mit unbekannten Textmustern außerhalb des Korpus testen.

## Acceptance Criteria (Abnahmekriterien)

Ein Auftrag gilt nur dann als erfüllt, wenn alle Punkte des jeweiligen Modus zutreffen:

**Analysemodus**

- [ ] Alle vier Dateien liegen vor: `korpus-index.md`, `stilprofil.md`, `register.md`, `pruefpass.md`.
- [ ] Jede harte Regel nennt Funktion, mindestens zwei wörtliche Belege, Geltungsgrenze, Dosierung und mindestens ein Gegenbeispiel.
- [ ] Jeder wörtliche Beleg ist per Volltextsuche im bereinigten Korpus auffindbar (keine Paraphrasen, keine erfundenen Zitate).
- [ ] Register sind getrennt dokumentiert; kein Mittelwert über ungleiche Textsorten.
- [ ] Unsichere Herkunft und Registerlücken sind explizit benannt.

**Schreibmodus**

- [ ] Ausgabe ist ausschließlich der fertige Text (kein Metakommentar), sofern keine Erläuterung verlangt wurde.
- [ ] Keine neuen Tatsachen gegenüber dem Auftrag; Zitate wörtlich unverändert.
- [ ] Jede verwendete Konstruktion entspricht Dosierung und Register aus `stilprofil.md`/`register.md`.
- [ ] Der Entwurf ist Satz für Satz gegen `pruefpass.md` geprüft.

**Profilaktualisierung**

- [ ] Neue harte Regeln sind durch mehrere sicher manuelle bzw. abgenommene Belege gestützt.
- [ ] Einzelbelege erscheinen nur als Beobachtung, nicht als Regel.
- [ ] `references/pruefpass.md` wurde gelesen und das Profil mit korpusfremden Mustern getestet.

## Examples (Beispiele)

**Beispiel 1 – Analyse**: Auftrag „Analysiere meinen Stil anhand von `korpus/`". Ausgabe: Antwort mit Registerüberblick plus vier Dateien (`korpus-index.md`, `stilprofil.md`, `register.md`, `pruefpass.md`); jede Regel im Profil mit Funktion, wörtlichen Belegen, Geltung, Dosierung und Gegenbeispielen.

**Beispiel 2 – Schreibauftrag**: Auftrag „Schreib mir einen Newsletter-Absatz zu [Sachverhalt] im Stil meiner Texte" (mit vorhandenem `stilprofil.md`/`register.md`). Ausgabe: ausschließlich der fertige Text im belegten Register – ohne Anrede im öffentlichen Register, mit nicht-subjektiven Vorfeldern, ohne neue Fakten und ohne Metakommentar.

**Beispiel 3 – Vorwärtstest**: Für die Profilprüfung Aufgaben außerhalb des Korpus verwenden (z. B. neues Thema, zwei Register), denselben Ausgangsinhalt mit und ohne Profil vergleichen und nach `pruefpass.md` bewerten.

## Troubleshooting (Fehlerbehandlung)

- **Weniger als 2 Texte je Register:** keine harten Regeln aufstellen; nur Beobachtungen sichern und dem Nutzer als Einschränkung nennen.
- **Korpus überwiegend KI-gestützt oder unklarer Herkunft:** keine neuen harten Regeln; unsichere Beobachtungen getrennt führen.
- **Registerlücke für eine angefragte Textsorte:** Lücke benennen und kein Profil für das fehlende Register erfinden.
- **Auftrag ohne Stilbezug** (Faktenrecherche, Übersetzung): als außerhalb des Skills zurückweisen beziehungsweise Hinweis geben.
- **Fehlende Artefakte:** Bestehen `korpus-index.md`, `stilprofil.md` usw. nicht oder sind veraltet, stehen sie vor der Analyse neu aus dem Korpus.

## Limitations (Grenzen)

- Keine persönliche Regel aus veröffentlichten Texten ableiten, deren Urheberschaft unklar ist.
- Keine Formulierung aus dem Korpus als wiederverwendbaren Textbaustein behandeln.
- Keine Satzlängenwerte ohne Analyse der zugrunde liegenden Konstruktionen interpretieren.
- Keine privaten Korpustexte in öffentliche Downloads oder Ausgaben kopieren, sofern dies nicht ausdrücklich verlangt wurde.
- Keine allgemeine Regel aus bloßer Häufigkeit, einer einzelnen Textsorte oder einem einzelnen Beispiel bilden.

## Qualitätssicherung (Selbstprüfung)

- `evals/evals.json` enthält wiederholbare Testfälle (Analyse, Schreibmodus, Profilaktualisierung) mit klaren Assertions.
- Externe Prüfung: `npx -y -p agent-skill-manager@2.15.0 asm eval .` und `skillevaluator validate .` (NVIDIA SkillEvaluator).
- Bewusste Abweichungen (README → Evaluierung): Root-Dokumente für GitHub behalten, `metadata.*`-Frontmatter zugunsten von `asm`, Standalone-Repo statt Monorepo-Layout.
