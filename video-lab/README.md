# Free-first AI Video Lab

**State:** engineering-ready. A real model-generated GPU clip is still required before marking the GPU milestone complete.

This folder deliberately separates **planning**, **hardware preflight**, and **generation**. GitHub Actions verifies code and guardrails only. It does not pretend a CPU CI runner generated diffusion video.

## Current model routing

| First GPU VRAM | Default path | Why |
| --- | --- | --- |
| 24 GB or more | Wan 2.2 TI2V 5B | Official Wan 2.2 single-GPU 720p path requires at least 24 GB VRAM |
| 14 GB to under 24 GB | Wan 2.1 T2V 1.3B | Existing low-memory fallback intended for a 16 GB-class T4 |
| Under 14 GB | Do not launch tracked Wan models | Fail early instead of relying on pooled-memory myths |

LTX-Video v0.9 is now legacy. LTX 2.5 is the current LTX generation for new projects. Its model weights use the LTX 2.x Community License and may require accepting gated Hugging Face terms. It is tracked as an optional path, not silently downloaded by CI or the free-GPU selector.

## 1. Check the GPU first

On Kaggle, Colab, Lightning, or a CUDA machine:

```bash
python video-lab/gpu_preflight.py
```

For an offline test:

```bash
python video-lab/gpu_preflight.py --gpu-name "Tesla T4" --vram-gb 15.75
```

The selector checks **GPU 0 only**. Two T4 cards are not treated as one 32 GB card.

## 2. T4 / 16 GB path

Use the existing Wan 2.1 1.3B script:

```bash
python video-lab/run_wan21.py --output /kaggle/working/wan21_first_gpu_clip.mp4
```

This remains the first target for a normal free T4 notebook because it is already guarded for first-card VRAM and CPU offload.

## 3. 24 GB+ path: Wan 2.2 TI2V 5B

The official Wan 2.2 repository documents TI2V 5B at 720p and 24 fps and says the single-GPU command can run with at least 24 GB VRAM when model offload, dtype conversion, and T5 CPU placement are enabled.

First clone and install the official project, then download the official checkpoint. Keep large weights outside Git:

```bash
git clone https://github.com/Wan-Video/Wan2.2.git /kaggle/working/Wan2.2
cd /kaggle/working/Wan2.2
pip install -r requirements.txt
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir /kaggle/working/Wan2.2-TI2V-5B
```

Preview the guarded command without running inference:

```bash
python /kaggle/working/AI-Automation-Lab/video-lab/run_wan22.py
```

Start it only after the preflight reports 24 GB or more and the official repo/checkpoint exist:

```bash
python /kaggle/working/AI-Automation-Lab/video-lab/run_wan22.py --execute
```

Portrait mode uses the official 704x1280 TI2V size:

```bash
python /kaggle/working/AI-Automation-Lab/video-lab/run_wan22.py --portrait --execute
```

## 4. LTX 2.5 status

For new LTX work, use the current LTX-2 repository and LTX 2.5 model documentation rather than the legacy LTX-Video v0.9 repository.

Do not auto-download LTX 2.5 in a public notebook. The weights can be gated, the model license is distinct from the Apache-2.0 code license, and current local-generation hardware guidance should be checked before committing notebook storage or GPU time.

## Proof required before calling generation complete

A genuine GPU milestone needs all of these:

1. The generated MP4 file.
2. A run manifest containing model, seed, frame settings, GPU name, first-card VRAM, and file size.
3. FFprobe confirmation of video dimensions, duration, and codec.
4. No model-download errors or out-of-memory failure.
5. A clear distinction between local/generated media and hosted commercial API output.

Until those receipts exist, the status is **pipeline ready, generation unverified**.
