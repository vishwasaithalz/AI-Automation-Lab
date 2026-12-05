#!/usr/bin/env python3
"""Capture actual, deterministic CLI workflow output as an animated GIF.

No external AI provider is contacted. Only synthetic repository input is used.
Requires Python >=3.10, Node >=20, and Pillow for GIF rendering.
"""
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts" / "automation-real-demo.gif"

def draw_frame(title, command, stdout):
    image = Image.new("RGB", (1250, 690), "#0d1728")
    draw = ImageDraw.Draw(image)
    try:
        mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 17)
        heading = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 24)
    except OSError:
        mono = ImageFont.load_default()
        heading = mono
    draw.rounded_rectangle((20, 20, 1230, 670), radius=15, fill="#14243a", outline="#40717c", width=2)
    draw.text((45, 45), "AI AUTOMATION LAB  /  VERIFIED LOCAL WORKFLOW", fill="#ffe28e", font=heading)
    draw.text((45, 98), title, fill="#85d9ee", font=heading)
    draw.text((45, 151), "$ " + command, fill="#98edae", font=mono)
    for i, line in enumerate(stdout.splitlines()[:21]):
        draw.text((45, 195 + i * 20), line[:108], fill="#e9eef6", font=mono)
    draw.text((45, 635), "Actual Node.js stdout | Mock provider | Synthetic inputs | No external API", fill="#a5b9c9", font=mono)
    return image

def main():
    scenes = [
        ("CLI demo", ["node", "src/cli.js", "--demo"]),
        ("Input JSON workflow", ["node", "src/cli.js", "examples/input.json"]),
    ]
    frames = []
    for title, cmd in scenes:
        result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=True, timeout=25)
        output = json.loads(result.stdout)
        if output.get("workflow") != "basic-completion" or output.get("provider") != "mock":
            raise AssertionError(f"Unexpected output from {cmd!r}")
        if "MOCK MODE: no external AI service was contacted." not in output["output"]:
            raise AssertionError("Missing mock provider disclosure")
        visible = dict(output)
        # Live timestamps vary, so show the actual recorded provider output and workflow name.
        visible.pop("started_at", None)
        visible.pop("completed_at", None)
        shown = json.dumps(visible, indent=2)
        frames.append(draw_frame(title, " ".join(cmd), shown))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUTPUT, save_all=True, append_images=frames[1:], duration=2400, loop=0, optimize=True)
    print(f"Saved {len(frames)} real CLI response frames: {OUTPUT}")

if __name__ == "__main__":
    main()
