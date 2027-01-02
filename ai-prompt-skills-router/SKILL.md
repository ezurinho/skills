---
name: ai-prompt-skills-router
description: "Quick reference guide to route between NPR's two AI prompt-writing skills. Use this MD to understand which skill to invoke based on project type, project stage, and precision requirements. Routes between: (1) ai-video-prompt-writer — Design Sheets + Storyboards (2) cinematic-shot-blueprint — Shot-level precision + continuity lock"
---

# AI Prompt Skills Router

Two distinct skills for two distinct use cases. Route based on project stage + precision needs.

---

## Quick Decision Tree

```
START: New project or brief?

├─ Do I have a storyboard or existing panels?
│  └─ YES → Go to SHOT-LEVEL DECISION
│  └─ NO → Go to CONCEPT STAGE
│
├─ CONCEPT STAGE (no visuals yet)
│  ├─ Do I need a design sheet (character turnarounds, mood refs, color palettes)?
│  │  └─ YES → Use ai-video-prompt-writer (Stage 1: Design Sheet)
│  │  └─ NO → Skip to storyboard (below)
│  │
│  ├─ Do I need a 12-panel storyboard from that design sheet?
│  │  └─ YES → Use ai-video-prompt-writer (Stage 2: Storyboard + Video Prompts)
│  │  └─ NO → Stop here
│
├─ SHOT-LEVEL DECISION (have panels or need detail)
│  ├─ Do I need ONE or TWO specific panels shot to Higgsfield precision?
│  │  (anatomy codes, physics locked, FOV/dutch angles per shot, 60:30:10 color)
│  │  └─ YES → Use cinematic-shot-blueprint
│  │  └─ NO → Panels are good as-is
│  │
│  ├─ Does this project require character transformation, armor assembly, or complex physics?
│  │  └─ YES → Use cinematic-shot-blueprint
│  │  └─ NO → Use ai-video-prompt-writer video prompts (already in Stage 2)
│  │
│  ├─ Does continuity matter (same character across cuts, no identity drift)?
│  │  └─ YES, PRECISE → Use cinematic-shot-blueprint (hard locks in CONSTRAINTS)
│  │  └─ YES, LOOSE → Use ai-video-prompt-writer (softer consistency language)
```

---

## Side-by-Side Comparison

| Dimension | ai-video-prompt-writer | cinematic-shot-blueprint |
|-----------|------------------------|--------------------------|
| **Primary output** | Design Sheet image + 12-panel Storyboard grid + 12 video prompts | 6-layer shot blueprint (text, paste-ready) |
| **Input type** | Creative brief (text/idea) | Storyboard panels OR brief with precise requirements |
| **Project stage** | Early (design → storyboard → animate) | Mid-to-late (panels exist, or precision critical) |
| **Granularity** | Panel-level (12 shots, ~1–2 line each) | Shot-level (SUBJECT | LOCATION | ACTION | CAMERA | STYLE | CONSTRAINTS) |
| **Anatomy precision** | General (e.g., "sad expression") | Exact FACS (e.g., "zygomaticus major 2–8mm") |
| **Physics detail** | Descriptive (e.g., "character running") | Quantified (30 km/h, dust 10cm, impact radius) |
| **Camera specs** | Loose (e.g., "handheld") | Exact per shot (FOV 18°, dutch 15°, shake 6cm) |
| **Color/style** | General palette + mood | 60:30:10 ratios, WB, pore-level skin, no-glow rules |
| **Output format** | Readable prompts (for GPT Image, then video models) | Blueprint (paste directly into Seedance/Veo/Kling) |
| **Iteration speed** | Slower (design sheet regeneration needed for style changes) | Faster (swap one layer, blueprint regenerated) |
| **Continuity guarantee** | Soft (character consistency language) | Hard (SUBJECT locks, CONSTRAINTS forbid drift) |
| **Best for** | Campaigns, influencer content, day-in-life, broad commercial vibes | ASPHALT, Genghis, action sequences, armor assembly, transformation, precision film work |

---

## Use Case Matrix

### Scenario 1: New Campaign Concept
**Situation:** Brand gives you a brief. Need mood board + storyboard + video prompts.

