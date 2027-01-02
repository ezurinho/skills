---
name: cinderzhan__gantt-planner
description: Use this skill whenever the user wants to create a project timeline, Gantt chart, schedule, roadmap, or milestone plan — and output it as a PowerPoint slide. This includes requests like "make a project plan", "create a timeline PPT", "show me the schedule as a Gantt chart", "I need a roadmap slide", "help me plan out this project", or any time the user describes a set of tasks with dates and wants a visual output. Also triggers when the user pastes a list of tasks or milestones and wants them organized into a plan. Use this skill proactively — if the user is planning any project and mentions deliverables, deadlines, or phases, offer to build a Gantt chart for them.
---

# Gantt Planner Skill

Turn a project description — however rough — into a polished Gantt chart PowerPoint slide through structured conversation, then render it with code.

---

## Overview of the process

This skill has three phases:

1. **Intake** — Understand the project tasks and structure
2. **Clarification loop** — Fill in missing details through focused questions (max 2-3 per round)
3. **Generation** — Produce a text plan for user confirmation, then render the PPTX

Never skip the confirmation step before generating. The user should always see a text summary of the plan and say "looks good" before any code runs.

---

## Phase 1 — Intake

When the user describes their project (tasks, goals, rough dates), extract:

- **Task groups** — Named sections the user defines (e.g. "Solution Design", "Testing"). If not provided, ask.
- **Tasks within each group** — What needs to get done
- **Project language** — Ask the user: "Should the slide be in English or Chinese?" (default: English if not asked)
- **Slide style** — Ask: "Which style do you prefer? (A) Dark background with colored group headers, or (B) Light professional style?" Show a brief description of each.

If the user provides a structured list, extract what you can and identify gaps. Don't ask questions you already know the answers to from context.

---

## Phase 2 — Clarification loop

This is the most important phase. Before you can build the Gantt chart, you need to know:

### Required information
1. **Project start date**
2. **Milestone dates** — Hard deadlines the user must hit (demos, presentations, deliverables). These become diamond markers on the chart.
3. **Task durations or date ranges** — Either "Task X takes 3 days" or "Task X runs 4/10–4/15"
4. **Parallel vs. sequential tasks** — Which tasks can run at the same time?
5. **Holidays/non-working days** — Any periods to exclude from the timeline (weekends are always excluded by default)

### How to ask

**Ask at most 2-3 questions per round.** Never dump all questions at once — it overwhelms the user and leads to incomplete answers.

Prioritize in this order:
1. First ask about milestone dates (hardest constraints)
2. Then ask about task groups and durations
3. Then ask about parallel tasks and holidays
4. Finally ask about style preferences (if not already answered)

**If the user gives vague answers** (e.g., "sometime in May"), push back gently: "Can you give me a specific date, or a target week? I want to make sure the chart reflects your real constraints."

