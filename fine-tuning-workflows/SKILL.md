---
name: fine-tuning-workflows
description: Use when fine-tuning models — SFT, LoRA/QLoRA, datasets, evaluation, deployment
---

# Fine-Tuning Workflows

## When to Use
- Prompting alone cannot hit required quality on a narrow task after thorough iteration
- Latency or cost of the base model is unacceptable and a smaller tuned model would suffice
- You own enough high-quality labelled data (hundreds to tens of thousands of examples)
- You need consistent style, format, or tone that prompting cannot enforce reliably
- You want to distill a large teacher model into a smaller student for deployment
- Compliance requires an on-prem or controlled-weights model

## When NOT to Use
- You haven't exhausted prompt engineering, few-shot, and retrieval first
- Your data is small, noisy, or biased — tuning will memorise the flaws
- The task keeps changing — every shift requires retraining
- You lack an evaluation harness — you will not know if tuning helped

## Core Principles
1. **Data is the whole game:** model architecture and hyperparameters matter far less than curation.
2. **Start with LoRA/QLoRA:** parameter-efficient tuning is cheaper, faster, and usually enough.
3. **Freeze a baseline:** you cannot claim improvement without a pinned comparison point.
4. **Evaluate like production:** offline benchmark, golden set, and a shadow online test before rollout.
5. **Reproducibility is non-negotiable:** dataset version, code commit, seeds, and config captured per run.
6. **Avoid catastrophic forgetting:** mix a small slice of general-domain data into the training set.
7. **Deployment is a feature:** pick a serving stack before training so the model can ship.

## Step-by-Step Execution
1. State the task, success metric, and target latency/cost explicitly.
2. Establish a baseline with the strongest prompt on the base model; record metrics.
3. Curate a dataset: gather, deduplicate, clean, label, split train/val/test; document provenance.
4. Choose the method: full fine-tune, LoRA, QLoRA, or DPO/ORPO for preference tuning.
5. Pick a base model with appropriate license, size, context window, and tokenizer.
6. Write a training script with seed, checkpointing, mixed precision, gradient clipping, and logging.
7. Train on a small subset first; verify loss curve shape and eval improvement before a full run.
8. Run full training; save checkpoints; evaluate each against the golden set and select best.
9. Quantize (int8/int4) and export to the target runtime; measure quality and latency post-quant.
10. Deploy behind a feature flag, run A/B, monitor drift and regressions, and keep the base model as fallback.

## Key Patterns / Examples

```python
# Dataset manifest
dataset:
  name: contract-extractor-v3
  source: labeled/2025-03/exports.parquet
  rows: 18_432
  splits: {train: 0.8, val: 0.1, test: 0.1}
  seed: 42
  schema:
    input: str
    output: json_str

# QLoRA config sketch
training:
  base_model: "open-llm-8b"
  method: qlora
  lora:
    r: 16
    alpha: 32
    dropout: 0.05
    target_modules: [q_proj, k_proj, v_proj, o_proj]
  quantization: nf4
  optimizer: paged_adamw_32bit
  lr: 2e-4
  epochs: 3
  batch_size: 16
  grad_accum: 4
  eval_every_steps: 200
  seed: 1337
```

```python
# Evaluation after training
def evaluate(model, tokenizer, suite):
    results = []
    for case in suite:
        out = generate(model, tokenizer, case.input)
        results.append({"id": case.id, "score": score(case, out)})
    return aggregate(results)

# Promote only if it beats baseline on val AND test
if tuned_metrics.val > baseline.val + 0.02 and tuned_metrics.test > baseline.test + 0.02:
    register_candidate(model_id)
```

## Anti-Patterns

**Bad:**
```
# Train on 50 examples, no val split, no baseline
trainer.train(all_data)
```

**Good:**
```
# Curated dataset with splits, pinned baseline, evaluated at each checkpoint
train, val, test = split(clean(dedupe(load())))
baseline = eval_prompt_only(test)
run = train_qlora(train, val); compare(run.metrics, baseline)
```

**Bad:** Fine-tuning to fix a problem that is actually a retrieval or prompt bug.
**Good:** Isolate the failure to generation before reaching for tuning.

## Checklist
- [ ] Task, metric, latency, and cost targets defined
- [ ] Baseline measured and recorded
- [ ] Dataset cleaned, deduplicated, and split with documented provenance
- [ ] Method (LoRA, QLoRA, full, preference) justified
- [ ] Base model license and tokenizer compatibility confirmed
- [ ] Training script with seed, checkpointing, and logging
- [ ] Small-subset sanity run before full training
- [ ] Evaluation on golden set with baseline comparison
- [ ] Quantized artifact benchmarked on target hardware
- [ ] Deployment path with feature flag and rollback
- [ ] Drift and regression monitoring in production
- [ ] Dataset, code, config, and weights versioned together

## Common Pitfalls
- **Train/test leakage** — near-duplicates across splits inflate metrics; deduplicate aggressively.
- **Over-fitting small datasets** — high validation loss late in training; early-stop and shrink LoRA rank.
- **Forgetting the base skill** — tuned model loses general ability; mix in a general-domain slice.
- **Tokenizer mismatch** — fine-tuning with a different tokenizer than the base silently corrupts inputs.
- **Skipping post-quant eval** — 4-bit quantization can cost 5–15% quality on some tasks.
- **Untracked experiments** — no lineage between a model in prod and the run that produced it.

## Further Reading
- Hugging Face PEFT and TRL documentation — reference LoRA/QLoRA and preference-tuning pipelines
- "QLoRA: Efficient Finetuning of Quantized LLMs" (Dettmers et al.) — the method paper
- "Direct Preference Optimization" (Rafailov et al.) — DPO as an alternative to RLHF
- Eugene Yan and Sebastian Raschka blogs — practical fine-tuning walkthroughs
- OpenAI, Anthropic, and Google fine-tuning API documentation — hosted alternatives
