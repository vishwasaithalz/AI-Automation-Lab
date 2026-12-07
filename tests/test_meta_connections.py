"""Never contact Meta in these tests; verify safe, read-only connection gating."""
from pathlib import Path
import importlib.util
import sys
import unittest

PATH = Path(__file__).resolve().parents[1] / "social" / "meta" / "connection_preflight.py"
SPEC = importlib.util.spec_from_file_location("meta_connection_preflight", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class MetaConnectionTests(unittest.TestCase):
    def test_empty_accounts_stop_before_network(self):
        def forbidden(*_args):
            raise AssertionError("Network used without credentials")
        for platform in ("facebook", "instagram"):
            result = MODULE.status_for(platform, env={}, fetch=forbidden)
            self.assertEqual(result["status"], "not_connected")

    def test_accounts_may_be_authenticated_independently(self):
        env = {
            "META_IG_USER_ID": "1234567890", "META_IG_ACCESS_TOKEN": "ig-fake",
            "META_FB_PAGE_ID": "9876543210", "META_FB_PAGE_TOKEN": "fb-fake",
        }
        calls = []
        def fake_fetch(object_id, token, fields):
            calls.append((object_id, token))
            return {"id": object_id, "username": "nostalgia.exe" if object_id == "1234567890" else None,
                    "name": "NOSTALGIA.EXE"}
        self.assertEqual(MODULE.status_for("instagram", env, fake_fetch)["status"], "connected")
        self.assertEqual(MODULE.status_for("facebook", env, fake_fetch)["status"], "connected")
        self.assertEqual(calls, [("1234567890", "ig-fake"), ("9876543210", "fb-fake")])

    def test_id_mismatch_does_not_pass(self):
        env = {"META_FB_PAGE_ID": "1234567890", "META_FB_PAGE_TOKEN": "test"}
        result = MODULE.status_for("facebook", env, lambda *_: {"id": "9999999999"})
        self.assertEqual(result["status"], "account_id_mismatch")

    def test_invalid_ids_never_make_network_calls(self):
        env = {"META_IG_USER_ID": "id-not-numeric", "META_IG_ACCESS_TOKEN": "test"}
        result = MODULE.status_for("instagram", env, lambda *_: self.fail("Shouldn't fetch"))
        self.assertEqual(result["status"], "invalid_id_format")

    def test_sanitize_network_errors(self):
        from urllib.error import HTTPError
        env = {"META_IG_USER_ID": "1234567890", "META_IG_ACCESS_TOKEN": "private"}
        def fail(*_):
            raise HTTPError("https://invalid.example", 403, "secret in body", {}, None)
        result = MODULE.status_for("instagram", env, fail)
        self.assertEqual(result["status"], "connection_failed")
        self.assertEqual(result["reason"], "HTTP 403")
        self.assertNotIn("private", str(result))


if __name__ == "__main__":
    unittest.main()
