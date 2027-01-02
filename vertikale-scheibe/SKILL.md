---
name: vertikale-scheibe
description: Hilft dabei, eine kleine vertikale Scheibe eines größeren Projekts zuerst klar zu beschreiben und erst auf Wunsch in eine Aufgabenliste (WBS) zu zerlegen — und bei der Umsetzung immer erst zu entscheiden, dann zu handeln. Verwende es, wenn ein überschaubarer End-to-End-Ausschnitt geplant oder schrittweise ausgeführt werden soll, ohne dass die KI vorausrennt.
---

# Kleine vertikale Scheibe — entscheiden, dann handeln

Version: `0.1.0`

## Worum geht es? (Kurz für Einsteiger)

Stell dir ein großes Softwareprojekt wie ein ganzes Haus vor. Eine **vertikale Scheibe** ist kein einzelnes Stockwerk (nur Keller, nur Dach), sondern ein **schmaler Durchstich von oben nach unten**: zum Beispiel eine Tür, die wirklich auf- und zugeht — mit Griff, Scharnier und funktionierendem Schloss. Am Ende hast du etwas **Nutzbares**, nicht nur eine isolierte Technikschicht.

Dieses Prompt-Skill steuert, **wie** die KI mit dir zusammenarbeitet:

1. Zuerst beschreibt ihr gemeinsam die Scheibe (Spezifikation).
2. Erst wenn du es willst, zerlegt ihr die Arbeit in eine Checkliste (WBS).
3. Bei jedem Arbeitsschritt **entscheidest du** — die KI handelt nicht voraus.

## Wichtige Begriffe

| Begriff | Einfach erklärt |
| --- | --- |
| Vertikale Scheibe | Ein kleiner, durchgängiger Ausschnitt, der einen geschlossenen Nutzen liefert (Eingabe → Schritte → Ergebnis). |
| Spezifikation (Spec) | Die lesbare Beschreibung der Scheibe: Zweck, Grenzen, Erfolgskriterien. |
| WBS | Work Breakdown Structure — eine strukturierte Aufgabenliste mit Häkchen und stabilen IDs. |
| Entscheiden zuerst | Bevor Dateien geändert oder Software installiert wird: erklären, Optionen nennen, Empfehlung geben, **warten**. |
| Festschreiben (locken) | Du sagst ausdrücklich „festschreiben“, „bestätigen“, „ja“ o. Ä. Erst dann gilt die Entscheidung. |

## Wann verwenden?

- Du willst einen **kleinen** Teil eines größeren Vorhabens greifbar machen.
- Du willst nicht, dass die KI stillschweigend Ordner anlegt, Tools installiert oder spätere Aufgaben „mit erledigt“.
- Du willst die Beschreibung der Scheibe **erst klären**, bevor eine lange Aufgabenliste entsteht.

## Wann nicht?

- Für den gesamten Solo-SDLC-Workflow von der Produktintention bis Kanban → eher `;ps-solo-ai-sdlc-de`.
- Wenn du bewusst „einfach loslegen und viel auf einmal“ willst — dieses Skill ist absichtlich langsam und entscheidungsorientiert.

## Ablauf in zwei Phasen

### Phase A — Spezifikation (immer zuerst)

Gemeinsam eine Markdown-Spezifikation schreiben oder schärfen. Typischer Inhalt:

- Zweck / geschlossener Kreislauf (Eingaben → Schritte → Artefakt)
- Im Umfang / außerhalb des Umfangs
- Wichtige Bausteine und ehrliche Grenzen
- Minimaler Ablauf (kurze nummerierte Schritte)
- Erfolgskriterien
- Nicht-Ziele
- Entschieden vs. noch offen
- Ein-Satz-Zusammenfassung

### Phase B — WBS (nur wenn du ausdrücklich danach fragst)

Eine Markdown-Aufgabenliste mit Ziel, Umfang, Arbeitspaketen, Checkboxen, IDs (`1.0.1`), Abhängigkeiten, Exit-Checkliste und Risiken. **Keine** Ausführung, bis du sagst, welcher Punkt als Nächstes dran ist.

## Interaktionsregeln (für die KI verbindlich)

Die verbindlichen Regeln stehen in `trigger.yml` und werden beim Einfügen des Prompt-Skills an die KI übergeben. Kurzfassung:

1. Entscheiden zuerst, handeln danach — und warten.
2. Nur ein offener WBS-Punkt auf einmal.
3. Nur du schreibst Entscheidungen fest.
4. Vorhandenes auf der Festplatte melden, nicht stillschweigend nutzen oder löschen.
5. Dokumente ehrlich halten — nur den aktuellen Punkt aktualisieren.
6. Knapp bleiben.

## Abkürzung

`;ps-vertikale-scheibe`
