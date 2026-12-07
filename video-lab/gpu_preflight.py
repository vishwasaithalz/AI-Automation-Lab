#!/usr/bin/env python3
"""Choose a free-first AI video path from the actual first GPU's VRAM.

This script never downloads weights and never starts generation.
It is safe to run in GitHub Actions, Kaggle, Colab, or a local shell.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Plan:
    gpu_name: str
    vram_gb: float
    recommended: str
    model: str | None
    reason: str
    executable_here: bool


def choose_plan(gpu_name: str, vram_gb: float) -> Plan:
    if vram_gb >= 24:
        return Plan(
            gpu_name,
            round(vram_gb, 2),
            "wan22-ti2v-5b",
            "Wan-AI/Wan2.2-TI2V-5B",
            "Official Wan 2.2 TI2V 5B single-GPU path requires at least 24 GB VRAM.",
            True,
        )
    if vram_gb >= 14:
        return Plan(
            gpu_name,
            round(vram_gb, 2),
            "wan21-t2v-1.3b",
            "Wan-AI/Wan2.1-T2V-1.3B-Diffusers",
            "Use the existing low-memory Wan 2.1 1.3B fallback on a 16 GB-class GPU.",
            True,
        )
    return Plan(
        gpu_name,
        round(vram_gb, 2),
        "no-local-generation",
        None,
        "Less than 14 GB on the first CUDA GPU. Do not start either tracked Wan path.",
        False,
    )


def detect_nvidia_smi() -> tuple[str, float]:
    exe = shutil.which("nvidia-smi")
    if not exe:
        raise RuntimeError("nvidia-smi is unavailable")
    output = subprocess.check_output(
        [
            exe,
            "--query-gpu=name,memory.total",
            "--format=csv,noheader,nounits",
            "-i",
            "0",
        ],
        text=True,
        timeout=15,
    ).strip()
    if not output:
        raise RuntimeError("No NVIDIA GPU 0 was reported")
    name, memory_mib = [part.strip() for part in output.split(",", 1)]
    return name, float(memory_mib) / 1024.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gpu-name", help="Override GPU name for offline tests")
    parser.add_argument("--vram-gb", type=float, help="Override first-card VRAM for offline tests")
    args = parser.parse_args()

    if (args.gpu_name is None) != (args.vram_gb is None):
        parser.error("--gpu-name and --vram-gb must be supplied together")

    if args.gpu_name is not None:
        name, vram = args.gpu_name, args.vram_gb
    else:
        try:
            name, vram = detect_nvidia_smi()
        except Exception as exc:
            print(
                json.dumps(
                    {
                        "gpu_detected": False,
                        "recommended": "no-local-generation",
                        "reason": str(exc),
                        "ltx25_note": (
                            "LTX 2.5 is the current LTX generation, but its weights are gated "
                            "and it is not auto-launched by this free-GPU selector."
                        ),
                    },
                    indent=2,
                )
            )
            return 2

    plan = choose_plan(name, vram)
    result = asdict(plan)
    result["gpu_detected"] = True
    result["ltx25_note"] = (
        "LTX 2.5 is tracked as a current optional path. Accept its model license and "
        "verify current hardware support before downloading large gated weights."
    )
    print(json.dumps(result, indent=2))
    return 0 if plan.executable_here else 2


if __name__ == "__main__":
    raise SystemExit(main())
