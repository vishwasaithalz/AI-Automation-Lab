# Kaggle Free GPU: Wan 2.1 1.3B first video

**State:** committed and syntax-checkable, **GPU run not yet executed**. No Kaggle account is connected to this chat. Do not count this as a completed AI render.

This uses the original [Wan-AI 1.3B Diffusers checkpoint](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers), published under Apache 2.0. It intentionally targets a single T4 16 GB card. Kaggle's two T4 cards do not share a 32 GB VRAM pool.

## One Kaggle notebook cell

Enable GPU (T4) and Internet in Kaggle notebook settings first. Then run:

```python
!git clone -q https://github.com/vishwasaithalz/AI-Automation-Lab.git /kaggle/working/AI-Automation-Lab
!pip install -q "diffusers==0.39.0" "transformers>=4.57,<5" accelerate "imageio[ffmpeg]" ftfy sentencepiece
!python /kaggle/working/AI-Automation-Lab/video-lab/run_wan21.py --output /kaggle/working/wan21_first_gpu_clip.mp4
```

Results (if model download / GPU inference succeeds):
- `/kaggle/working/wan21_first_gpu_clip.mp4`
- `/kaggle/working/wan21_first_gpu_clip.json` with actual model, seed, GPU, file size, and frame settings

Download the output before the notebook session ends. Model downloads can be several gigabytes. GPU availability, quotas, HF downloads and dependencies can change. Run with the smallest provided settings first.

The default demo is a short **original cinematic cybercafe scene**. It uses no personal photo, identity, or commercial audio. It is entirely separate from our already rendered procedural NOSTALGIA.EXE reel.

## Failure handling

- No CUDA? Enable a Kaggle GPU.
- OOM? Keep offload and VAE tiling, reduce frames to 17 and steps to 8; the model or environment may still exceed memory.
- Download blocked? Check Kaggle Internet settings, model page access and free disk space. Do not use unlicensed mirrors.
- Do not bypass usage limits or upload API credentials to public notebooks.

## Verification state

GitHub Actions only performs `py_compile` and basic non-GPU parameter guardrails. A true model-generated MP4 and run manifest are required before marking this milestone complete.
