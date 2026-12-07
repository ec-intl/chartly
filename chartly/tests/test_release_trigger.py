"""Check that publication recovery cannot select an unreviewed candidate."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHA = "a" * 40


class ReleaseTriggerTests(unittest.TestCase):
    """Exercise the trigger boundary before candidate checks or credentials."""

    def check_trigger(self, event, ref, expected, candidate_status=0):
        """Run against an isolated candidate-check fixture."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            (root / "scripts/check-release-candidate.sh").write_text(
                "#!/usr/bin/env bash\n"
                'printf "%s\\n" "$@" > checked\n'
                f"exit {candidate_status}\n"
            )
            env = os.environ.copy()
            env.update(
                GITHUB_EVENT_NAME=event,
                GITHUB_REF=ref,
                GITHUB_SHA=SHA,
                EXPECTED_RELEASE_SHA=expected,
            )
            result = subprocess.run(
                ["bash", str(ROOT / "scripts/check-release-trigger.sh")],
                cwd=root,
                env=env,
                check=False,
                capture_output=True,
            )
            checked = root / "checked"
            return result.returncode, checked.read_text() if checked.exists() else None

    def test_push_retains_candidate_validation(self):
        """The ordinary main push retains the unpublished candidate guard."""
        self.assertEqual(
            self.check_trigger("push", "refs/heads/main", ""),
            (0, f"{SHA}\n--unpublished\n"),
        )

    def test_dispatch_requires_exact_main_commit(self):
        """An explicitly selected main SHA uses the same candidate guard."""
        self.assertEqual(
            self.check_trigger("workflow_dispatch", "refs/heads/main", SHA),
            (0, f"{SHA}\n--unpublished\n"),
        )

    def test_rejects_untrusted_or_stale_triggers(self):
        """Reject non-main refs, unrelated events, and missing or stale SHAs."""
        for event, ref, expected in [
            ("pull_request", "refs/heads/main", SHA),
            ("workflow_dispatch", "refs/heads/staging", SHA),
            ("push", "refs/heads/staging", ""),
            ("workflow_dispatch", "refs/heads/main", ""),
            ("workflow_dispatch", "refs/heads/main", "b" * 40),
        ]:
            with self.subTest(event=event, ref=ref, expected=expected):
                code, checked = self.check_trigger(event, ref, expected)
                self.assertNotEqual(code, 0)
                self.assertIsNone(checked)

    def test_candidate_failure_stops_recovery(self):
        """A stale or already published candidate remains a failure."""
        code, _ = self.check_trigger("workflow_dispatch", "refs/heads/main", SHA, 7)
        self.assertEqual(code, 7)

    def test_workflow_gates_deployment_on_trigger_validation(self):
        """No upload or release credential is available before validation."""
        workflow = (ROOT / ".github/workflows/cd.yml").read_text()
        self.assertIn("deployment:\n      needs: verify-candidate", workflow)
        self.assertIn("run: bash scripts/check-release-trigger.sh", workflow)
        self.assertIn("EXPECTED_RELEASE_SHA: ${{ inputs.release-sha }}", workflow)
