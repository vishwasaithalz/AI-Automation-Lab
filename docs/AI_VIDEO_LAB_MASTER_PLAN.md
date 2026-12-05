# Free-First AI Video Lab | Master Plan

Status: ACTIVE PROJECT, IMPLEMENTATION PENDING
Last updated: 2026-12-05
Owner: Vishwas Aithal
Budget policy: INR 0 by default. No card-dependent or billable resources without explicit decision.

## Mission
Build a reproducible, low-cost AI-video production pipeline that actually renders video files, then assembles, reviews, and schedules original reels. Targets include NOSTALGIA.EXE, personal full-body character videos, NetMirror.fit promotional content, and EVA lab experiments.

**Operating loop:** Build -> Test -> Fix -> Document -> Deploy -> Verify -> Repeat.
**Motto:** BADALNA NAHI HAI. SUDHARNA HAI.

## Architecture
1. BrowserOS where compatible for browser automation, not assumed installed or connected. GitHub stores scripts, prompts, workflow recipes, job manifests, evidence, and revisions.
2. Free hosted generation: Google Flow for quick clips; Comfy Cloud for limited high-VRAM tests.
3. GPU notebook generation: Kaggle first; Lightning AI introductory credits next; Google Colab as fallback. Use legal supported quota and authentication, no quota bypass.
4. Oracle Cloud Always Free A1, when provisioned: CPU-only coordinator for job manifests, lightweight text models, FFmpeg, internal services. NO NVIDIA GPU, CUDA or video diffusion on Oracle.
5. Postprocess: FFmpeg assembly, captions, quality checks, appropriately licensed music/audio, 9:16 exports.
6. Human approval/review before publishing; Buffer queue for Instagram/Facebook/X where supported.

## Provider decision ledger
| Provider | Role | Constraints and verification |
| --- | --- | --- |
| Kaggle | Primary free notebook GPU | Weekly GPU allocations fluctuate. Two T4 cards are 2 x 16GB VRAM, NOT a shared 32GB pool. Verify session limits/eligibility before jobs. |
| Lightning AI | Secondary hosted GPU notebook | Intro credits and advertised hours depend on GPU, signup, and payment-card eligibility. Never assume 50 or 80 no-card hours. |
| Google Flow | Fast hosted clips | Check current free credits, region, watermark, usage rights, and prompt/model availability. |
| Comfy Cloud | Limited premium experiments | Confirm trial-run limits and supported GPU/models at execution time. |
| Google Colab | Notebook fallback | GPU and runtime availability not guaranteed; no promised daily hours. |
| Oracle Cloud Always Free | Always-on CPU services only | A1 resources and regional availability subject to provider terms; never expect CUDA GPU. |
| Amazon SageMaker Studio Lab | Existing-account fallback only | New signups were reported closed; reverify if circumstances change. AWS China SageMaker is a separate regional account, not a guaranteed free GPU. |
| Google Cloud trial | Optional, not default | GPU often needs upgrade to billable account, quotas/availability apply; budget risk. A100 commonly comes in 40GB/80GB variants, not 24GB. |
| Vast.ai / RunPod | Paid last resort | Never launch without explicit spending approval, price caps, auto-stop and deletion checks. |

## Model strategy
- Start with a small, tested LTX-Video or Wan low-VRAM workflow to prove one real clip.
- Benchmark 16GB GPU fit, output quality, latency, size, and actual quota use. Never assume 24GB weight requirements are automatically met by dual T4.
- Consider Wan 2.2 5B and larger models only after verified GPU VRAM and quantized/offload compatibility.
- Record reproducible versions, dependencies, model licenses, model weight sources, and seed values.

## Implementation milestones (all pending until evidenced)
- [x] Verify GitHub repository structure and create reproducible video lab scripts and workflows
- [ ] Create a working Kaggle notebook for one tiny video test
- [ ] Render first video, record model, VRAM, runtime, settings and output proof
- [ ] Establish alternate Lightning AI / Colab workflow
- [ ] Build FFmpeg merge, caption and audio pipeline
- [x] Add reproducible procedural NOSTALGIA.EXE reel script and copyright-safe original synthesized audio
- [ ] Verify Oracle account and provision eligible CPU node if possible
- [ ] Build a minimal CPU coordinator and job-state logging (never store platform tokens in Git)
- [x] Export and verify a 9:16 H.264/AAC **procedural animation** reel; this is not the AI-video model milestone
- [ ] Connect Buffer through approved integration, stage draft, review, schedule, verify posted result

## Safety, privacy and cost
- No API keys, passwords, payment credentials, private photos, user identities, or tokens in GitHub files/issues.
- Verify repository visibility before storing private materials. Keep public plans generic.
- Do not bypass trial limits, terms, login access restrictions, or rate limits.
- Confirm commercial rights for every video model, asset, soundtrack and service.
- Avoid accidental billing. Shut down billable GPU VMs and verify deletion.
- No automated publication without a review checkpoint.
- Never label a milestone complete merely because it is planned.

## Definition of done for Phase 1
A reproducible notebook and/or hosted workflow successfully generates one original video, saves/export it, and logs the run conditions and actual output location. No screenshots-only or theoretical benchmark counts.

## Links
- https://www.kaggle.com/code
- https://lightning.ai/
- https://labs.google/fx/tools/flow
- https://cloud.comfy.org/
- https://colab.research.google.com/
- https://www.oracle.com/cloud/free/
- https://studiolab.sagemaker.aws/
- https://cloud.google.com/free
- https://github.com/browseros-ai/BrowserOS

## Current execution state (verified 2026-12-05)
- Original procedural NOSTALGIA.EXE reel render complete. [Successful GitHub Actions run](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47491274033) saved a real 8-second 9:16 H.264/AAC MP4, thumbnail and ffprobe evidence. [Source](../social/reels/render_nostalgia.py) is reproducible, with original audio and no copyrighted assets.
- First [Wan 2.1 1.3B Kaggle runner](../video-lab/run_wan21.py) and one-cell notebook setup documented. [CI](https://github.com/vishwasaithalz/AI-Automation-Lab/actions/runs/47491379552) passed syntax/guard checks but has **not rendered model-generated video**; GPU session and model downloads remain unexecuted.
- No Kaggle or Lightning account is connected here; no GPU hours were consumed, no paid model purchased, and no hosted-model video was delivered.
- [EVA Oracle CPU-only readiness scripts](https://github.com/vishwasaithalz/EVA-Home-Lab/blob/main/docs/ORACLE_A1_CPU_NODE.md) saved in private EVA repository; [preflight CI](https://github.com/vishwasaithalz/EVA-Home-Lab/actions/runs/47491571039) succeeded. No Oracle VM is provisioned or connected.
- Buffer posting, social platform publication, and account authorization remain **unverified/unperformed**. Production schedule requires working supported integration and final content review.
- Next acceptance gate is a real external model-rendered MP4 and JSON run log from a permitted GPU session. Do not mistake a generated script or procedural animation for satisfying this gate.

