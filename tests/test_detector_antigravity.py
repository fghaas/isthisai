"""Tests for the Antigravity detector."""

import pytest

from isthisai.detector.antigravity import AntigravityDetector
from isthisai.processes import ProcessInfo

detector = AntigravityDetector()


def test_detector_name():
    assert detector.name == "Antigravity"


@pytest.mark.parametrize(
    "env",
    [
        {"ANTIGRAVITY_AGENT": "1"},
        {"ANTIGRAVITY_CONVERSATION_ID": "8223c952-bd10-4228-8b8f-b92d441a6192"},
        {"ANTIGRAVITY_TRAJECTORY_ID": "6b669a88-53ad-4b51-92a2-a177fe99add9"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"ANTIGRAVITY_AGENT": ""},
        {"ANTIGRAVITY_AGENT": "0"},
        {"ANTIGRAVITY_CONVERSATION_ID": ""},
        {"ANTIGRAVITY_TRAJECTORY_ID": ""},
        {"AI_AGENT": "opencode"},
        {"ANTIGRAVITY_APP_DATA_DIR": "/Users/me/.gemini/antigravity"},
        {"ANTIGRAVITY_LS_VERSION": "hub-2.40.0"},
        {"GOOGLE_VERTEX_PROJECT": "my-project"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("Antigravity", "/Applications/Antigravity.app/Contents/MacOS/Antigravity"),
        (
            "language_server",
            "/Applications/Antigravity.app/Contents/Resources/bin/language_server"
            " --standalone --override_ide_name antigravity",
        ),
        ("antigravity", "/usr/bin/antigravity --no-sandbox"),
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
        ("language_server", "language_server --stdio"),
        ("vim", "vim antigravity.md"),
        ("antigravity-docs", "antigravity-docs serve"),
        ("ANTIGRAVITY", "ANTIGRAVITY"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
