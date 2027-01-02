---
name: AliciaFrame__foundry-finetuning-skill
description: "Fine-tune models on Azure AI Foundry using SFT (supervised), DPO (preference), or RFT (reinforcement with graders). Covers dataset preparation, the Foundry Data Generation API (file/openapi/traces sources), training submission, deployment, evaluation via azure-ai-evaluation, and an auto-tune fine-tuning autopilot with iteration diagnosis. USE FOR: fine-tune, SFT, DPO, RFT, training data, grader, distillation, fine-tuned model, training job, large file upload, calibrate grader, deploy fine-tuned model, evaluate fine-tuned model, auto-tune fine-tuning, fine-tune autopilot, Foundry Data Generation, generate training data, traces to dataset, iteration diagnosis. DO NOT USE FOR: general model deployment without fine-tuning (use deploy-model), agent creation (use agents), prompt optimization without training (use prompt-optimizer)."
license: MIT
metadata:
  author: Microsoft and contributors
  version: "0.1.0"
---

# Fine-Tuning on Azure AI Foundry

Fine-tune models using SFT (supervised), DPO (preference), or RFT (reinforcement with graders). Covers dataset prep, training, deployment, and evaluation.

## When to Use

Use this sub-skill when the user asks about:
- Fine-tuning a model (SFT, DPO, or RFT)
- Preparing, validating, or formatting training data
- Submitting, monitoring, or diagnosing training jobs
- Calibrating graders or pass thresholds for RFT
- Deploying or evaluating a fine-tuned model
- Choosing between training types (SFT vs DPO vs RFT)
- Distillation, synthetic data generation, or dataset quality scoring
- Large file uploads for training data
- Cleaning up fine-tuning resources (files, deployments)

**Do NOT use for:** General model deployment without fine-tuning (use deploy-model), agent creation (use agents), prompt optimization without training (use prompt-optimizer).

## Workflows

| Stage | Guide |
|-------|-------|
| **Quick start** | [workflows/quickstart.md](workflows/quickstart.md) |
| **Full pipeline** | [workflows/full-pipeline.md](workflows/full-pipeline.md) |
| **Auto-tune (autopilot)** | [workflows/auto-tune.md](workflows/auto-tune.md) |
| **Create data** | [workflows/dataset-creation.md](workflows/dataset-creation.md) |
| **Synthetic datagen (Foundry API)** | [workflows/synthetic-datagen.md](workflows/synthetic-datagen.md) |
| **Traces → dataset** | [workflows/traces-to-dataset.md](workflows/traces-to-dataset.md) |
| **Iterate** | [workflows/iterative-training.md](workflows/iterative-training.md) |
| **Diagnose** | [workflows/diagnose-poor-results.md](workflows/diagnose-poor-results.md) |

## References

| Topic | File |
|-------|------|
| SFT vs DPO vs RFT | [references/training-types.md](references/training-types.md) |
| Hyperparameters | [references/hyperparameters.md](references/hyperparameters.md) |
| Data formats | [references/dataset-formats.md](references/dataset-formats.md) |
| Foundry Data Generation API | [references/data-generation-api.md](references/data-generation-api.md) |
| Iteration diagnosis (auto-tune) | [references/iteration-diagnosis.md](references/iteration-diagnosis.md) |
| Tool-call evaluation | [references/tool-call-evaluation.md](references/tool-call-evaluation.md) |
| Grader design (RFT) | [references/grader-design.md](references/grader-design.md) |
| Reward hacking | [references/reward-hacking-prevention.md](references/reward-hacking-prevention.md) |
| Agentic RFT (tools) | [references/agentic-rft.md](references/agentic-rft.md) |
| Deployment | [references/deployment.md](references/deployment.md) |
| Training curves | [references/training-curve-analysis.md](references/training-curve-analysis.md) |
| Per-step auto-evals | [references/auto-evals.md](references/auto-evals.md) |
| Evaluation | [references/evaluation-methodology.md](references/evaluation-methodology.md) |
| Vision fine-tuning | [references/vision-fine-tuning.md](references/vision-fine-tuning.md) |
| Large file uploads | [references/large-file-uploads.md](references/large-file-uploads.md) |
| Platform gotchas | [references/platform-gotchas.md](references/platform-gotchas.md) |

## Scripts

