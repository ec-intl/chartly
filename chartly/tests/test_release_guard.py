"""Exercise the main-branch source guard without GitHub credentials."""

import os
import subprocess
from pathlib import Path
from textwrap import dedent

import pytest


@pytest.mark.parametrize(
    "event,head_ref,head_repository,repository,allowed",
    [
        ("pull_request", "staging", "ec-intl/chartly", "ec-intl/chartly", True),
        ("pull_request", "staging", "fork/chartly", "ec-intl/chartly", False),
        ("pull_request", "feature", "ec-intl/chartly", "ec-intl/chartly", False),
        ("pull_request", "", "ec-intl/chartly", "ec-intl/chartly", False),
        ("pull_request", "staging", "", "ec-intl/chartly", False),
        ("pull_request", "staging", "", "", False),
        ("merge_group", "", "", "ec-intl/chartly", True),
        ("push", "staging", "ec-intl/chartly", "ec-intl/chartly", False),
    ],
)
def test_main_source_guard(event, head_ref, head_repository, repository, allowed):
    """Only same-repository staging PRs and queue events satisfy the guard."""
    environment = os.environ.copy()
    environment.update(
        GUARD_EVENT=event,
        GUARD_HEAD_REF=head_ref,
        GUARD_HEAD_REPOSITORY=head_repository,
        GUARD_REPOSITORY=repository,
    )
    workflow = Path(__file__).resolve().parents[2] / ".github/workflows/guard.yml"
    guard_step = workflow.read_text().split("- name: Guard the main branch", 1)[1]
    guard_step = guard_step.split("- name: Notify", 1)[0]
    script = dedent(guard_step.split("run: |", 1)[1]).strip()
    result = subprocess.run(
        ["bash", "-c", script], env=environment, capture_output=True, check=False
    )
    assert (result.returncode == 0) is allowed
