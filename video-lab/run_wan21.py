#!/usr/bin/env python3
"""Run a first genuine AI video test on a Kaggle T4 GPU.

Execution requires a Kaggle GPU notebook with internet and model downloads enabled.
This code has a syntax/guardrail check in GitHub CI, NOT a GPU-generation test.
Wan2.1-T2V-1.3B-Diffusers: Apache-2.0, see the upstream model card.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

MODEL = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
PROMPT = (
    "Original early-2000s internet cafe at dusk, empty rows of chunky CRT computers "
    "with glowing aqua screens and warm yellow fluorescent lamps, a slow cinematic "
    "camera push through the aisle, gentle dust in the light, detailed realistic scene, "
    "no people, no copyrighted logos, no words on screen."
)
NEGATIVE = "overexposed, unreadable text, watermarks, stock logos, low detail, still frame"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", default="/kaggle/working/wan21_first_gpu_clip.mp4")
    p.add_argument("--frames", type=int, default=33)
    p.add_argument("--steps", type=int, default=12)
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    if args.frames not in (17, 33, 49, 65, 81):
        p.error("Wan 2.1 needs 4*k+1 frames; use 17, 33, 49, 65 or 81")
    if not 4 <= args.steps <= 50:
        p.error("--steps must be between 4 and 50")

    import torch
    if not torch.cuda.is_available():
        raise SystemExit("CUDA GPU is unavailable. Enable a free Kaggle GPU first.")
    props = torch.cuda.get_device_properties(0)
    vram_gb = props.total_memory / (1024**3)
    print(f"GPU: {props.name}, first-card VRAM: {vram_gb:.2f} GB")
    if vram_gb < 14:
        raise SystemExit("Expected 16GB T4 or larger. No pooled VRAM assumption.")

    from diffusers import AutoencoderKLWan, WanPipeline
    from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler
    from diffusers.utils import export_to_video

    # T4 (Turing) generally uses fp16; keep VAE fp32 for stability.
    vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder="vae", torch_dtype=torch.float32)
    pipe = WanPipeline.from_pretrained(MODEL, vae=vae, torch_dtype=torch.float16)
    pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=3.0)
    pipe.enable_model_cpu_offload()
    pipe.vae.enable_tiling()

    generator = torch.Generator(device="cpu").manual_seed(args.seed)
    video = pipe(
        prompt=PROMPT,
        negative_prompt=NEGATIVE,
        height=288,
        width=512,
        num_frames=args.frames,
        num_inference_steps=args.steps,
        guidance_scale=5.0,
        generator=generator,
    ).frames[0]

    dest = Path(args.output).expanduser()
    dest.parent.mkdir(parents=True, exist_ok=True)
    export_to_video(video, str(dest), fps=12)
    if not dest.exists() or dest.stat().st_size == 0:
        raise RuntimeError("Video export produced no file.")
    run = {
        "model": MODEL,
        "prompt": PROMPT,
        "seed": args.seed,
        "frames": args.frames,
        "steps": args.steps,
        "height": 288,
        "width": 512,
        "fps": 12,
        "gpu": props.name,
        "vram_first_gpu_gb": round(vram_gb, 2),
        "rendered_at_utc": datetime.now(timezone.utc).isoformat(),
        "output": str(dest),
        "file_bytes": dest.stat().st_size,
    }
    report = dest.with_suffix(".json")
    report.write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(run, indent=2))

if __name__ == "__main__":
    main()