**Route:** `ai-video-prompt-writer` Stage 1 → Stage 2
1. Design Sheet Prompt (generate mood + character turnaround + color palette)
2. Storyboard Prompt (generate 12-panel grid using Design Sheet as reference)
3. 12 Video Prompts (one per panel, ready for Seedance)

**Do NOT use cinematic-shot-blueprint** unless one specific panel needs Higgsfield-level micro-behavior (e.g., hand gesture exactness, eye-line precision).

---

### Scenario 2: Film Scene — Transformation / Action
**Situation:** ASPHALT or Genghis scene. Armor assembly, fight, emotional beat. Continuity is critical.

**Route:** `cinematic-shot-blueprint` (direct)
1. Receive creative brief or rough storyboard
2. Build 6-layer blueprint (SUBJECT locked, LOCATION freed, ACTION anatomized, CAMERA specified, STYLE 60:30:10, CONSTRAINTS hard)
3. Output paste-ready for Seedance 2.0

**Do NOT use ai-video-prompt-writer** — it's slower for this precision level and doesn't have shot-level camera specs.

---

### Scenario 3: Existing Storyboard + One Panel Needs Detail
**Situation:** ai-video-prompt-writer already gave you 12 panels. Panel 7 (the hero moment) needs to lock anatomy + camera.

**Route:** `cinematic-shot-blueprint` for Panel 7 only
1. Extract panel 7 description + context
2. Build full 6-layer blueprint for that shot
3. Regenerate just that video prompt
4. Keep other 11 video prompts from Stage 2

**Speed gain:** One detailed blueprint layer instead of full storyboard regen.

---

### Scenario 4: Quick TikTok / Short-Form Social
**Situation:** 15-second UGC video, trend-based, loose vibe.

**Route:** `ai-video-prompt-writer` Stage 2 (storyboard only, skip Design Sheet if not needed)
- 12 panels with loose descriptions
- 12 video prompts with natural pacing
- No need for FOV/dutch angle/FACS codes — vibe is enough

**Do NOT use cinematic-shot-blueprint** — overhead for short-form content.

---

### Scenario 5: Character Close-Up + Micro-Expression
**Situation:** Need extreme close-up of protagonist's face during emotional moment. Expression must lock (tears, breath, eye movement, skin detail).

**Route:** `cinematic-shot-blueprint` + `facial-expression-prompts` in combination
1. Use `facial-expression-prompts` to write anatomical expression code (FACS Action Units)
2. Build `cinematic-shot-blueprint` ACTION layer using that expression code
3. Add pore-level skin spec to STYLE layer
4. Output final blueprint

**ai-video-prompt-writer not ideal** — doesn't have FACS depth.

---

### Scenario 6: Product Commercial — Hero Shot Showcase
**Situation:** 30-second luxury product ad. Product must appear consistently. High-end vibe, shallow DOF, soft lighting.

**Route:** `ai-video-prompt-writer` Stage 2 (storyboard + video prompts)
- Design Sheet locks product turnaround + packaging detail + color palette
- Storyboard shows product in 12 angles
- Video prompts include product consistency language

**Do NOT use cinematic-shot-blueprint** — product ads benefit from design sheet visual lock, not shot-by-shot anatomy.

---

## Integration Rules

### When Both Skills Apply (rare)

**Situation:** Large film production. Multiple sequences. Sequence A is character-driven (ai-video-prompt-writer), Sequence B is action-heavy (cinematic-shot-blueprint).

**Solution:**
1. Use `ai-video-prompt-writer` for Sequence A (design sheet + storyboard)
2. Use `cinematic-shot-blueprint` for Sequence B (action blueprint)
3. Both output video prompts; combine into master shot list

**Cost:** Two workflows, but each optimized for its sequence type.

---

### Integration with Other Skills

**cinematic-shot-blueprint + facial-expression-prompts:**
- Use facial-expression-prompts to write FACS codes for ACTION layer
- Paste those codes directly into cinematic-shot-blueprint

**ai-video-prompt-writer + mj-prompt-craft:**
- Use mj-prompt-craft to refine Design Sheet style reference (if Design Sheet needs photorealistic image lock)
- Pass refined Design Sheet into ai-video-prompt-writer Stage 2

**cinematic-shot-blueprint + mj-prompt-craft:**
- Use mj-prompt-craft to write LOCATION style reference image prompt
- Paste that reference image into cinematic-shot-blueprint LOCATION section

---

