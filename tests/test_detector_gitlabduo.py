"""Tests for the GitLab Duo detector."""

import pytest

from isthisai.detector.gitlabduo import GitLabDuoDetector
from isthisai.processes import ProcessInfo

detector = GitLabDuoDetector()


def test_detector_name():
    assert detector.name == "GitLab Duo"


@pytest.mark.parametrize(
    "env",
    [
        {"DUO_WORKFLOW_WORKFLOW_ID": "13764847"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"DUO_WORKFLOW_WORKFLOW_ID": ""},
        {"AI_AGENT": "opencode"},
        {"AGENT": "1"},
        {"GITLAB_TOKEN": "secret"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("python", "python app.py"),
        ("bash", "bash -c true"),
        ("vim", "vim gitlabduo.md"),
    ],
)
def test_no_process_identifiers(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
