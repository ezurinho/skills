---
name: dnl-rcd__solo-ai-sdlc-de
description: Leitet den vollständigen, allein durchgeführten und KI-gestützten Softwareentwicklungs-Workflow von der Produktintention über Nutzerreise, User Stories, UX-Realisierungen, Implementierungsdesign, vertikale Implementierungsscheiben mit BDD-Spezifikationen bis zu zentralen Kanban-Aufgaben. Verwende dieses Skill als einzigen Einstiegspunkt zum Erstellen, Überarbeiten, Bewerten, Verknüpfen oder Auswählen dieser Artefakte und bewahre dabei ihre Zuständigkeitsgrenzen.
---

# Solo-KI-gestützter SDLC

Version: `0.1.0`

Verwende dieses Bundle als einzigen Einstieg in die zugehörigen Workflow-
Prompt-Skills und Arbeitsentwürfe. Bewahre die Zuständigkeit jedes Artefakts,
statt die gesamte Kette in ein Dokument oder einen einzigen Vorgang zu
verdichten.

## Bei jedem Aufruf beginnen

1. Lies `references/workflow-overview.md` vollständig. Behandle sie als
   aktuelle maßgebliche Workflow- und Routing-Referenz.
2. Prüfe das Projekt und seine vorhandenen Produkt-, Reise-,
   Implementierungs- und Projektmanagement-Artefakte, bevor du Änderungen
   vorschlägst oder vornimmst.
3. Bestimme den einen Workflow-Übergang, den die Anfrage verlangt.
4. Lies nur den in der Routing-Tabelle genannten operationsbezogenen Entwurf.
5. Benenne jeden Konflikt zwischen aktuellem Projekt, Übersicht und älterem
   Entwurf, bevor du handelst. Befolge die folgende Rangordnung.

Für Orientierung, Bewertung, Fragen zu Beziehungen zwischen Artefakten oder
die Entscheidung über den nächsten Schritt genügt möglicherweise die
Übersicht allein.

## Autorität und Reifegrad

Wende Quellen in dieser Reihenfolge an:

1. Die aktuelle Anfrage und ausdrückliche Entscheidungen der nutzenden Person.
2. Aktuelle Projektartefakte, wenn sie akzeptierte Projektwahrheit enthalten.
3. `references/workflow-overview.md`.
4. Der relevante operationsbezogene Entwurf.
5. Ältere installierte Prompt-Skill-Implementierungen.

Die enthaltenen Operationsentwürfe sind Arbeitsunterlagen und nicht allesamt
gleich aktuelle Verträge. Einige enthalten noch frühere Konventionen wie
`use case`, `uc1`, direkte Story-Dateien oder die Struktur vor dem Bundle, die
von Übersicht und Experiment inzwischen überholt wurden. Nutze die weiterhin
gültige Begründung und die ausführlichen Abschnitte, stelle aber keine alte
Konvention wieder her, wenn Übersicht oder aktuelles Projekt eine neuere
festlegen.

Führe den installierten Reise-Synchronisierer nicht gegen das experimentelle
verschachtelte Story-Bundle-Layout aus, bevor seine Kompatibilität bestätigt
ist. Die Übersicht dokumentiert diese Versionsgrenze ausdrücklich.

## Gewünschten Vorgang routen

| Gewünschtes Ergebnis | Nach der Übersicht lesen | Erzeugen oder aktualisieren |
| --- | --- | --- |
| Warum das Produkt existiert formulieren oder überarbeiten | `references/product-intention-draft.md` | `docs/product/intention.md` |
| Nutzerreise erstellen, überarbeiten, prüfen oder synchronisieren | `references/journey-map-draft.md`, danach das tatsächliche Layout des Projekts | `docs/product/journey/` |
| Eine auf der Reise beruhende User Story erstellen oder überarbeiten | `references/user-story-next-draft.md`, Ausgangszustand, Zielzustand soweit bekannt und benachbarte Stories | Ein kanonisches `.story.md`-Bundle |
| Eine konkrete UX-Realisierung erstellen, überarbeiten oder vergleichen | `references/ux-realization-draft.md`, ausgewählte Story und beide Endzustände | Eine semantische `.ux.md`-Datei und ihr Wireframe |
| Technische Realisierung einer UX-Realisierung entwerfen | Implementierungsbrücken-Abschnitte aus `references/workflow-overview.md` | Eine `implementation-design.md` |
| Eine vertikale Implementierungsscheibe definieren | Abschnitte zu vertikalen Scheiben und BDD in `references/workflow-overview.md` | Ein Scheiben-Bundle mit `slice.md`, einer semantischen `.feature`-Datei und später erzeugtem `_tasks.md` |
| Eine kleine Scheibe entscheiden-zuerst spezifizieren oder Punkt für Punkt umsetzen | Zusätzlich das Prompt-Skill `;ps-vertikale-scheibe` (Ordner `vertikale-scheibe/`) | Spezifikation der Scheibe; auf Wunsch WBS; Umsetzung nur nach deiner Bestätigung je Punkt |
| Ausführbares Verhalten entdecken und formulieren | BDD-Abschnitte der Übersicht sowie Story und ausgewählte UX-Realisierung | Konkrete, beobachtbare Gherkin-Szenarien in der `.feature`-Datei der Scheibe |
| Eine beschriebene Scheibe in Aufgaben zerlegen oder Aufgaben verschieben | Kanban-Abschnitte der Übersicht; beim etablierten Board-Vorgang zusätzlich `/Users/daniel/Library/Application Support/espanso/match/prompt-skills/kanban-task-breakdown/trigger.yml` | Kanonische Aufgabenkarten unter `project-management/kanban/` |
| Mehrere Artefakte prüfen oder harmonisieren | Alle für die erkannten Unstimmigkeiten relevanten Referenzen | Standardmäßig einen Bericht; Änderungen nur auf ausdrückliche Anfrage |

