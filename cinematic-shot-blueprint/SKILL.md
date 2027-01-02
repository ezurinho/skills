---
name: cinematic-shot-blueprint
description: "Use this skill whenever NPR needs to create detailed AI film scenes or cinematic ads with shot-level precision and continuity. Trigger when: \"detailed film brief\", \"cinematic ads\", \"shot-by-shot prompt\", \"film breakdown\", \"video brief with physics\", \"continuity locked\", \"precise camera control\", or when working on projects like ASPHALT, Genghis, or any production requiring anatomical/physics/camera choreography specificity. This skill structures messy creative briefs into 6-layer shot blueprints (SUBJECT | LOCATION | ACTION | CAMERA | STYLE | CONSTRAINTS) with Higgsfield-level precision — anatomical exactness, physics rules, micro-behavioral specs, and continuity guarantees. Use alongside ai-video-prompt-writer for detailed single-scene work; use independently for fast shot-level iteration on existing storyboards or quick film briefs."
---

# Cinematic Shot Blueprint

Precision structure for AI video generation at shot level. Converts creative briefs into production-grade prompts using shot-by-shot choreography, anatomical detail, physics rules, and camera operator behavior.

Built on Higgsfield Originals methodology — decoupled layers, tight constraints, no hallucination room.

---

## When to Use This Skill

**Standalone (fast iteration):**
- You have storyboard panels and need shot-level prompts with continuity guarantees
- Brief includes specific character behavior (micro-pauses, eye-line precision, breath)
- Project requires physics locked (mass, gravity, contact shadows, impact)
- Ads or films where wrong continuity = lost asset

**Alongside ai-video-prompt-writer:**
- Stage 2 (Storyboard) gives you 12 panels; you want 2–3 of them built to shot-level detail
- Character transformation or complex action that needs anatomical precision
- Multi-angle armor assembly, fight choreography, or precise prop interaction

---

## The 6-Layer Structure

Each layer is independent. Each layer is tight. No vague instructions.

### Layer 1: SUBJECT

**What:** Character(s) or hero object at start and end state. Must include:
- Visual match percentage (e.g., "100% matches input")
- Physical transform rules if state changes (worn → not worn, broken → repaired, human → armored)
- Input reference images (if available): "Image1 shows X, Image2 shows Y"

**Example (good):**
```
SUBJECT — (Image1), young male, messy light-brown hair, white t-shirt, 
settling to lie down. 100% matches reference. By end of shot, 
same body position, now transformed into tabby cat curled where he lay. 
Cat 100% matches the physics of his original body position.
```

**Example (bad):**
```
Subject: guy in white shirt who turns into a cat
```

**Why:** AI hallucinates identity. Exact matches + percentages lock it.

---

### Layer 2: LOCATION

**What:** Environment described as *style reference* + *world freedom rule*.

**Critical rule:** If you pin exact framing to one input image, AI copies it 1:1 (boring). Instead:
- Use reference image for *mood, architecture, lighting, weather only*
- Explicitly permit world extension: "Camera should freely generate new buildings, new avenue stretches, fresh angles"
- Character travels *through* space, not pinned to one spot

**Example (good):**
```
LOCATION — (Image4) is STYLE REFERENCE ONLY, not fixed keyframe. 
Use it for look, mood, architecture and lighting — deserted NYC-type 
avenue in hard midday sun with contre-jour backlight. Seedance should 
freely generate and extend: new buildings, new stretches of avenue, fresh angles. 
Character TRAVELS through space across shots — NOT pinned to exact frame or spot.
```

**Example (bad):**
```
Location: busy NYC street
```

**Why:** "Reference only" prevents photocopy. "Travel through space" signals motion intent.

---

### Layer 3: ACTION

**What:** Shot-by-shot choreography with exact timecodes. Each shot includes:
- Timecode (e.g., 0:00–0:02)
- Shot type (EXTREME CLOSE, WIDE, TRACKING, etc.)
- Exact physical action with micro-behavioral spec
- Anatomical detail where relevant (e.g., zygomaticus major fires → 2mm to 8mm mouth lift)
- Physics detail (impact, contact shadow, dust)
- Cut instruction (hard cut, fade, etc.)

**Action Precision Rules:**
- Replace "smiles" with "zygomaticus major fires — wide genuine grin builds in under a second, 2mm to 8mm at mouth corners"
- Replace "runs fast" with "sprints at 30 km/h, first strides — sneakers slam asphalt, dust puffs eject 10cm"
- Replace "looks around" with "eyes snap open, sharp and alert, natural skin and iris detail, no glow. Eyes track left 15° then right 20°"
- Replace "picks up object" with "right hand closes 5-finger grip, thumb across handle, forearm supination 45°"
- Replace "reacts" with physical equivalent: "staggers backward 1.5 meters, one hand pressed over mouth, breath visible as mist"

