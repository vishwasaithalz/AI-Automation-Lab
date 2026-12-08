"""Regression: FFmpeg audio graphs must terminate even without output -t."""
import shutil
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

from social.reels.narrated_archive import audio_mix_filter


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

    def test_invalid_duration(self):
        for length in (0, -1, 300, float("nan")):
            with self.subTest(length=length):
                with self.assertRaises(ValueError):
                    audio_mix_filter("[0:a]", length)


if __name__ == "__main__":
    unittest.main()
