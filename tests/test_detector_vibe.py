"""Tests for the Mistral Vibe detector."""

import pytest

from isthisai.detector.vibe import VibeDetector
from isthisai.processes import ProcessInfo

detector = VibeDetector()


def test_detector_name():
    assert detector.name == "Mistral Vibe"


@pytest.mark.parametrize(
    "env",
    [
        {"VIBE_SESSION": "1"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"VIBE_SESSION": ""},
        {"VIBE_SESSION": "0"},
        {"AI_AGENT": "opencode"},
        {"VIBE_APP_SERVER_BIN": "/home/me/.local/bin/vibe-app-server"},
        {"MISTRAL_API_KEY": "secret"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("vibe-rs", "vibe"),
        ("vibe", "vibe --prompt hello"),
        ("python3.14", "vibe-app-server"),
        (
            "python3.14",
            "python /home/me/.local/share/uv/tools/mistral-vibe/bin/vibe-acp",
        ),
    ],
)
def test_matching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is True


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("python", "python app.py"),
        ("bash", "bash -c true"),
        ("vim", "vim vibe.md"),
        ("vibes", "vibes --play"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