**Example (good):**
```
SHOT 1 (0:00–0:02) — EXTREME CLOSE, chin to forehead. Young male 
raises bottle to lips, deep pull. Adam's apple descends then rises twice. 
Hard cut.

SHOT 2 (0:02–0:04) — Same close framing. Bottle lowers fast. Eyes snap open, 
sharp and alert (natural skin and iris detail, no glow). Zygomaticus major fires — 
wide genuine grin builds in under a second, 2mm to 8mm at mouth corners. 
Sternum rises with full deep inhale. He is electric. Hard cut.

SHOT 3 (0:04–0:06) — WIDE, low. Young male EXPLODES forward into sprint 
at 30 km/h, continuing in SAME direction already facing — straight ahead. 
First strides — sneakers slam cracked asphalt, dust puffs eject 10cm. Hard cut.
```

**Example (bad):**
```
Shot 1: He drinks
Shot 2: He smiles and gets excited
Shot 3: He runs forward
```

**Why:** Anatomical precision → AI locks in exact behavior. Vague → hallucination.

---

### Layer 4: CAMERA

**What:** Operator behavior + optical specs + frame motion per shot. Must include:
- Field of view (FOV) in degrees per shot
- Dutch angle (frame tilt) in degrees + direction (swinging/flipping/stable)
- Handheld shake (range: 4–8cm bounce, organic jitter, no stabilization)
- Shot-specific reframe/tracking behavior
- Motion blur rules if applicable

**Camera Precision Rules:**
- Always specify FOV (e.g., FOV 18° for extreme close, FOV 84° for wide)
- Always specify dutch angle (e.g., dutch 15°, dutch flips to opposite 18°, dutch swinging 18°→8°)
- Always describe shake as organic human operator behavior (not stabilizer speak)
- Describe reframe as operator action: "camera physically chasing", "arcs around", "snap-tilt up"

**Example (good):**
```
SHOT 1: FOV 18° extreme close, hard dutch 15°, violent micro-shake. 
Operator breathing visible. SHOT 2: FOV 18°, dutch flips to opposite side ~18°, 
jittery. SHOT 3: FOV 84° low, dutch 12°, whip into sprint. SHOT 4: FOV 84°, 
camera physically chasing run, dutch 16°, heavy stride bounce, motion blur on pans. 
SHOT 5: FOV 63°, dutch 20°, snap-tilt up tracking launch. 
SHOT 6: FOV 63°, AGGRESSIVE HANDHELD — operator arcs and swings around airborne body, 
6–8cm bounce, fast reframes chasing each armor piece lock, strong DUTCH ANGLE 
swinging 18°→8°, no slow-mo. SHOT 7: FOV 63°, hard jolt on landing, 
dutch 14°, camera recoils 8cm then keeps breathing on suit inspection.
```

**Example (bad):**
```
Camera: dynamic handheld shots with cool angles
```

**Why:** Degrees + operator behavior → AI understands frame motion intent. Otherwise generic.

---

### Layer 5: STYLE

**What:** Color ratios, skin/fabric realism, lighting rules, no-glow rules, technical baseline. Use 60:30:10 color model.

**Color 60:30:10:**
- 60% dominant (largest area color)
- 30% secondary (supporting color)
- 10% accent (pop color, highlights)

**Technical Baseline:**
- Resolution (8K, 4K, etc.)
- Frame rate (24fps = full speed, no slow-mo)
- Skin detail (pore-level, vellus hair, asymmetric moles, capillary flush, pore-shadow matching on-set light)
- Lighting (natural only, contre-jour, no glow on eyes/objects unless specified)
- Cinematography reference (e.g., Emmanuel Lubezki × Roger Deakins)
- Fabric/material realism (if relevant)

**Example (good):**
```
STYLE — Dominant: bleached asphalt grey and building canyon 60%. 
Secondary: navy/cream outfit transitioning to chrome armor 30%. 
Accent: grin, dust, chrome flash and visor LED blue on landing 10%. 
WB 6500K. NO glowing eyes — eyes lit by natural sunlight only.

Technical: 8K IMAX. Photorealistic — no 3D render, no game engine, no game-cutscene aesthetic. 
Cinematography: Emmanuel Lubezki × Roger Deakins. Lighting: Natural light only — contre-jour backlight, 
camera on shadow side, atmospheric haze throughout. Skin: Pore-level realism — vellus hair, 
asymmetric moles, capillary flush, pore-shadow matching on-set light. 
Physics: Gravity and inertia respected — mass has real weight, correct contact shadows. 
No floating props. 24fps smooth motion. No jitter.
```