## Artefaktkette bewahren

```text
Produktintention
  → Zustände der Nutzerreise
  → ein User-Story-Übergang
  → eine konkrete UX-Realisierung
  → Implementierungsdesign
  → eine vertikale Implementierungsscheibe
  → ausführbare BDD-Beispiele
  → kanonische Kanban-Aufgaben
  → implementiertes und verifiziertes Verhalten
```

Es gelten folgende Grenzen:

- Zustände, Stories und UX-Realisierungen beschreiben ausschließlich die
  erlebte Welt der nutzenden Person.
- Verborgene Mechanismen, Architektur, Datenfluss und technische
  Entscheidungen gehören in Implementierungsartefakte.
- Führe kein separates Produkt-Feature-Artefakt ein. Das Gherkin-Schlüsselwort
  `Feature:` ist Syntax einer ausführbaren Spezifikation, keine zusätzliche
  Zuständigkeitsebene.
- Jede vertikale Implementierungsscheibe hat genau eine UX-Realisierung als
  produktseitige Mutter.
- Die vollständige Aufgabenkarte liegt ausschließlich auf dem zentralen
  Kanban-Board. Eine lokale `_tasks.md` ist eine erzeugte Rückansicht.
- Bewahre unvollständige Planung ehrlich. Erfinde keinen Zielzustand, keine
  technische Entscheidung und keine Aufgabe, nur damit die Kette vollständig
  aussieht.

## Pro Aufruf nur einen Übergang durchführen

Erstelle oder überarbeite genau ein primäres Artefakt pro Aufruf, außer die
Person verlangt ausdrücklich eine Prüfung, Synchronisierung, Migration oder
Harmonisierung mehrerer Artefakte.

Wenn ein nachgelagerter Vorgang zeigt, dass ein vorgelagertes Artefakt
wesentlich falsch ist:

1. Erkläre den entdeckten Konflikt.
2. Benenne das zuständige vorgelagerte Artefakt.
3. Frage, bevor du die angeforderte Änderung um einen inhaltlich oder
   strukturell größeren Eingriff erweiterst.
4. Verstecke die Korrektur nicht nur im nachgelagerten Artefakt.

## Vom Verhalten zur Implementierung arbeiten

Für eine vertikale Implementierungsscheibe:

1. Wähle eine konkrete UX-Realisierung.
2. Definiere in `implementation-design.md` gerade genug technisches Verhalten
   und Verantwortlichkeiten.
3. Wähle eine ausführbare End-to-End-Grenze für die Scheibe.
4. Führe BDD Discovery mit gewöhnlichen, außergewöhnlichen und
   Wiederherstellungsbeispielen durch.
5. Formuliere eine kleine repräsentative Auswahl als beobachtbare
   Nutzer-Gherkin-Szenarien.
6. Leite Entwicklungstasks erst ab, wenn Verhalten und technischer Weg
   ausreichend verstanden sind.
7. Automatisiere und implementiere jeweils ein Szenario und eine Aufgabe.
8. Behandle bestandene Szenarien als notwendig, aber nicht als ausreichend:
   Prüfe auch echte End-to-End-Grenzen, weitere Abschlussbedingungen,
   Begutachtung und Abnahme.

Selektoren, Komponentennamen, API-Aufrufe, Datenbankprüfungen und andere
verborgene Mechanismen gehören nicht in Gherkin-Szenarien.

## Schreiben und aktuelle Versionen

Vor Dateiänderungen:

- prüfe relevante Quellen und benachbarte Artefakte;
- bewahre unabhängige Arbeit der nutzenden Person;
- folge Benennungs- und Verzeichnisgewohnheiten des aktuellen Projekts;
- unterscheide kanonische Dateien von erzeugten Rückansichten;
- führe kein älteres Skript gegen ein neueres experimentelles Layout aus;
- prüfe Links, Kennungen, Dateinamen und abgeleitete Ansichten angemessen.

Wenn dieses Bundle aktualisiert wird, ersetze die enthaltenen Referenzen
bewusst, erhöhe die Bundle-Version bei Vertragsänderungen und bewahre einen
Versionssnapshot zusammen mit den anderen Workflow-Prompt-Skill-Versionen.
