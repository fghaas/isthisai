"""Shared test helpers."""

from __future__ import annotations

import logging

import pytest

from isthisai.processes import ProcessInfo


@pytest.fixture(autouse=True)
def reset_isthisai_logger():
    """Restore the isthisai logger's handlers and level after each test."""
    isthisai_logger = logging.getLogger("isthisai")
    handlers = isthisai_logger.handlers[:]
    level = isthisai_logger.level
    try:
        yield
    finally:
        for handler in handlers:
            isthisai_logger.removeHandler(handler)
        isthisai_logger.setLevel(level)


@pytest.fixture()
def make_process():
    """Return a factory for :class:`ProcessInfo` values."""

    def _make(pid, ppid, name, cmdline=""):
        return ProcessInfo(pid=pid, ppid=ppid, name=name, cmdline=cmdline)

    return _make


@pytest.fixture()
def plain_table(make_process):
    """A process table with no harness anywhere.

    The chain is: init (1) -> bash (100) -> python (200).
    """
    return {
        1: make_process(1, 0, "init", "/sbin/init"),
        100: make_process(100, 1, "bash", "bash -c true"),
        200: make_process(200, 100, "python", "python is_this_ai_test.py"),
    }
