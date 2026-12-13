"""Tests for the T3 Code detector."""

import pytest

from isthisai.detector.t3code import T3CodeDetector
from isthisai.processes import ProcessInfo

detector = T3CodeDetector()


def test_detector_name():
    assert detector.name == "T3 Code"


@pytest.mark.parametrize(
    "env",
    [
        {"T3CODE_CLI_PATH": "/Users/me/.t3/bin/t3"},
        {"T3CODE_DESKTOP_HOST_SCOPE": "49446add315bdfa10f883045eac23021"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"T3CODE_CLI_PATH": ""},
        {"T3CODE_DESKTOP_HOST_SCOPE": ""},
        # The integrated terminal of a human sets these, too.
        {"T3CODE_THREAD_ID": "1aeaeff6", "TERM_PROGRAM": "t3code"},
        {"AI_AGENT": "claude-code_2-1-345_agent"},
        {"T3CODE_HOME": "/Users/me/.t3"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        (
            "T3 Code (Beta)",
            "/Applications/T3 Code (Beta).app/Contents/MacOS/T3 Code (Beta)",
        ),
        ("T3 Code", "/Applications/T3 Code.app/Contents/MacOS/T3 Code"),
        ("t3code", "/usr/bin/t3code --no-sandbox"),
        ("t3", "/opt/T3 Code (Beta)/t3code --require app.asar/apps/server"),
    ],
)
def test_matching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is True


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("t3", "t3 thread read"),
        ("T3 Code Helper", "T3 Code Helper --type=renderer"),
        ("vim", "vim t3code.md"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
