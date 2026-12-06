"""Tests for the Goose detector."""

import pytest

from isthisai.detector.goose import GooseDetector
from isthisai.processes import ProcessInfo

detector = GooseDetector()


def test_detector_name():
    assert detector.name == "goose"


@pytest.mark.parametrize(
    "env",
    [
        {"GOOSE_TERMINAL": "1"},
        {"AGENT": "goose"},
        {"AGENT": "Goose"},
        {"AGENT_SESSION_ID": "20260217_5"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"GOOSE_TERMINAL": ""},
        {"AGENT": "pi"},
        {"AGENT": "1"},
        {"GOOSE_PROVIDER": "anthropic"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("goose", "goose run"),
        ("node", "node /usr/local/bin/goose"),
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
        ("vim", "vim goose.md"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
