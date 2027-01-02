---
name: multimodal-ai
description: Use when building with vision, audio, or mixed-input models — architectures, evaluation, deployment
---

# Multimodal AI

## When to Use
- Features that ingest images, video, audio, or PDFs alongside text
- Visual question answering, document understanding, OCR replacement, diagram reasoning
- Speech-to-text, text-to-speech, or audio classification integrated with an LLM
- Generating or editing images, audio, or video under user control
- Products where the natural input is not text (mobile camera, voice, scanned paperwork)
- Replacing brittle classical pipelines (OCR + parser + classifier) with a single multimodal model

## When NOT to Use
- Text-only tasks — multimodal models add cost and latency for no benefit
- Real-time sub-100ms needs on mobile where the model cannot run — use a classical pipeline
- High-volume pure OCR where a specialised engine is orders of magnitude cheaper
- Regulated domains (medical imaging) where only certified models are permitted

## Core Principles
1. **Modality is a first-class schema element:** define which modalities exist, their formats, and size limits.
2. **Preprocessing dominates quality:** resolution, cropping, audio sample rate, and compression change answers.
3. **Not all modalities are equal:** text tokens are cheap; image and audio tokens can be 10–100x more expensive.
4. **Evaluate per modality and jointly:** a model can be strong on images but weak when images mix with text.
5. **Privacy multiplies:** images and audio often contain PII and faces; plan storage and retention carefully.
6. **Fallback by modality:** a failed transcription should not break the whole feature.
7. **Latency is a UX feature:** stream progress for long audio or video; users tolerate visible progress.

## Step-by-Step Execution
1. Define inputs and outputs per modality: supported formats, max size, resolution, duration, sample rate.
2. Choose model(s): single multimodal foundation model vs specialised stack (OCR + LLM, ASR + LLM).
3. Build preprocessing: decode, resize, normalise, chunk (long audio/video), extract frames where needed.
4. Design prompts that reference modalities explicitly (e.g., "Describe the table in the image; if unreadable, say so").
5. Implement a streaming path for long inputs; show progress and allow cancellation.
6. Validate output schema and attach provenance (page, timestamp, frame) to every claim.
7. Build a multimodal golden set with labelled examples across modality combinations.
8. Evaluate task metrics and modality-specific metrics (CER/WER for OCR, WER for ASR, CLIP score for images).
9. Handle privacy: redact faces, transcripts, and metadata per policy; store with encryption and retention limits.
10. Monitor per-modality cost, latency, and failure rates; route to cheaper specialists where possible.

## Key Patterns / Examples

```typescript
// Typed multimodal request
interface MultimodalRequest {
  readonly text?: string;
  readonly images?: ReadonlyArray<{ mime: string; bytes: Uint8Array; maxSidePx: 1568 }>;
  readonly audio?: ReadonlyArray<{ mime: string; bytes: Uint8Array; sampleRateHz: 16_000 }>;
}

// Preprocessing
async function prepareImage(raw: Buffer): Promise<ImagePayload> {
  const img = await sharp(raw).rotate().resize({ width: 1568, withoutEnlargement: true }).toBuffer();
  return { mime: "image/png", bytes: img };
}

// Route: specialised ASR + LLM vs one multimodal call
async function answerFromAudio(audio: Buffer, question: string) {
  const transcript = await asr.transcribe(audio);
  return llm.complete({
    system: "Answer using only the transcript.",
    messages: [{ role: "user", content: `<transcript>${transcript}</transcript><q>${question}</q>` }],
  });
}

// Provenance in output
interface CitedAnswer {
  text: string;
  citations: ReadonlyArray<{ source: string; page?: number; timestampMs?: number }>;
}
```

## Anti-Patterns

**Bad:**
```python
# Sending 8MP photos to a vision model
response = vision.analyze(image=raw_8mp_bytes, prompt="what is this")
```

**Good:**
```python
# Resize, normalise, and provide a specific prompt
img = resize(raw, max_side=1568)
response = vision.analyze(image=img, prompt="Describe the main object and any visible text.")
```

**Bad:** One giant prompt that asks the model to OCR, translate, summarise, and classify in one shot.
**Good:** Stage the pipeline — OCR/ASR first, then an LLM step on the structured text.

## Checklist
- [ ] Supported modalities, formats, and size limits documented
- [ ] Preprocessing pipeline (resize, normalise, chunk) in place
- [ ] Model choice justified vs specialised alternatives
- [ ] Streaming and cancellation for long inputs
- [ ] Output schema with provenance per claim
- [ ] Multimodal golden set with mixed-input cases
- [ ] Modality-specific metrics tracked (WER, CER, IoU, CLIP)
- [ ] Privacy: face/audio redaction, retention, encryption
- [ ] Per-modality cost and latency dashboards
- [ ] Fallback path when one modality fails
- [ ] Accessibility considered (alt text, captions, TTS)
- [ ] Licence and rights for generated media verified

## Common Pitfalls
- **Giant images** — inflated token counts and slow responses; always downsize first.
- **Silent audio truncation** — provider caps duration and drops the end; chunk explicitly.
- **PII in metadata** — EXIF, GPS, speaker names; strip before storage.
- **Mixing languages** — ASR or OCR assumes one language; detect and route.
- **No provenance** — users cannot verify claims; citations by page/timestamp are essential.
- **One-shot prompts** — asking the model to OCR and reason at once degrades both tasks.

## Further Reading
- Anthropic, OpenAI, and Google vision API documentation — current capabilities and limits
- Whisper and other open ASR model documentation — reference speech pipelines
- "Flamingo" and "LLaVA" papers — vision-language architecture background
- MMMU and LMMs-Eval benchmarks — multimodal evaluation suites
- Accessibility guidelines (WCAG) — required behaviours for alt text, captions, and transcripts
