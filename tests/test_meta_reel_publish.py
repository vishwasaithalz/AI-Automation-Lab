"""Offline tests for the Meta Reel publisher."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import pathlib
import sys
import unittest
from unittest import mock

MODULE_PATH = pathlib.Path(__file__).resolve().parents[1] / "social" / "meta" / "meta_reel_publish.py"
SPEC = importlib.util.spec_from_file_location("meta_reel_publish", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class MetaReelPublisherTests(unittest.TestCase):
    def test_https_url_accepts_public_https(self):
        url = "https://media.example.com/reel.mp4"
        self.assertEqual(MODULE._https_url(url), url)

    def test_https_url_rejects_http(self):
        with self.assertRaises(Exception):
            MODULE._https_url("http://media.example.com/reel.mp4")

    def test_dry_run_needs_no_secret_and_makes_no_network_request(self):
        argv = [
            "meta_reel_publish.py",
            "--video-url",
            "https://media.example.com/reel.mp4",
            "--caption",
            "Approved test caption",
        ]
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", argv), mock.patch.object(
            MODULE, "_request_json", side_effect=AssertionError("network should not be called")
        ), contextlib.redirect_stdout(stdout):
            code = MODULE.main()
        self.assertEqual(code, 0)
        self.assertIn('"execute": false', stdout.getvalue())

    def test_live_mode_fails_closed_without_secrets(self):
        argv = [
            "meta_reel_publish.py",
            "--video-url",
            "https://media.example.com/reel.mp4",
            "--caption",
            "Approved test caption",
            "--execute",
        ]
        stderr = io.StringIO()
        with mock.patch.object(sys, "argv", argv), mock.patch.dict(
            os.environ,
            {"META_IG_USER_ID": "", "META_IG_ACCESS_TOKEN": ""},
            clear=False,
        ), mock.patch.object(
            MODULE, "_request_json", side_effect=AssertionError("network should not be called")
        ), contextlib.redirect_stderr(stderr):
            code = MODULE.main()
        self.assertEqual(code, 2)
        self.assertIn("requires META_IG_USER_ID and META_IG_ACCESS_TOKEN", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
