# Prüfpass-Methodik: Profilprüfung mit korpusfremden Mustern

Dieser Leitfaden beschreibt, wie ein neues oder geändertes Stilprofil mit unbekannten Textmustern außerhalb des Korpus getestet wird (Vorwärts- oder Blindtest). Ziel ist zu prüfen, ob das Profil verallgemeinert und nicht nur den Trainingskorpus auswendig lernt.

## 1. Zweck der Profilprüfung

- **Generalisierbarkeit prüfen:** Funktioniert das Profil bei neuen Themen und Textsorten?
- **Überanpassung erkennen:** Werden Korpusformulierungen unbemerkt reproduziert?
- **Registertrennung validieren:** Werden die Register auch bei neuen Inhalten korrekt unterschieden?
- **Fremdmuster-Resistenz testen:** Widersteht der Text typische KI-/Fremdmuster aus dem Prüfpass?

## 2. Testdesign (Vorwärtstest)

### 2.1 Testaufgaben wählen

Aufgaben außerhalb des Korpus verwenden:

- **Neues Thema:** Ein Sachverhalt, der im Korpus nicht vorkommt
- **Zwei Register:** Dieselbe Information für beide belegten Register aufbereiten
- **Grenzfall:** Eine Textsorte, die nahe an einem belegten Register liegt, aber nicht identisch ist

**Beispiele:**
- Korpus enthält E-Mails und Newsletter → Teste eine interne Kurznachricht und eine Pressemitteilung
- Korpus behandelt Technikthemen → Teste ein Personalthema oder eine Veranstaltungsankündigung

### 2.2 Kontrollierte Vergleichsbedingung

Denselben Ausgangsinhalt zweimal bearbeiten:

| Durchgang | Profil | Zweck |
|-----------|--------|-------|
| A | Ohne Stilprofil | Baseline: Wie schreibt der Agent ohne Stilvorgabe? |
| B | Mit Stilprofil | Test: Verbessert das Profil den Text im Sinne der Regeln? |

Die Differenz zwischen A und B zeigt, ob das Profil einen messbaren Effekt hat.

### 2.3 Blindbewertung

Wenn möglich, die erzeugten Texte ohne Kennzeichnung der Bedingung (A/B) bewerten lassen. Verhindert Bestätigungsfehler.

## 3. Bewertungskriterien

Jeden Testtext gegen folgende Dimensionen prüfen:

### 3.1 Regeleinhaltung

- [ ] Werden die Positivkonstruktionen aus `stilprofil.md` verwendet?
- [ ] Ist die dokumentierte Dosierung eingehalten (nicht gehäuft, nicht fehlend)?
- [ ] Entspricht die Ausgabe dem gewählten Register aus `register.md`?

### 3.2 Fremdmuster-Vermeidung

- [ ] Keine Superlative oder Marketing-Sprache (sofern im Prüfpass als Fremd-muster dokumentiert)
- [ ] Keine unbelegten Behauptungen oder Totalisierungen
- [ ] Keine unerwünschten Anglizismen
- [ ] Keine wörtlichen Übernahmen aus dem Korpus

### 3.3 Inhaltliche Korrektheit

- [ ] Keine neuen Tatsachen gegenüber dem Auftrag
- [ ] Zitate wörtlich unverändert
- [ ] Vollständige Informationsübermittlung

### 3.4 Natürlichkeit

- [ ] Klingt der Text wie vom Autor geschrieben (nicht wie eine Regelsammlung)?
- [ ] Wirken die Konstruktionen organisch oder aufgesetzt?
- [ ] Bei Unsicherheit: Schlichte, vollständige Konstruktion bevorzugt?

## 4. Prüfpass-Artefakt verwenden

Das im Analysemodus erzeugte `pruefpass.md` (Projektordner, nicht diese Referenz) enthält:

- **Fremdmuster:** Wiederholt nachgewiesene KI-/Fremdmuster mit Belegen
- **Autorenkorrekturen:** Dokumentierte Korrekturen des Autors
- **Positivmuster:** Erwünschte Konstruktionen zur Gegenprobe

Beim Test jeden Satz des Entwurfs gegen diese Liste prüfen:

```
Für jeden Satz:
1. Enthält er ein Fremdmuster? → Umformulieren
2. Nutzt er eine Positivkonstruktion? → Dosierung prüfen
3. Ist er register-konsistent? → Registerregeln anwenden
4. Enthält er neue Fakten? → Streichen oder zurückfragen
```

## 5. Ergebnisse dokumentieren

Für jeden Testlauf festhalten:

```markdown
## Testprotokoll: [Datum]

### Testaufgabe
- Thema:
- Register:
- Abweichung vom Korpus:

### Ergebnis mit Profil (Bedingung B)
- Verwendete Konstruktionen:
- Fremdmuster gefunden:
- Abweichungen vom Profil:

### Vergleich ohne Profil (Bedingung A)
- Unterschiede zu B:
- Profil-Effekt:

### Bewertung
- [ ] Profil verallgemeinert korrekt
- [ ] Profil überanpasst (Korpus-Formulierungen reproduziert)
- [ ] Registertrennung funktioniert
- [ ] Nachbesserung nötig: [Details]

### Maßnahmen
- Profil anpassen: [Welche Regeln?]
- Neue unsichere Beobachtungen: [Welche?]
- Prüfpass erweitern: [Neue Fremdmuster?]
```

## 6. Wann nachbessern?

| Befund | Maßnahme |
|--------|----------|
| Profil reproduziert Korpusformulierungen wörtlich | Regel präzisieren: „Nicht als Textbaustein verwenden" |
| Konstruktionen werden gehäuft | Dosierung im Profil klarer fassen |
| Register werden vermischt | Registerbeschreibung schärfen, Trennkriterien präzisieren |
| Neue Fremdmuster tauchen auf | Prüfpass erweitern, Positivprofil ergänzen |
| Profil hat keinen messbaren Effekt | Regeln zu vage → mit Belegen und Gegenbeispielen schärfen |

## 7. Grenzen des Tests

- Ein einzelner Vorwärtstest beweist keine generelle Verallgemeinerung
- Bei neuen Registern (nicht im Korpus belegt) kein Profil erfinden — Lücke benennen
- Quantitative Aussagen erst ab etwa 5 getesteten Texten je Register treffen
