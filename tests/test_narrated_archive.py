"""Regression: FFmpeg audio graphs must terminate even without output -t."""
import shutil
import json
import sys
from unittest.mock import patch
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

from social.reels.narrated_archive import audio_mix_filter, encode_review, probe, main


@unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg unavailable")
class TestNarratedArchive(unittest.TestCase):
    def test_finite_audio_mix_with_and_without_source_audio(self):
        cases = [
            ("[0:a]", ["-f", "lavfi", "-i", "sine=frequency=220:duration=0.8",
                       "-f", "lavfi", "-i", "sine=frequency=440:duration=0.6"]),
            ("[2:a]", ["-f", "lavfi", "-i", "color=c=black:s=16x16:r=1:d=2",
                       "-f", "lavfi", "-i", "sine=frequency=440:duration=0.6",
                       "-f", "lavfi", "-i",
                       "anoisesrc=color=pink:amplitude=0.012:sample_rate=48000:d=2"]),
        ]
        with tempfile.TemporaryDirectory() as directory:
            for bed, inputs in cases:
                with self.subTest(bed=bed):
                    output = Path(directory) / "mix.wav"
                    subprocess.run(
                        ["ffmpeg", "-nostdin", "-v", "error", "-y",
                         "-filter_complex_threads", "1", *inputs,
                         "-filter_complex", audio_mix_filter(bed, 2),
                         "-map", "[a]", str(output)],
                        check=True, timeout=15,
                    )
                    with wave.open(str(output), "rb") as result:
                        seconds = result.getnframes() / result.getframerate()
                    self.assertAlmostEqual(seconds, 2.0, delta=0.05)

    def test_two_pass_review_with_and_without_original_audio(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            voice = root / "voice.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                            "sine=frequency=440:duration=0.8", str(voice)], check=True, timeout=15)
            captions = root / "caption.srt"
            captions.write_text("1\n00:00:00,000 --> 00:00:00,750\nReview fixture\n", encoding="utf-8")
            for has_audio in (True, False):
                with self.subTest(has_audio=has_audio):
                    source = root / ("audio.mp4" if has_audio else "silent.mp4")
                    command = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                               "color=c=blue:s=160x284:r=24:d=1.5"]
                    if has_audio:
                        command += ["-f", "lavfi", "-i", "sine=frequency=220:duration=1.5",
                                    "-c:a", "aac"]
                    command += ["-c:v", "libx264", "-threads", "2", "-pix_fmt", "yuv420p",
                                "-t", "1.5", str(source)]
                    subprocess.run(command, check=True, timeout=15)
                    output = encode_review(source, voice, root, f"subtitles={captions}", 1.5, has_audio)
                    meta = probe(output)
                    self.assertAlmostEqual(float(meta["format"]["duration"]), 1.5, delta=.15)
                    self.assertEqual({s["codec_name"] for s in meta["streams"]}, {"h264", "aac"})

    def test_invalid_duration(self):
        for length in (0, -1, 300, float("nan")):
            with self.subTest(length=length):
                with self.assertRaises(ValueError):
                    audio_mix_filter("[0:a]", length)



class TestTargetedArchive(unittest.TestCase):
    def test_only_selected_episode_ids_are_rendered(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            items = [{"index": i, "slug": f"episode-{i}", "lines": ["Test"]} for i in range(1,61)]
            for item in items[:10]:
                (source / f'{item["index"]:02d}_{item["slug"]}.mp4').touch()
            manifest = root / "stories.json"
            manifest.write_text(json.dumps({"episodes":items}), encoding="utf-8")
            output = root / "out"
            argv = ["narrated_archive.py", "--source", str(source), "--stories", str(manifest),
                    "--output", str(output), "--indices", "1,4", "--expected", "2"]
            with patch.object(sys,"argv",argv), patch("social.reels.narrated_archive.render",
                    side_effect=lambda path,item,root,motion: {"index":item["index"]}) as render:
                main()
                self.assertEqual([call.args[1]["index"] for call in render.call_args_list],[1,4])
            report=json.loads((output/"narration-receipt.json").read_text())
            self.assertEqual([row["index"] for row in report["reels"]],[1,4])

if __name__ == "__main__":
    unittest.main()
