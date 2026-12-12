"""Tests for the Claude Code detector."""

import pytest

from isthisai.detector.claudecode import ClaudeCodeDetector
from isthisai.processes import ProcessInfo

detector = ClaudeCodeDetector()


def test_detector_name():
    assert detector.name == "Claude Code"


@pytest.mark.parametrize(
    "env",
    [
        {"CLAUDECODE": "1"},
        {"CLAUDE_CODE_ENTRYPOINT": "cli"},
        {"CLAUDE_CODE_SESSION_ID": "1aeaeff6-1174-4a6b-8381-56c55eae3f51"},
        {"AI_AGENT": "claude-code"},
        {"AI_AGENT": "Claude-Code"},
        {"AI_AGENT": "claude-code_2-1-332_agent"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"CLAUDECODE": ""},
        {"CLAUDECODE": "0"},
        {"CLAUDE_CODE_ENTRYPOINT": ""},
        {"CLAUDE_CODE_SESSION_ID": ""},
        {"AI_AGENT": "opencode"},
        {"AI_AGENT": "claude-codex"},
        {"CLAUDE_CODE_USE_BEDROCK": "1"},
        {"ANTHROPIC_MODEL": "claude-opus"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("claude", "claude --model opus"),
        ("node", "node /usr/local/bin/claude"),
        (".claude-wrapped", "/etc/profiles/per-user/me/bin/claude"),
        (".claude-wrapped", ""),
        (
            "node",
            "node /usr/lib/node_modules/@anthropic-ai/claude-code/cli.js",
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
        ("vim", "vim claude.md"),
        ("claude-desktop", "claude-desktop --no-sandbox"),
        ("node", "node cli.js"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
