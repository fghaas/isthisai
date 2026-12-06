"""Tests for the Pi detector."""

import pytest

from isthisai.detector.pi import PiDetector
from isthisai.processes import ProcessInfo

detector = PiDetector()


def test_detector_name():
    assert detector.name == "Pi"


@pytest.mark.parametrize(
    "env",
    [
        {"AI_AGENT": "pi"},
        {"AI_AGENT": "Pi"},
        {"PI_CODING_AGENT": "true"},
        {"PI_SESSION_ID": "pi_abc"},
        {"PI_SESSION_FILE": "/tmp/sessions/pi.jsonl"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"AI_AGENT": "opencode"},
        {"PI_CODING_AGENT": ""},
        {"PI_SESSION_ID": ""},
        {"AGENT": "1"},
        {"PI_OFFLINE": "1"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("pi", "pi"),
        (
            "node",
            "node /usr/lib/node_modules/@earendil-works/pi-coding-agent/index.js",
        ),
        ("bun", "bun /usr/local/bin/pi"),
        ("nodejs", "nodejs /usr/bin/pi"),
        ("deno", "deno /usr/bin/pi"),
    ],
)
def test_matching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is True


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("vim", "vim pi"),
        ("node", "node app.js"),
        ("bash", "bash -c true"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
