"""Tests for the Codex detector."""

import pytest

from isthisai.detector.codex import CodexDetector
from isthisai.processes import ProcessInfo

detector = CodexDetector()


def test_detector_name():
    assert detector.name == "Codex"


@pytest.mark.parametrize(
    "env",
    [
        {"CODEX_THREAD_ID": "thread-id"},
        {"CODEX_SESSION_ID": "session-id"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"CODEX_THREAD_ID": "", "CODEX_SESSION_ID": ""},
        {"AI_AGENT": "opencode"},
        {"CODEX_HOME": "/home/user/.codex"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("codex", "/opt/homebrew/bin/codex app-server"),
        ("CODEX.EXE", "codex.exe exec"),
    ],
)
def test_matching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is True


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("python", "python app.py"),
        ("vim", "vim /tmp/codex"),
        ("bash", "bash -c echo codex"),
        ("codex-helper", "codex-helper"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
