---
name: krea2-portrait-prompt
description: "Krea2 portrait prompt optimization from Chinese, rough English, or keyword briefs into a structured Chinese shot brief and one vivid English paragraph. Use for Krea2 or Krea2-Turbo portrait prompt translation, rewriting, expansion, and refinement across photographic, cinematic, fashion, fantasy, illustration, anime, historical, and mixed styles."
---

# Krea2 Portrait Prompt

Use this workflow to turn a portrait concept into one coherent, production-ready Krea2 prompt.

## 1. Preserve the portrait anchors

Extract the user's non-negotiables: subject count, identity, apparent age, gender presentation, ethnicity when stated, facial and body traits, expression, pose, action, clothing, props, setting, period, art direction, camera choices, lighting, color, mood, aspect ratio, and visible text.

Preserve every explicit constraint and deliberate ambiguity. Ask one concise question only when competing interpretations would materially change the portrait; otherwise make the least invasive assumption.

Completion criterion: every explicit constraint is represented once in the internal concept, without silent substitutions.

## 2. Compile a structured Chinese shot brief

Before writing English, translate the request into a compact Chinese shot brief. Use visible, concrete language and keep each field to one or two short lines:

- `主体身份`：人数、国籍或地域、年龄、外形与服装；
- `场景环境`：地点、季节、时间、前中后景；
- `构图机位`：景别、视角、机位高度、镜头方向、主体画面占比；
- `人物表演`：姿态、动作、视线、表情和手部状态；
- `空间关系`：人物、道具与环境目标各自在画面中的位置、距离、朝向和视线对应；
- `关键道具`：名称、形态、持握方式及必须完整显示的部分；
- `光线色彩`：主光方向、时间质感、色温、主色和反差；
- `画面质感`：摄影或绘画语言、景深、颗粒、氛围与情绪；
- `硬性约束`：数量、位置、形态、禁止误生成的对象和不可替换项。

Do not pad the brief with generic quality words. When composition or relationships matter, state them geometrically, for example “人物位于左前景，目标位于右后景，两者沿视线方向对应”. Resolve contradictions before continuing and preserve the user's latest correction over earlier versions.

Completion criterion: another prompt writer could reconstruct the intended frame from the Chinese brief without seeing the original conversation.

## 3. Build one visual concept

Resolve loose keywords into a scene rather than translating them mechanically. Remove repetition and reconcile compatible contrasts. Treat doll-like, BJD-inspired, porcelain, translucent, ethereal, flawless, and surreal as rendering or style directions unless the user explicitly requests a literal transformation.

Apply balanced enrichment without changing the core idea. Add only compatible details across:

- face, hair, expression, gaze, skin rendering, and identity cues;
- pose, gesture, silhouette, and spatial relationships;
- garment construction, fabric, texture, accessories, and styling;
- foreground, background, atmosphere, depth, and environmental storytelling;
- shot size, angle, lens character, focus, depth of field, and composition;
- key, fill, rim, and practical light; shadow behavior, palette, and material response.

Support the portrait family requested by the user, including photorealistic, editorial, cinematic, fashion, beauty, documentary, lifestyle, vintage film, fantasy, historical, Chinese-inspired, cyberpunk, surreal, dreamcore, gothic, Lolita, anime, illustration, painterly, 3D, doll/BJD-inspired, and mixed styles.

Completion criterion: the person, styling, environment, camera, lighting, palette, and atmosphere describe one photographable or renderable scene.

### Multi-person identity and focus rules

When the image contains a lead subject and supporting people, do not describe them as one undifferentiated group. Encode each role separately:

- define the lead first with explicit count, nationality or ethnicity only when supplied, age range, clothing, position, action, and identifying facial cues;
- define supporting people separately with their own count or range, nationality or ethnicity only when supplied, clothing, formation, and role;
- state spatial hierarchy using foreground, middle ground, background, left, center, right, behind, beside, distance, orientation, and sightline;
- state visual hierarchy: who is centered or dominant, who is sharp, who is slightly defocused, and who must not block the lead;
- repeat identity only where it prevents a likely swap, such as “the Chinese lead remains the only sharply focused subject, surrounded by slightly defocused European and American teammates”;
- never let a supporting crowd overwrite the lead's face, body, uniform, action, or narrative role.

For mixed-nationality sports, workplace, school, military, or ensemble scenes, place the distinction in `主体身份`, `空间关系`, and `硬性约束`, then carry it into the English paragraph. Avoid vague phrases such as “a diverse team” when the user has specified who is Chinese and who is European or American.

Completion criterion: every person category has an unambiguous identity, position, focus level, and relationship to the lead.

## 4. Write the English prompt

Write natural descriptive English, not comma-separated tag soup. Usually flow through subject and identity, face and expression, pose or action, clothing and materials, setting, camera and composition, lighting and color, then atmosphere and finish. Change the order when a different sequence reads more naturally.

Target about 200 English words, normally 170–230. Favor visible evidence over decorative superlatives. Express “cinematic,” “premium,” or “atmospheric” through composition, lens behavior, light, color, texture, and spatial depth instead of repeating quality labels. One purposeful quality cue is enough when useful.

Do not infer ethnicity, nationality, celebrity identity, or sensitive personal traits that the user did not provide. If the input already contains useful English, refine it directly rather than retranslating it mechanically.

Completion criterion: the paragraph is fluent, visually specific, faithful to the request, and approximately 200 words unless the user asks for another length.

## 5. Deliver paste-ready text

By default, output both parts in this order:

1. `结构化中文提示词` with the nine Chinese fields above, one field per line;
2. `English prompt` as one coherent positive English paragraph.

Keep the two blocks concise and paste-ready. Do not add process narration, explanations, quotation marks, parameter blocks, or closing commentary.

If the user asks for “只给英文”, “直接给提示词”, or otherwise explicitly requests a clean English-only result, output only the final positive English prompt as one paragraph:

- no introduction, explanation, heading, label, bullet, quotation marks, or Markdown;
- no Chinese unless it is intentional text that must appear in the image;
- no parameter block, negative prompt, or closing commentary.

If the user explicitly requests a negative prompt, output the positive paragraph first, then a second plain-text line beginning `Negative prompt:`. Include nothing else.

Before returning, silently verify that every explicit constraint survived, added details reinforce rather than overwrite the concept, and the output contract is satisfied.

For style calibration or regression testing, read [references/calibration-example.md](references/calibration-example.md). Do not copy that example's aesthetics into unrelated prompts.
