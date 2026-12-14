"""Tests for the Gemini CLI detector."""

import pytest

from isthisai.detector.geminicli import GeminiCLIDetector
from isthisai.processes import ProcessInfo

detector = GeminiCLIDetector()


def test_detector_name():
    assert detector.name == "Gemini CLI"


@pytest.mark.parametrize(
    "env",
    [
        {"GEMINI_CLI": "1"},
        {"GEMINI_CLI_NO_RELAUNCH": "true"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"GEMINI_CLI": ""},
        {"GEMINI_CLI_NO_RELAUNCH": ""},
        {"AI_AGENT": "other"},
        {"GEMINI_MODEL": "gemini-2.5-pro"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("gemini", "gemini run"),
        ("gemini-cli", "gemini-cli start"),
        (".gemini-wrapped", ".gemini-wrapped"),
        ("node", "node /usr/local/bin/gemini"),
        ("nodejs", "nodejs /usr/bin/gemini-cli"),
        ("bun", "bun /home/user/.bun/bin/gemini"),
        ("deno", "deno /opt/gemini-cli/bundle/cli.js"),
        (
            "node",
            "node /usr/lib/node_modules/@google/gemini-cli/bundle/cli.js",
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
        ("vim", "vim gemini"),
        ("nano", "nano gemini-cli"),
        ("cat", "cat /tmp/gemini.txt"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