**If information seems contradictory** (e.g., a task duration doesn't fit between two milestones), flag it: "I notice Task X takes 5 days but there are only 3 working days between [date A] and [date B]. Should I compress the task, adjust the milestone, or overlap it with another task?"

**Mark uncertain information clearly** — if the user says "probably around 4/20 but not sure", record it as approximate and show it with a different visual treatment (lighter bar, dashed border) or flag it in the text summary.

### Example clarification exchange

> User: "I need a project plan. We have a demo on April 17th and a big presentation to the European team around April 21-22."
>
> You: "Got it — two milestones locked in. A couple of questions to get started:
> 1. When does the project start? (I'll assume April 10th unless you tell me otherwise)
> 2. What are the main task groups you'd like to show? For example: Solution Design, Technical Development, Testing — or tell me what fits your project."

Keep rounds tight and purposeful. Once you have enough to produce a coherent plan, move to confirmation.

---

## Phase 3 — Text plan confirmation

Before writing any code, present the full plan as a text summary in this format:

```
Project: [Name]
Language: [English / Chinese]
Style: [Dark / Light]
Working days only (weekends excluded)
Holidays excluded: [list if any]

GROUPS & TASKS
──────────────
[Group 1 Name] (color: [suggested color])
  • Task A: Apr 10 – Apr 14
  • Task B: Apr 11 – Apr 15  [parallel with Task A]

[Group 2 Name] (color: [suggested color])
  • Task C: Apr 14 – Apr 16
  • Task D: Apr 10 – Apr 17  [spans full phase]

MILESTONES
──────────
  ◆ Apr 15 — Solution PPT Delivery
  ◆ Apr 17 — PO Agent Demo
  ◆ Apr 21 — Europe Team Presentation  [approximate]

WORKING DAY GAPS
────────────────
  Apr 18–21: Weekend
  May 1–5: Labor Day holiday
```

Then say: **"Does this look right? Any corrections before I generate the slide?"**

Only proceed once the user confirms. If they request changes, update the text plan and ask again — don't regenerate the PPT repeatedly from partial information.

---

## Phase 4 — PPTX generation

Do NOT write chart code from scratch. Use the bundled renderer at `scripts/render_gantt.js`. Your job is to build a JSON data file and run the script.

### Step 1 — Install dependencies and copy script

Find the skill directory (it contains this SKILL.md). Then:

```bash
cd /tmp && npm install pptxgenjs 2>/dev/null | tail -1
cp <skill-dir>/scripts/render_gantt.js /tmp/render_gantt.js
```

### Step 2 — Build `gantt_input.json`

Create `/tmp/gantt_input.json` following this schema (read the top of `render_gantt.js` for the full schema comment):

```json
{
  "title": "My Project",
  "style": "dark",
  "language": "en",
  "cols": [
    { "label": "4/10", "wk": "WK1", "type": "work" },
    { "label": "4/13", "wk": "WK1", "type": "work" },
    { "label": "WKD",  "wk": "",    "type": "gap"  },
    { "label": "4/14", "wk": "WK2", "type": "work" }
  ],
  "groups": [
    {
      "label": "Solution Design",
      "tasks": [
        { "label": "Architecture", "startIdx": 0, "endIdx": 1 }
      ]
    }
  ],
  "milestones": [
    { "colIdx": 3, "label": "Design Review", "above": true }
  ]
}
```

**Building the `cols` array** — iterate calendar days from project start to end:
- Skip Saturdays (day 6) and Sundays (day 0)
- Skip holiday dates
- After each Friday (or day before a holiday block), insert one `{ "label": "WKD", "wk": "", "type": "gap" }` entry (or `"HOL"` for holidays)
- Assign `wk` by counting weeks from the project start date, resetting each Monday

**`startIdx` / `endIdx`** — zero-based indices into the `cols` array (counting only `type: "work"` columns does NOT work — count ALL entries including gaps). A task's `startIdx` is the col-array index of its first working day; `endIdx` is the index of its last working day.

**Milestone `colIdx`** — the col-array index of the day the milestone falls on.

**Milestone positioning options** (add to each milestone object as needed):
- `"above": true` — place label above the chart (default alternates above/below)
- `"lbxForce": 10.46` — override the auto-computed horizontal label position (in inches) when near the right edge or overlapping another label
- `"aboveShift": 0.64` — push an above-label down by this many inches when two above-labels would otherwise overlap

### Step 3 — Preview positions (important for milestones near right edge)

Before running the full render, add a quick `console.log` to check milestone x positions:

```bash
node -e "
const cols = $(cat /tmp/gantt_input.json | node -e \"const d=require('fs').readFileSync('/tmp/gantt_input.json');const j=JSON.parse(d);process.stdout.write(JSON.stringify(j.cols))\");
const SW=13.3, ML=2.7, GAP=0.30;
const workCols = cols.filter(c=>c.type==='work').length;
const gapCols  = cols.filter(c=>c.type==='gap').length;
const colW = (SW - ML - gapCols*GAP) / workCols;
let x=ML; cols.forEach((c,i)=>{const w=c.type==='gap'?GAP:colW; console.log(i,c.label,x.toFixed(2)); x+=w;});
"
```

If any milestone's `mx = colX[colIdx] + colW/2` exceeds `SW - 0.60`, set `lbxForce` to clamp it inside the slide.

### Step 4 — Run the renderer

```bash
node /tmp/render_gantt.js /tmp/gantt_input.json /tmp/output.pptx
```

### Step 5 — Visual QA

```bash
cd /tmp && soffice --headless --convert-to pdf output.pptx 2>/dev/null
pdftoppm -jpeg -r 150 /tmp/output.pdf /tmp/slide
```

Read the generated image (`/tmp/slide-1.jpg`) and verify:
- All milestone labels are visible and non-overlapping
- Legend is fully within the slide bottom edge
- No task label text is truncated in the left column
- Gap columns (WKD/HOL) are clearly narrower and darker than working columns
- Task bars span exactly the correct columns

If anything looks wrong, adjust the JSON (add `lbxForce`, `aboveShift`, or fix task indices) and re-run. Do not modify `render_gantt.js` itself unless there is a rendering bug.

### Step 6 — Save output

```bash
cp /tmp/output.pptx /sessions/wizardly-zen-tesla/mnt/outputs/[ProjectName]_Gantt.pptx
```

(Replace spaces with underscores in the filename.)

Provide a `computer://` download link and a one-sentence summary of what was generated.

---

## Common pitfalls to avoid

- **Never modify `render_gantt.js`** to hardcode project data — always pass a JSON file
- **`startIdx`/`endIdx` count ALL cols**, not just working cols — gaps count too
- **Milestone `colIdx`** must point to an actual working day column in the array
- **Milestones near the right edge** (colIdx > 80% of total cols): always use `lbxForce` to clamp the label position
- **Two above-labels that are horizontally close**: use `aboveShift` on one of them to stagger vertically
- **Holiday gap label**: use `"label": "HOL"` (not "WKD") for holiday gap columns so the chart legend is correct
