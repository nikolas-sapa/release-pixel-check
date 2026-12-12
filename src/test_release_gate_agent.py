#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from release_gate_agent import classify


class ReleaseGateAgentTest(unittest.TestCase):
    def test_pass_allows_release(self):
        got = classify(0, {"result": "pass"})
        self.assertEqual(got["decision"], "allow")
        self.assertEqual(got["action"], "confirm_release")
        self.assertFalse(got["human_review_required"])

    def test_verified_mismatch_blocks_stale_release(self):
        got = classify(1, {"result": "fail"})
        self.assertEqual(got["decision"], "deny")
        self.assertEqual(got["action"], "block_stale_release")

    def test_unverified_blocks_and_requires_review(self):
        got = classify(2, {"result": "fail"})
        self.assertEqual(got["decision"], "deny")
        self.assertEqual(got["action"], "block_unverified_release")
        self.assertTrue(got["human_review_required"])

    def test_cli_wraps_checker_evidence(self):
        here = os.path.dirname(os.path.abspath(__file__))
        root = os.path.dirname(here) if os.path.basename(here) == "src" else here
        run = subprocess.run(
            [
                sys.executable,
                os.path.join(here, "release_gate_agent.py"),
                os.path.join(root, "fixtures", "native-2.7.1.png"),
                "--expect", "2.7.1",
                "--url", "https://example.com/v1/chat/completions",
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(run.returncode, 2)
        payload = json.loads(run.stdout)
        self.assertEqual(payload["agent"], "release-gate-agent")
        self.assertEqual(payload["decision"], "deny")
        self.assertEqual(payload["action"], "block_unverified_release")
        self.assertIn("url must be", payload["evidence"]["reason"])
        self.assertIn("MiniCPM-OCR 1.0", payload["local_model_role"])


if __name__ == "__main__":
    unittest.main()
