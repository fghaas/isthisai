"""Tests for the logging behavior of am_i_ai and detect."""

import logging
import os

import pytest

from amiai import am_i_ai
from amiai.detection import logger
from amiai.processes import ProcessInfo


@pytest.fixture()
def clean_env(monkeypatch):
    """A known-clean environment and process table."""
    monkeypatch.setattr(os, "environ", {"HOME": "/home/user"})
    monkeypatch.setattr("amiai.detection.read_process_table", lambda: {})


def _harness_env(monkeypatch):
    monkeypatch.setitem(os.environ, "OPENCODE", "1")


def test_default_loglevel_is_warning(clean_env, caplog):
    assert am_i_ai() is False
    assert logger.level == logging.WARNING
    assert caplog.records == []


def test_no_harness_is_logged_at_info(clean_env, caplog):
    assert am_i_ai(loglevel=logging.INFO) is False
    assert "no agent harness detected" in caplog.text
    assert all(r.levelno == logging.INFO for r in caplog.records)


def test_harness_is_logged_at_info(clean_env, monkeypatch, caplog):
    _harness_env(monkeypatch)
    assert am_i_ai(loglevel=logging.INFO) is True
    assert "detected agent harness: OpenCode" in caplog.text


def test_debug_logs_every_environment_check(clean_env, monkeypatch, caplog):
    _harness_env(monkeypatch)
    assert am_i_ai(loglevel=logging.DEBUG) is True
    debug = [r.getMessage() for r in caplog.records if r.levelno == logging.DEBUG]
    info = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert "environment variable OPENCODE=1 matches OpenCode" in debug
    assert "environment variable AI_AGENT is not set" in debug
    # The process table check is skipped when the environment matched.
    assert not any(m.startswith("checking the process table") for m in info)
    # Detection stopped at the first match: no later detector was tested.
    assert not any("GOOSE_TERMINAL" in m for m in debug)


def test_all_logs_every_match_at_info(clean_env, monkeypatch, caplog):
    monkeypatch.setitem(os.environ, "OPENCODE", "1")
    monkeypatch.setitem(os.environ, "PI_CODING_AGENT", "true")
    assert am_i_ai(loglevel=logging.INFO, all=True) is True
    assert "detected agent harness: OpenCode, Pi" in caplog.text


def test_all_logs_the_skipped_fallback(clean_env, monkeypatch, caplog):
    monkeypatch.setitem(os.environ, "AI_AGENT", "opencode")
    assert am_i_ai(loglevel=logging.DEBUG, all=True) is True
    debug = [r.getMessage() for r in caplog.records if r.levelno == logging.DEBUG]
    assert (
        "skipping fallback detector ai-agent: a specific harness was detected"
        in debug
    )


def test_debug_logs_mismatched_values(clean_env, monkeypatch, caplog):
    # A harness-specific value does not match the other harnesses.
    monkeypatch.setitem(os.environ, "AGENT", "not-a-harness")
    assert am_i_ai(loglevel=logging.DEBUG) is True
    debug = [r.getMessage() for r in caplog.records if r.levelno == logging.DEBUG]
    assert "environment variable AGENT=not-a-harness does not match goose" in debug


def test_debug_logs_process_checks(clean_env, monkeypatch, caplog):
    pid = 200
    table = {
        pid: ProcessInfo(pid, 100, "python", "python am_i_ai_test.py"),
        100: ProcessInfo(100, 1, "opencode", "opencode serve"),
        1: ProcessInfo(1, 0, "init", "/sbin/init"),
    }
    monkeypatch.setattr("amiai.detection.read_process_table", lambda: table)
    monkeypatch.setattr("amiai.detection.os.getpid", lambda: pid)
    assert am_i_ai(loglevel=logging.DEBUG) is True
    debug = [r.getMessage() for r in caplog.records if r.levelno == logging.DEBUG]
    assert "process 200 (python) did not match" in debug
    assert "process 100 (opencode) matched: OpenCode" in debug
    assert "process 1 (init) did not match" in debug


def test_phase_checks_and_result_are_logged_at_info(
    clean_env, monkeypatch, caplog
):
    _harness_env(monkeypatch)
    am_i_ai(loglevel=logging.DEBUG)
    info = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert info == [
        "checking environment variables for OpenCode",
        "detected agent harness: OpenCode",
    ]
