"""Offline unit tests for the new Buffer integration. No Buffer credentials used."""
import importlib.util
import json
import os
from pathlib import Path
import types
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]
MODULE_PATH = BASE / "social" / "buffer" / "bridge.py"
SPEC = importlib.util.spec_from_file_location("nostalgia_buffer", MODULE_PATH)
BRIDGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BRIDGE)


class BufferBridgeTests(unittest.TestCase):
    def channel(self, service, name, link, ctype):
        return {
            "id": "channel-" + service, "service": service, "type": ctype,
            "externalLink": link, "name": name,
            "organizationId": "org123", "isDisconnected": False, "isLocked": False,
            "isQueuePaused": False,
        }

    def channels(self):
        return [
            self.channel("instagram", "nostalgia.exe.in", "https://www.instagram.com/nostalgia.exe.in/", "business"),
            self.channel("facebook", "Nostalgia.exe", "https://www.facebook.com/nostalgiaexe", "page"),
        ]

    def test_exact_destinations_only(self):
        chosen = BRIDGE.match_channels(self.channels())
        self.assertEqual(set(chosen), {"instagram", "facebook"})
        self.assertEqual(chosen["facebook"]["type"], "page")

    def test_reject_similarly_named_wrong_account(self):
        wrong = self.channels()
        wrong[0]["externalLink"] = "https://www.instagram.com/nostalgia.exe.fake/"
        with self.assertRaises(BRIDGE.BufferError):
            BRIDGE.match_channels(wrong)

    def test_reject_facebook_profile(self):
        wrong = self.channels()
        wrong[1]["type"] = "profile"
        with self.assertRaises(BRIDGE.BufferError):
            BRIDGE.match_channels(wrong)

    def test_reject_disconnected_account(self):
        wrong = self.channels()
        wrong[1]["isDisconnected"] = True
        with self.assertRaises(BRIDGE.BufferError):
            BRIDGE.match_channels(wrong)

    def test_no_token_means_no_network_and_no_posting(self):
        args = types.SimpleNamespace(video=None, caption=None, execute=False, title=None)
        with patch.dict(os.environ, {"BUFFER_API_KEY": ""}):
            with patch.object(BRIDGE, "discover", side_effect=AssertionError("Should not connect")):
                self.assertEqual(BRIDGE.run(args), 0)

    def test_missing_token_blocks_live_mode(self):
        args = types.SimpleNamespace(video="test.mp4", caption="Test", execute=True, title="Test")
        with patch.dict(os.environ, {"BUFFER_API_KEY": ""}):
            with patch.object(BRIDGE, "discover", side_effect=AssertionError("Should not connect")):
                self.assertEqual(BRIDGE.run(args), 2)

    def test_dryrun_makes_no_uploads(self):
        args = types.SimpleNamespace(video="test.mp4", caption="NOSTALGIA.EXE Episode 1", execute=False, title="Test")
        with patch.dict(os.environ, {"BUFFER_API_KEY": "dummy"}):
            with patch.object(BRIDGE, "discover", return_value=self.channels()):
                with patch.object(BRIDGE, "upload_file", side_effect=AssertionError("Upload is forbidden")):
                    self.assertEqual(BRIDGE.run(args), 0)

    def test_existing_posts_are_never_queued_twice(self):
        args = types.SimpleNamespace(video="test.mp4", caption="Unique caption", execute=True, title="Test")
        with patch.dict(os.environ, {"BUFFER_API_KEY": "dummy"}):
            with patch.object(BRIDGE, "discover", return_value=self.channels()):
                with patch.object(BRIDGE, "find_existing", return_value="already-created"):
                    with patch.object(BRIDGE, "upload_file", side_effect=AssertionError("No upload on retry")):
                        self.assertEqual(BRIDGE.run(args), 0)

    def test_original_reel_themes_are_distinct_and_safe(self):
        topics = json.loads((BASE / "social" / "reels" / "themes.json").read_text())["episodes"]
        self.assertEqual(len(topics), 14)
        self.assertEqual(len({topic["title"] for topic in topics}), 14)
        self.assertEqual(len({topic["caption"] for topic in topics}), 14)
        for topic in topics:
            for name in ("hook", "scene", "contrast", "payoff"):
                self.assertTrue(all(len(x) <= 20 for x in topic[name].splitlines()))
            self.assertNotIn("\u2014", topic["caption"])

    def test_create_post_sets_actual_reel_type_for_each_network(self):
        posts = []
        def fake_graphql(query, variables=None, **_kwargs):
            posts.append(variables["input"])
            return {"createPost": {"post": {"id": "mock-id", "dueAt": None}}}
        with patch.object(BRIDGE, "graphql", side_effect=fake_graphql):
            for service, channel in zip(("instagram", "facebook"), self.channels()):
                result = BRIDGE.create_queued_post(channel, service, "asset-id", "Approved caption", "Original Reel")
                self.assertEqual(result["status"], "queued")
            self.assertEqual(posts[0]["metadata"]["instagram"]["type"], "reel")
            self.assertEqual(posts[1]["metadata"]["facebook"]["type"], "reel")
            self.assertTrue(all(x["schedulingType"] == "automatic" for x in posts))
            self.assertTrue(all(x["assets"] == [{"video": {"id": "asset-id"}}] for x in posts))


if __name__ == "__main__":
    unittest.main()
