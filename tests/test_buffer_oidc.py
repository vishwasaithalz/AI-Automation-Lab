"""Offline safety and payload tests for the signed Buffer bridge client."""
import importlib.util
import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

PATH = pathlib.Path(__file__).resolve().parents[1] / "social" / "buffer" / "oidc_client.py"
SPEC = importlib.util.spec_from_file_location("nostalgia_buffer_oidc_client", PATH)
CLIENT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CLIENT)

class SignedBufferClientTests(unittest.TestCase):
    def test_no_manual_key_or_token_in_repository_client(self):
        text = PATH.read_text(encoding="utf-8")
        self.assertNotIn("NKE2yLt5h", text)
        self.assertNotIn('secrets.BUFFER_API_KEY', text)
        self.assertIn("ACTIONS_ID_TOKEN_REQUEST_TOKEN", text)

    def test_oidc_unavailable_fails_before_network(self):
        with patch.dict("os.environ", {"ACTIONS_ID_TOKEN_REQUEST_URL": "",
                                      "ACTIONS_ID_TOKEN_REQUEST_TOKEN": ""}):
            with self.assertRaisesRegex(RuntimeError, "OIDC is unavailable"):
                CLIENT.github_identity()

    def test_manifest_selects_exact_stable_video_asset(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = pathlib.Path(directory) / "01_white-shoe-sunday.mp4"
            filename.write_bytes(b"FAKE-DATA")
            plan = {"index": 1, "video": str(filename),
                    "caption": "NOSTALGIA.EXE ARCHIVE 01/60\nOne childhood memory. #NostalgiaEXE"}
            manifest = pathlib.Path(directory) / "manifest.json"
            manifest.write_text(json.dumps(plan), encoding="utf-8")
            result = CLIENT.prepare_item(str(manifest))
            self.assertEqual(result["index"], 1)
            self.assertEqual(result["video_url"], CLIENT.RELEASE + "01_white-shoe-sunday.mp4")
            self.assertEqual(result["caption"], plan["caption"])

    def test_reject_wrong_video_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = pathlib.Path(directory) / "manifest.json"
            manifest.write_text(json.dumps({
                "index": 1, "video": "/tmp/02_wrong.mp4",
                "caption": "NOSTALGIA.EXE ARCHIVE 01/60 test"
            }))
            with self.assertRaisesRegex(RuntimeError, "filename"):
                CLIENT.prepare_item(str(manifest))

    def test_reject_mismatched_caption(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = pathlib.Path(directory) / "manifest.json"
            manifest.write_text(json.dumps({
                "index": 1, "video": "/tmp/01_photo.mp4",
                "caption": "NOSTALGIA.EXE ARCHIVE 02/60 test"
            }))
            with self.assertRaisesRegex(RuntimeError, "Caption"):
                CLIENT.prepare_item(str(manifest))

    def test_live_approval_is_required(self):
        with patch.object(CLIENT, "call_bridge", return_value={
            "ok": True, "instagram": "verified", "facebook": "verified",
            "liveEnabled": False
        }):
            # The CLI is never allowed to enqueue when the encrypted server's
            # production release gate is off, even if both channels verify.
            import sys
            with patch.object(sys, "argv", ["oidc_client.py", "check", "--require-live"]):
                self.assertEqual(CLIENT.main(), 1)


if __name__ == "__main__":
    unittest.main()
