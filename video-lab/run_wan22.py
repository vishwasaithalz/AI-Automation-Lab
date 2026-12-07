#!/usr/bin/env python3
"""Guarded launcher for the official Wan 2.2 TI2V 5B repository.

This launcher refuses GPUs below 24 GB VRAM and never assumes multiple GPU
memory is pooled. It can prepare a command without downloading any model.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from gpu_preflight import detect_nvidia_smi

MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B"
DEFAULT_PROMPT = (
    "Original early-2000s Indian cybercafe after closing time, rows of chunky CRT "
    "computers glowing softly, ceiling fans turning slowly, cinematic push through "
    "the aisle, realistic dust in warm fluorescent light, no people, no logos, no text."
)


def build_command(repo_dir: Path, checkpoint_dir: Path, prompt: str, portrait: bool) -> list[str]:
    size = "704*1280" if portrait else "1280*704"
    return [
        sys.executable,
        str(repo_dir / "generate.py"),
        "--task",
        "ti2v-5B",
        "--size",
        size,
        "--ckpt_dir",
        str(checkpoint_dir),
        "--offload_model",
        "True",
        "--convert_model_dtype",
        "--t5_cpu",
        "--prompt",
        prompt,
    ]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--repo-dir", type=Path, default=Path("/kaggle/working/Wan2.2"))
    p.add_argument("--checkpoint-dir", type=Path, default=Path("/kaggle/working/Wan2.2-TI2V-5B"))
    p.add_argument("--prompt", default=DEFAULT_PROMPT)
    p.add_argument("--portrait", action="store_true")
    p.add_argument("--execute", action="store_true", help="Actually start official generation")
    p.add_argument("--allow-offline-plan", action="store_true", help="Print plan when no GPU is present")
    args = p.parse_args()

    try:
        gpu_name, vram_gb = detect_nvidia_smi()
    except Exception as exc:
        if not args.allow_offline_plan:
            raise SystemExit("GPU preflight failed: " + str(exc))
        gpu_name, vram_gb = "offline-plan", 0.0

    if gpu_name != "offline-plan" and vram_gb < 24:
        raise SystemExit(
            f"Wan 2.2 TI2V 5B blocked: first GPU has {vram_gb:.2f} GB. "
            "Official single-GPU path requires at least 24 GB."
        )

    cmd = build_command(args.repo_dir, args.checkpoint_dir, args.prompt, args.portrait)
    plan = {
        "model": MODEL_ID,
        "gpu": gpu_name,
        "first_gpu_vram_gb": round(vram_gb, 2),
        "repo_dir": str(args.repo_dir),
        "checkpoint_dir": str(args.checkpoint_dir),
        "size": "704*1280" if args.portrait else "1280*704",
        "command": cmd,
        "executed": bool(args.execute),
    }
    print(json.dumps(plan, indent=2))

    if not args.execute:
        return 0
    if not (args.repo_dir / "generate.py").exists():
        raise SystemExit("Official Wan2.2 generate.py is missing. Clone Wan-Video/Wan2.2 first.")
    if not args.checkpoint_dir.exists():
        raise SystemExit("Checkpoint directory is missing. Download the official Wan-AI checkpoint first.")

    subprocess.run(cmd, cwd=args.repo_dir, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