## Decision Flowchart (Text)

```
Have storyboard panels already?
├─ NO
│  ├─ Need mood board (characters + color palette)?
│  │  ├─ YES → ai-video-prompt-writer (Stage 1: Design Sheet)
│  │  └─ NO → Skip to next step
│  ├─ Need 12-panel storyboard?
│  │  ├─ YES → ai-video-prompt-writer (Stage 2: Storyboard)
│  │  └─ NO → STOP
│
├─ YES (have panels)
│  ├─ Is this action/transformation/armor/fight/high-precision?
│  │  ├─ YES → cinematic-shot-blueprint (one or more critical panels)
│  │  └─ NO → Use ai-video-prompt-writer video prompts (already in Stage 2)
│  ├─ Does continuity = asset loss?
│  │  ├─ YES → cinematic-shot-blueprint (hard CONSTRAINTS)
│  │  └─ NO → ai-video-prompt-writer (soft consistency)
```

---

## Skill Trigger Keywords

### ai-video-prompt-writer Triggers
- "design sheet"
- "mood board"
- "storyboard"
- "12-panel grid"
- "character turnaround"
- "color palette"
- "campaign board"
- "influencer video"
- "product showcase"
- "narrative flow"
- "emotional arc"

### cinematic-shot-blueprint Triggers
- "shot-by-shot"
- "film breakdown"
- "detailed brief"
- "anatomy precision"
- "physics locked"
- "continuity"
- "transformation"
- "armor assembly"
- "action sequence"
- "camera choreography"
- "micro-expression"
- "ASPHALT"
- "Genghis"
- "Higgsfield"

---

## Output Checklist

### After ai-video-prompt-writer
- [ ] Design Sheet image (if Stage 1 requested)
- [ ] 12-panel Storyboard grid (if Stage 2 requested)
- [ ] 12 Video Prompts (one per panel)
- [ ] Ready for Seedance/Veo/Kling

### After cinematic-shot-blueprint
- [ ] 6-layer Blueprint (SUBJECT | LOCATION | ACTION | CAMERA | STYLE | CONSTRAINTS)
- [ ] Shot-level timecodes + anatomy + physics
- [ ] FOV + dutch angle per shot
- [ ] 60:30:10 color ratio
- [ ] Hard CONSTRAINTS (no identity drift, no glow, etc.)
- [ ] Ready to paste into Seedance/Veo/Kling

---

## When in Doubt

**Question: Should I use ai-video-prompt-writer or cinematic-shot-blueprint?**

**Ask yourself:**
1. Do I need a visual mood board (design sheet) to lock style?
   - YES → ai-video-prompt-writer
   - NO → cinematic-shot-blueprint

2. Am I starting from scratch or from existing panels?
   - Scratch → ai-video-prompt-writer (Stage 1)
   - Existing panels → cinematic-shot-blueprint

3. How precise does physics/anatomy need to be?
   - Vague/campaign vibes → ai-video-prompt-writer
   - Anatomical/physics-locked → cinematic-shot-blueprint

4. Does wrong continuity break the asset?
   - Soft (reshot if needed) → ai-video-prompt-writer
   - Hard (asset lost if wrong) → cinematic-shot-blueprint

---

## File Locations

```
/mnt/skills/user/ai-video-prompt-writer/SKILL.md
├─ Stage 1: Design Concept Sheet
└─ Stage 2: Storyboard + 12 Video Prompts

/mnt/skills/user/cinematic-shot-blueprint/SKILL.md
└─ 6-layer shot blueprint (SUBJECT | LOCATION | ACTION | CAMERA | STYLE | CONSTRAINTS)

/mnt/skills/user/ai-prompt-skills-router/SKILL.md (this file)
└─ Decision tree + routing guide
```

---

## TL;DR

| Need | Skill |
|------|-------|
| Mood board + storyboard | `ai-video-prompt-writer` |
| Shot-level precision + continuity lock | `cinematic-shot-blueprint` |
| Both | Use both (Stage A with ai-video-prompt-writer, Stage B with cinematic-shot-blueprint) |
| Quick social / loose vibe | `ai-video-prompt-writer` |
| Action / transformation / ASPHALT / Genghis | `cinematic-shot-blueprint` |
| Character expression anatomy | `cinematic-shot-blueprint` + `facial-expression-prompts` |