**Example (bad):**
```
Style: cinematic and colorful
```

**Why:** Color ratios + "no glow" rule + specific skin spec → consistent look. Vague style = variance.

---

### Layer 6: CONSTRAINTS

**What:** Hard rules about what breaks continuity or is forbidden. No ambiguity.

**Example (good):**
```
CONSTRAINTS — Cut to black at end. 16:9 aspect ratio. 
MULTISHOT with hard cuts per timecodes above. 
NO slow-motion anywhere — everything 24fps full speed, especially transformation. 
Camera always handheld with strong shake and dutch angle — NEVER static or locked. 
NO eye glow. (Image4) is reference for style only — do NOT lock to input frame; 
world extends and he moves through it. Grin must be fully established before sprint begins. 
Characters, props, environment identical across every cut — NO identity drift.
```

**Example (bad):**
```
Keep things continuous
```

**Why:** Explicit "NO" statements prevent common AI failures. Affirmative-only prompts fail.

---

## Construction Workflow

### Step 1: Receive Brief
User gives: scene description, storyboard panels, or raw creative idea.

### Step 2: Layer-by-Layer Build
For each layer, ask yourself:
- **SUBJECT:** What physical state does character start/end in? What references pin identity?
- **LOCATION:** Is this one locked keyframe or a traveling world? What's the mood reference?
- **ACTION:** What exactly happens, shot-by-shot? Can I write it in anatomy + physics, not narrative?
- **CAMERA:** How does operator behave? How much shake? What FOV per shot? Dutch angles?
- **STYLE:** What's the 60:30:10 color split? Skin spec? Lighting rule? No-glow rule?
- **CONSTRAINTS:** What's forbidden? What must persist across cuts? Aspect ratio? Frame rate?

### Step 3: Output Format
Present as **6 sections**, each clearly labeled, in tight prose. No fluff.

```
CINEMATIC SHOT BLUEPRINT — [Project/Scene Name]

SUBJECT — 
[character identity, transform rules, reference locks]

LOCATION — 
[mood reference, world freedom, travel rules]

ACTION — 
[shot-by-shot with timecodes, anatomy, physics]

CAMERA — 
[FOV, dutch angle, shake, operator behavior per shot]

STYLE — 
[60:30:10 color, technical baseline, skin/lighting spec]

CONSTRAINTS — 
[hard rules, forbidden elements, continuity locks]
```

### Step 4: Ready for Video Model
Output is paste-ready for Seedance 2.0, Veo, Kling, or any AI video platform. No additional formatting needed.

---

## Common Pitfalls & Fixes

| Problem | Fix |
|---------|-----|
| Action too vague ("he runs") | Add speed (30 km/h), foot impact (dust 10cm), stride compression (110°) |
| Camera not specified | Always give FOV + dutch angle + shake range per shot |
| Character changes between shots | Lock costume in SUBJECT or CONSTRAINTS, restate in ACTION |
| Location feels copied from reference | Make reference "style only," add "world extends freely" |
| Color looks washed out | Specify WB (white balance), add accent rule (glow, dust, chrome) |
| Eyes glow wrong | Add "NO glow — lit by natural sunlight only" to STYLE |
| Slow-mo creeps in | Add "24fps full speed, NO slow-mo" to CONSTRAINTS |
| Anatomy wrong (eye position, mouth size) | Use FACS codes: "zygomaticus major 2mm to 8mm" instead of "smile" |

---

## When to Iterate

**User says "X doesn't match the vibe":**
- Update STYLE (color ratio, lighting, cinematography ref)
- Restate in CONSTRAINTS

**User says "physics feel wrong":**
- Rewrite ACTION (add mass, contact shadow, impact detail)
- Update CONSTRAINTS (gravity and inertia rules)

**User says "continuity broke between shots":**
- Lock character/prop/environment in SUBJECT/CONSTRAINTS
- Add explicit "NO drift" rule to CONSTRAINTS
- Restate in ACTION each time character appears

**User says "camera too static":**
- Increase shake (4–8cm → 6–10cm)
- Add dutch angle (stable → 12°–20°)
- Describe operator action (arcing, swinging, reframing)

---

## Integration with Other Skills

**With ai-video-prompt-writer:**
- Stage 1 (Design Sheet) → visual reference locked
- Stage 2 (Storyboard) → 12 panels with basic descriptions
- **Cinematic Shot Blueprint** → take 1–3 critical panels and build to Higgsfield precision

**With facial-expression-prompts:**
- Use FACS codes for micro-behavioral anatomy (already in facial-expression-prompts)
- Reference those codes in ACTION layer (e.g., "zygomaticus major fires — 2mm to 8mm")

