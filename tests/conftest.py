"""Shared test helpers."""

from __future__ import annotations

import logging

import pytest

from amiai.processes import ProcessInfo


@pytest.fixture(autouse=True)
def reset_amiai_logger():
    """Restore the amiai logger's handlers and level after each test."""
    amiai_logger = logging.getLogger("amiai")
    handlers = amiai_logger.handlers[:]
    level = amiai_logger.level
    try:
        yield
    finally:
        for handler in handlers:
            amiai_logger.removeHandler(handler)
        amiai_logger.setLevel(level)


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
        200: make_process(200, 100, "python", "python am_i_ai_test.py"),
    }