| Script | Purpose |
|--------|---------|
| `scripts/auto_finetune.py` | Experimental autonomous SFT and distillation loop |
| `scripts/auto_rft.py` | Experimental autonomous RFT loop |
| `scripts/submit_training.py` | Submit SFT/DPO/RFT jobs |
| `scripts/monitor_training.py` | Poll job until completion |
| `scripts/calibrate_grader.py` | Find optimal RFT pass_threshold |
| `scripts/check_training.py` | Analyze curves, list checkpoints |
| `scripts/analyze_auto_evals.py` | Analyze Foundry per-step auto-evals and inspect sample-level failures |
| `scripts/deploy_model.py` | Deploy via ARM REST API |
| `scripts/evaluate_model.py` | LLM judge evaluation (prefer azure-ai-evaluation SDK in `references/evaluation-methodology.md`) |
| `scripts/convert_dataset.py` | Convert between SFT/DPO/RFT formats |
| `scripts/generate_distillation_data.py` | Generate synthetic training data from a description (combinatorial prompts → teacher) |
| `scripts/generate_dataset.py` | Foundry Data Generation API wrapper (file/openapi/traces × SimpleQnA/QnA/Conversation/ToolUse) |
| `scripts/chunk_and_generate.py` | Parallel chunked datagen — work around SimpleQnA per-source saturation |
| `scripts/transform_traces.py` | 5-step transform that makes raw Foundry traces export trainable by Azure FT |
| `scripts/transform_traces_jsonl.py` | Legacy trace-export transformer retained for compatibility |
| `scripts/score_dataset.py` | Quality scoring on training data |
| `scripts/quality_filter.py` | Filter generated rows with an LLM judge |
| `scripts/content_safety_check.py` | Pre-screen training rows with `azure-ai-evaluation` ContentSafetyEvaluator |
| `scripts/diagnose_iteration.py` | LLM-judge root-cause classifier for auto-tune ITERATE outcomes |
| `scripts/cleanup.py` | List fine-tuned models, delete uploaded files, and cancel queued jobs |
| `scripts/validate/validate_sft.py` | Validate SFT JSONL |
| `scripts/validate/validate_dpo.py` | Validate DPO preference JSONL |
| `scripts/validate/validate_rft.py` | Validate RFT JSONL and grader-related fields |
| `scripts/validate/data_stats.py` | Detect formats and report dataset/token statistics |

## Rules

1. **Always baseline first** — evaluate the base model before fine-tuning
2. **Validate data** before submitting — run `scripts/validate/validate_sft.py`
3. **Calibrate RFT graders** — target 25-50% base-model failures with meaningful score variance
4. **Evaluate checkpoints** — don't blindly deploy the final one
5. **Promote independently** — managed auto-evals rank checkpoints; a held-out production-like evaluation approves them
6. **Measure end-to-end cost** — report total application tokens and latency alongside accuracy
7. **Preserve lineage** — record exact model version, dataset/grader hashes, job/checkpoint IDs, resource, and evaluation contract

## Quick Reference

| Task | Command |
|------|---------|
| Validate SFT data | `python scripts/validate/validate_sft.py data.jsonl` |
| Submit SFT job | `python scripts/submit_training.py --model gpt-4.1-mini --training-file train.jsonl --validation-file val.jsonl --type sft` |
| Monitor job | `python scripts/monitor_training.py --job-id ftjob-xxx` |
| Analyze curves | `python scripts/check_training.py --job-id ftjob-xxx` |
| Analyze per-step auto-evals | `python scripts/analyze_auto_evals.py --job-id ftjob-xxx` |
| Deploy model | `python scripts/deploy_model.py --model-id ft:gpt-4.1-mini:... --name my-eval` |
| Evaluate model | `python scripts/evaluate_model.py --deployment-name my-eval --test-file test.jsonl` |
| Generate from doc | `python scripts/generate_dataset.py --source prompt-file --prompt-file doc.md --recipe qna --scenario sft --teacher gpt-4.1 --max-samples 200 --download` |
| Convert OpenAI tools to OpenAPI | `python scripts/generate_dataset.py --tools-from tools.json --tools-to-openapi-out tools.openapi.json` |
| Generate with Data Designer | `data-designer preview examples/data-designer/nl_to_python_sft.py --save-results` |
| Convert Data Designer output | `python scripts/convert_dataset.py --input dataset.parquet --output train.jsonl --format sft --user-column instruction --assistant-column response` |
| Distill from traces | See `workflows/traces-to-dataset.md` (export via `generate_dataset.py --source traces`, then `transform_traces.py`) |
| Diagnose ITERATE | `python scripts/diagnose_iteration.py --task-spec spec.json --baseline baseline.json --candidates evals/ --train train.jsonl --test test.jsonl --output diag.json` |

## Error Handling

| Error | Cause | Fix |
|-------|-------|-----|
| "API version not supported" | Older `openai` SDK on `/v1/` endpoint | Upgrade to `openai>=1.0` |
| "does not support fine-tuning with Standard TrainingType" | OSS model needs `globalStandard` | Use `--use-rest` flag or script auto-falls back |
| Job stuck in post-training eval | Under-provisioned tool endpoint (RFT) | Scale to S2+, enable Always On |
| "DeploymentNotReady" after ARM succeeds | ARM/data-plane race condition | Preserve known-good deployment; recreate candidate under a new name and wait 5 min |
| Content safety block at deployment | PII-dense training data | Remove problematic document types |
