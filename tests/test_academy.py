from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from academy_tools import ProgressStore
from catalog import CicdCatalog, TRACKS
from latest_updates import UpdateChecker
from updates import SOURCES
from web_server import CicdServer


class CicdAcademyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = CicdCatalog()

    def test_curriculum_covers_all_requested_tracks(self) -> None:
        expected = {
            "foundations",
            "platforms",
            "java",
            "python",
            "ai",
            "aws",
            "azure",
            "gcp",
            "delivery",
            "containers",
            "docker",
            "kubernetes",
            "integration-labs",
            "java-cloud",
            "interview",
        }
        self.assertEqual(expected, set(TRACKS))
        for track in expected:
            with self.subTest(track=track):
                self.assertGreaterEqual(len(self.catalog.topics(track)), 9)
                self.assertGreaterEqual(len(self.catalog.groups(track)), 2)
        self.assertGreaterEqual(len(self.catalog.all_topics), 170)
        self.assertGreaterEqual(len(self.catalog.topics("interview")), 30)
        self.assertGreaterEqual(len(self.catalog.topics("containers")), 15)
        self.assertGreaterEqual(len(self.catalog.topics("java-cloud")), 10)
        self.assertGreaterEqual(len(self.catalog.topics("docker")), 15)
        self.assertGreaterEqual(len(self.catalog.topics("kubernetes")), 20)
        self.assertGreaterEqual(len(self.catalog.topics("integration-labs")), 12)

    def test_every_topic_has_learning_interview_and_command_content(self) -> None:
        for topic in self.catalog.all_topics:
            with self.subTest(track=topic.track, topic=topic.id):
                self.assertTrue(topic.concept)
                self.assertTrue(topic.usage)
                self.assertTrue(topic.caution)
                self.assertTrue(topic.example)
                self.assertTrue(topic.interview)
                self.assertTrue(topic.source.startswith("https://"))
                if topic.track != "interview":
                    self.assertTrue(
                        "Interview answer:" in topic.interview
                        or "Interview angle:" in topic.interview
                    )

    def test_interview_topics_are_questions_and_answers(self) -> None:
        for topic in self.catalog.topics("interview"):
            self.assertIn("?", topic.concept)
            self.assertTrue(topic.usage)
            self.assertTrue(topic.example.endswith("\n"))
            self.assertIn("Suggested answer:", topic.interview)

    def test_progress_and_self_review_persist(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            store = ProgressStore(root)
            store.mark_studied("aws", "topic")
            store.mark_reviewed("aws", "topic", 4)
            loaded = ProgressStore(root).status()
            self.assertIn("aws:topic", loaded["studied"])
            self.assertEqual(4, loaded["reviewed"]["aws:topic"]["ratings"][0]["rating"])

    def test_cli_lists_and_formats_topic(self) -> None:
        listed = subprocess.run(
            [sys.executable, str(ROOT / "runManually.py"), "--list", "--track", "java"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(0, listed.returncode, listed.stderr)
        self.assertIn("Maven lifecycle", listed.stdout)
        shown = subprocess.run(
            [
                sys.executable,
                str(ROOT / "runManually.py"),
                "--track",
                "interview",
                "--topic",
                "interview-what-is-ci",
                "--show",
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(0, shown.returncode, shown.stderr)
        self.assertIn("QUICK VIEW", shown.stdout)
        self.assertIn("WHAT:", shown.stdout)
        self.assertIn("WHY / HOW:", shown.stdout)
        self.assertIn("WHERE IT FITS:", shown.stdout)
        self.assertIn("01  CONCEPT", shown.stdout)
        self.assertIn("04  INTERVIEW ANSWER / ANGLE", shown.stdout)
        self.assertIn("06  PIPELINE / CLI / IAC EXAMPLE", shown.stdout)

    def test_browser_catalog_progress_and_empty_state_contract(self) -> None:
        server = CicdServer(("127.0.0.1", 0))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        host, port = server.server_address
        base = f"http://{host}:{port}"
        try:
            with urllib.request.urlopen(base + "/", timeout=5) as response:
                self.assertIn("CI/CD Engineering Academy", response.read().decode())
            with urllib.request.urlopen(base + "/api/catalog", timeout=5) as response:
                payload = json.loads(response.read())
                self.assertEqual(len(self.catalog.all_topics), len(payload["topics"]))
                self.assertEqual(set(TRACKS), set(payload["tracks"]))
            topic = self.catalog.topics("python")[0]
            request = urllib.request.Request(
                base + "/api/studied",
                data=json.dumps({"track": topic.track, "topicId": topic.id}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                self.assertIn(
                    f"{topic.track}:{topic.id}",
                    json.loads(response.read())["studied"],
                )
            with urllib.request.urlopen(base + "/api/latest-updates", timeout=5) as response:
                updates = json.loads(response.read())
                self.assertEqual(len(SOURCES), len(updates))
                self.assertTrue(all(item["status"] == "fallback" for item in updates))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
        script = (ROOT / "static" / "app.js").read_text(encoding="utf-8")
        self.assertIn('byId("lesson-content").hidden = true', script)
        self.assertIn(
            'id="empty-state"',
            (ROOT / "static" / "index.html").read_text(encoding="utf-8"),
        )
        self.assertIn(
            'id="quick-what"',
            (ROOT / "static" / "index.html").read_text(encoding="utf-8"),
        )
        cli = (ROOT / "runManually.py").read_text(encoding="utf-8")
        self.assertIn("Action [c/k/r/s/p/n/b/q]", cli)
        self.assertNotIn('menu(\n                f"Actions:', cli)


    def test_latest_updates_are_bounded_official_and_fall_back(self) -> None:
        self.assertGreaterEqual(len(SOURCES), 4)
        self.assertLessEqual(len(SOURCES), 8)
        self.assertTrue(all(item["url"].startswith("https://") for item in SOURCES))
        self.assertTrue(all(item["why"] and item["learnNext"] for item in SOURCES))
        with tempfile.TemporaryDirectory() as directory:
            checker = UpdateChecker([SOURCES[0]], Path(directory) / "updates.json", user_agent="academy-test")
            with patch("latest_updates.urllib.request.urlopen", side_effect=urllib.error.URLError("TLS unavailable")):
                result = checker.check()[0]
            self.assertEqual("fallback", result["status"])
            self.assertTrue(result["fallback"])
            self.assertTrue(result["checkedAt"])
            self.assertIn("not", result["whatChanged"].lower())
            self.assertTrue((Path(directory) / "updates.json").is_file())
            self.assertEqual("local cache", checker.snapshot()[0]["fallbackSource"])

    def test_launcher_help_and_cached_latest_updates(self) -> None:
        help_result = subprocess.run(
            [sys.executable, str(ROOT / "runManually.py"), "--help"],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(0, help_result.returncode, help_result.stderr)
        self.assertIn("--latest", help_result.stdout)
        cached = subprocess.run(
            [sys.executable, str(ROOT / "runManually.py"), "--latest-cache"],
            capture_output=True, text=True, timeout=30, check=False,
        )
        self.assertEqual(0, cached.returncode, cached.stderr)
        self.assertIn("FALLBACK", cached.stdout)
        self.assertIn("What changed:", cached.stdout)
        self.assertIn("Learn next:", cached.stdout)


if __name__ == "__main__":
    unittest.main()
