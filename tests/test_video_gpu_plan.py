import importlib.util
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ROOT / "video-lab" / "gpu_preflight.py"
WAN22 = ROOT / "video-lab" / "run_wan22.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class VideoGpuPlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.preflight = load("video_gpu_preflight", PREFLIGHT)

    def test_24gb_selects_wan22(self):
        p = self.preflight.choose_plan("RTX 4090", 24.0)
        self.assertEqual(p.recommended, "wan22-ti2v-5b")
        self.assertTrue(p.executable_here)

    def test_16gb_selects_existing_wan21_fallback(self):
        p = self.preflight.choose_plan("Tesla T4", 15.75)
        self.assertEqual(p.recommended, "wan21-t2v-1.3b")
        self.assertTrue(p.executable_here)

    def test_small_gpu_is_blocked(self):
        p = self.preflight.choose_plan("Small GPU", 8.0)
        self.assertEqual(p.recommended, "no-local-generation")
        self.assertFalse(p.executable_here)

    def test_wan22_launcher_preserves_offload_flags(self):
        text = WAN22.read_text(encoding="utf-8")
        for flag in ("--offload_model", "--convert_model_dtype", "--t5_cpu", "ti2v-5B"):
            self.assertIn(flag, text)
        self.assertIn("vram_gb < 24", text)

    def test_no_credential_literals(self):
        for path in (PREFLIGHT, WAN22):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("HF_TOKEN=", text)
            self.assertNotIn("KAGGLE_KEY=", text)


if __name__ == "__main__":
    unittest.main()