**With mj-prompt-craft:**
- For static reference images inside a blueprint, use mj-prompt-craft to refine LOCATION style reference

---

## Output Example: Full Shot Blueprint

```
CINEMATIC SHOT BLUEPRINT — ASPHALT: Transformation Sequence

SUBJECT — 
Young male, dark hair, white athletic shirt, resolute expression. 
Image1 shows him at ground level, breathing focused. By end of sequence, 
same body, fully armored in tactical chrome suit. Identity locked 100% across 
both states — facial structure, build, eye color unchanged. Armor appears mid-air, 
assembles in real-time onto his moving body.

LOCATION — 
Industrial NYC avenue, hard midday sun, cracked asphalt, 6-story concrete canyon. 
Image4 provides mood and lighting reference only — use contre-jour backlighting, 
deep shadows on camera-side, atmospheric haze. Seedance extends freely: new buildings, 
new avenue stretches, fresh operator angles. Character travels through space — 
NOT pinned to reference frame position.

ACTION — 
SHOT 1 (0:00–0:02) — EXTREME CLOSE, chin to forehead. Male raises bottle to lips, 
deep pull. Adam's apple descends twice. Eyes still closed. Hard cut.

SHOT 2 (0:02–0:04) — Same framing. Bottle lowers fast. Eyes snap open, sharp alert 
(no glow, lit by hard sun). Zygomaticus major fires — genuine grin 2mm to 8mm. 
Sternum rises, full inhale, breath visible in dry air. Hard cut.

SHOT 3 (0:04–0:06) — WIDE, ground-low angle. Male explodes forward into 30 km/h sprint, 
same direction already facing (straight ahead down avenue, NOT turning). First strides — 
sneakers slam cracked asphalt, dust puffs 10cm. Hard cut.

[... continue for Shots 4–7 with same precision ...]

CAMERA — 
SHOT 1: FOV 18°, hard dutch 15°, violent micro-shake 6cm, operator breathing audible. 
SHOT 2: FOV 18°, dutch flips opposite ~18°, jittery. SHOT 3: FOV 84° low, dutch 12°, 
whip into sprint. SHOT 4: FOV 84°, camera physically chasing run, dutch 16°, 
heavy stride bounce, motion blur on pans. SHOT 5: FOV 63°, dutch 20°, snap-tilt up 
tracking launch. SHOT 6: FOV 63°, AGGRESSIVE HANDHELD — operator arcs/swings around 
airborne body, 6–8cm bounce, fast reframes per armor lock, dutch swinging 18°→8°, 
NO slow-mo. SHOT 7: FOV 63°, hard jolt on landing, dutch 14°, recoil 8cm, 
camera keeps breathing on suit inspection.

STYLE — 
Dominant: bleached asphalt grey and building canyon 60%. Secondary: navy/cream outfit 
transitioning to chrome armor 30%. Accent: grin, dust, chrome flash, visor blue LED 10%. 
WB 6500K. NO glowing eyes — sunlight only. 8K IMAX. Photorealistic, no game-engine feel. 
Cinematography: Emmanuel Lubezki × Roger Deakins. Lighting: Natural contre-jour, 
haze throughout. Skin: Pore-level — vellus hair, asymmetric moles, capillary flush. 
Physics: Gravity/inertia real — mass has weight, correct contact shadows. 
24fps full speed.

CONSTRAINTS — 
Cut to black at end. 16:9. Hard cuts per timecodes above. NO slow-motion anywhere. 
Camera always handheld, strong shake, dutch angle — NEVER static. NO eye glow. 
Image4 style reference only — do NOT lock frame or pin to exact spot; world extends. 
Grin established before sprint. Characters, props, environment identical across cuts — 
NO identity drift. Armor pieces rip in from city geometry, NOT from nowhere.
```

---

## Tips for Speed

- **Copy-paste structure** each time (6 layers always)
- **Use anatomical vocabulary** (FACS, angles, distances, timecodes) — saves revision cycles
- **Reuse constraints templates** (no glow, 24fps, hard cuts, dutch angle) and swap specific values
- **Layer by layer, not sentence by sentence** — finish SUBJECT, then LOCATION, etc.
- **Read ACTION aloud** — if it sounds like narrative instead of physics, rewrite

---

## When Not to Use This

- Quick TikTok vibe checks (use ai-video-prompt-writer instead)
- Static image generation (use mj-prompt-craft)
- Loose brainstorms without visual reference (use ai-video-prompt-writer Stage 1 first)
- Character design, not action (use facial-expression-prompts + mj-prompt-craft)

Use this when precision matters and continuity loss = asset loss.
