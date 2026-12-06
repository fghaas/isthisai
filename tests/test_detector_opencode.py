"""Tests for the OpenCode detector."""

import pytest

from isthisai.detector.opencode import OpenCodeDetector
from isthisai.processes import ProcessInfo

detector = OpenCodeDetector()


def test_detector_name():
    assert detector.name == "OpenCode"


@pytest.mark.parametrize(
    "env",
    [
        {"OPENCODE": "1"},
        {"OPENCODE_SESSION_ID": "ses_abc"},
        {"AI_AGENT": "opencode"},
        {"AI_AGENT": "OpenCode"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"OPENCODE": ""},
        {"AI_AGENT": "pi"},
        {"AGENT": "1"},
        {"OPENCODE_HOME": "/home/user"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("opencode", "opencode serve"),
        ("node", "node /usr/local/bin/opencode"),
        ("opencode-foo", "opencode-foo run"),
        ("node", "node /usr/local/bin/opencode-helper"),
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
        ("vim", "vim opencode.md"),
        ("opencodefoo", "opencodefoo serve"),
        ("opencodes", "opencodes serve"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
