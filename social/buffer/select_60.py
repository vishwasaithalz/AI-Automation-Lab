#!/usr/bin/env python3
"""Select a verified MP4 from the December 6, 2026 sixty-video archival batch.

No Buffer credentials or network required. Produces one safe queue manifest.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re

HASHTAGS = "#NostalgiaEXE #IndianNostalgia #2000sKids #Throwback"
SPECIAL = {
    "white-shoe-sunday": "Sunday morning, white school shoes, and blue ink stains. One ritual, a thousand memories.",
    "the-last-mango": "The last mango of summer was never just a fruit. Who got the seed in your house?",
    "tin-roof-orchestra": "First rain on a tin roof. No playlist ever sounded quite like it.",
    "the-good-biscuits": "The good biscuits were reserved for guests, and we knew exactly where they were hidden.",
    "radio-repair-drawer": "Every home had a mysterious drawer of wires and a father who understood all of them.",
    "monsoon-uniform": "Wet socks, heavy school bags and rain that never seemed to stop. Somehow, perfect memories.",
    "the-marble-soda": "That marble clinking in a soda bottle was half the fun. Which flavour was yours?",
}
OPENERS = [
    "Do you remember {}? One little detail, an entire childhood.",
    "Only 2000s kids understand the magic of {}.",
    "{} was a whole mood. Childhood had its own soundtrack.",
    "Before everything lived on a screen, we had {}. Remember?",
    "Some memories hit harder than old photographs. {} is one of them.",
    "If {} brings you straight back home, you're one of us.",
    "It was ordinary then. {} feels priceless now.",
]


def plan_from_batch(index: int, root: Path) -> dict:
    if not 1 <= index <= 60:
        raise ValueError("Index must be between 1 and 60")
    root = Path(root)
    manifests = list(root.rglob("manifest.json"))
    if len(manifests) != 1:
        raise ValueError("Expected one batch manifest.json; got " + str(len(manifests)))
    items = json.loads(manifests[0].read_text(encoding="utf-8"))
    found = [item for item in items if item.get("index") == index]
    if len(found) != 1:
        raise ValueError("Requested episode missing or duplicated in archive manifest")
    item = found[0]
    filename = str(item["filename"])
    if not re.fullmatch(r"\d{2}_[a-z0-9-]+\.mp4", filename):
        raise ValueError("Invalid archive filename")
    if not filename.startswith(f"{index:02}_"):
        raise ValueError("Archive media index mismatch")
    matches = list(root.rglob(filename))
    if len(matches) != 1 or not matches[0].is_file():
        raise ValueError("Expected one actual video MP4 for index " + str(index))
    video = matches[0].resolve()
    if not video.is_relative_to(root.resolve()):
        raise ValueError("Video outside the extracted artifact directory")
    if video.stat().st_size < 100_000:
        raise ValueError("Original archival MP4 is empty or unexpectedly small")
    slug = str(item["title"])
    if not re.fullmatch(r"[a-z0-9-]{3,90}", slug):
        raise ValueError("Archive title is invalid")
    label = slug.replace("-", " ").title()
    line = SPECIAL.get(slug) or OPENERS[(index - 1) % len(OPENERS)].format(label.lower())
    caption = (
        f"NOSTALGIA.EXE ARCHIVE {index:02}/60\n"
        f"{line}\n"
        "Which memory is yours? 💛\n"
        f"{HASHTAGS}"
    )
    if any(x in caption for x in ("\u2014", "\u2013")):
        raise ValueError("Caption contains a forbidden long dash")
    return {
        "index": index, "title": label,
        "caption": caption,
        "video": str(video),
        "video_bytes": video.stat().st_size,
        "sha256": hashlib.sha256(video.read_bytes()).hexdigest(),
        "source": item.get("source", ""),
        "format": "MP4 1080x1920 H264 AAC",
        "archive_run": 47644076672,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", required=True, type=int)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", default="artifacts/buffer_selected_video.json", type=Path)
    args = parser.parse_args()
    plan = plan_from_batch(args.index, args.root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(f"SELECTED: original archival MP4 {plan['index']:02}/60, {plan['video_bytes']} bytes")
    print(f"TITLE: {plan['title']}")
    print("No Buffer post was created by this selection step.")


if __name__ == "__main__":
    main()
