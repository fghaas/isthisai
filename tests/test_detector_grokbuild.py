"""Tests for the Grok Build (Cursor) detector."""

import pytest

from isthisai.detector.grokbuild import GrokBuildDetector
from isthisai.processes import ProcessInfo

detector = GrokBuildDetector()


def test_detector_name():
    assert detector.name == "Grok Build (Cursor)"


@pytest.mark.parametrize(
    "env",
    [
        {"CURSOR_AGENT": "1"},
        {"CURSOR_CONVERSATION_ID": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"},
        {"CURSOR_REQUEST_ID": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"},
        {"AGENT_TRANSCRIPTS": "/tmp/agent-transcripts"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"CURSOR_AGENT": ""},
        {"CURSOR_CONVERSATION_ID": ""},
        {"CURSOR_REQUEST_ID": ""},
        {"AGENT_TRANSCRIPTS": ""},
        {"AI_AGENT": "opencode"},
        {"COMPOSER_HOME": "/home/user/.composer"},
        {"CURSOR_RIPGREP_PATH": "/usr/bin/rg"},
        {"CURSOR_LAYOUT": "agent"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("Cursor", "/Applications/Grok Build.app/Contents/MacOS/Cursor"),
        ("cursor", "/usr/share/cursor/cursor"),
        ("Cursor.exe", r"C:\Users\me\AppData\Local\Programs\cursor\Cursor.exe"),
        ("cursor-agent", "cursor-agent"),
        (
            "node.exe",
            r"C:\Users\me\AppData\Local\cursor-agent\versions\2026.11.05\node.exe "
            r"C:\Users\me\AppData\Local\cursor-agent\versions\2026.11.05\index.js",
        ),
        (
            "node",
            "node /home/me/.local/share/cursor-agent/versions/2026.12.10/index.js",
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
        ("vim", "vim Cursor.md"),
        ("cursor-helper", "cursor-helper run"),
        ("cursors", "cursors serve"),
        ("agent", "agent run"),
        ("node", "node /usr/local/bin/other-agent/index.js"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
