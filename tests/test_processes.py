"""Tests for process table reading and matching."""

import pytest

from isthisai import ProcessTableError
from isthisai import processes as processes_module
from isthisai.processes import ProcessInfo, ancestors, read_process_table


class FakeError(Exception):
    """Stand-in for ``psutil.Error``."""


class FakeNoSuchProcess(FakeError):
    """Stand-in for ``psutil.NoSuchProcess``."""


class FakeProcess:
    """Stand-in for ``psutil.Process`` backed by a pid-to-attribute map."""

    def __init__(self, pid, entries):
        self._pid = pid
        self._entries = entries

    @property
    def pid(self):
        return self._pid

    def _attribute(self, attribute):
        entry = self._entries.get(self._pid)
        if entry is None:
            raise FakeNoSuchProcess(self._pid)
        if attribute in entry.get("raises", ()):
            raise FakeError(f"access denied: {attribute}")
        return entry[attribute]

    def ppid(self):
        return self._attribute("ppid")

    def name(self):
        return self._attribute("name")

    def cmdline(self):
        return self._attribute("cmdline")

    def parent(self):
        ppid = self.ppid()
        if ppid == 0 or ppid not in self._entries:
            raise FakeNoSuchProcess(ppid)
        return FakeProcess(ppid, self._entries)


class FakePsutil:
    """Stand-in for the ``psutil`` module."""

    Error = FakeError
    NoSuchProcess = FakeNoSuchProcess

    def __init__(self, entries, target_error=None):
        self._entries = entries
        self._target_error = target_error

    def Process(self, pid):
        if self._target_error is not None:
            raise self._target_error
        if pid not in self._entries:
            raise FakeNoSuchProcess(pid)
        return FakeProcess(pid, self._entries)


def _chain(*entries):
    """Build the pid-to-attribute map from (pid, ppid, name, cmdline)."""
    return {
        pid: {"ppid": ppid, "name": name, "cmdline": cmdline.split()}
        for pid, ppid, name, cmdline in entries
    }


def _install(monkeypatch, fake_psutil):
    monkeypatch.setattr(processes_module, "psutil", fake_psutil)


def test_read_process_table_walks_parent_chain(monkeypatch):
    entries = _chain(
        (1, 0, "init", "/sbin/init"),
        (100, 1, "bash", "bash -c true"),
        (200, 100, "python", "python is_this_ai_test.py"),
    )
    _install(monkeypatch, FakePsutil(entries))
    table = read_process_table(200)
    assert set(table) == {1, 100, 200}
    assert table[200] == ProcessInfo(200, 100, "python", "python is_this_ai_test.py")
    assert table[1].ppid == 0


def test_read_process_table_defaults_to_current_process(monkeypatch):
    pid = 200
    entries = _chain(
        (1, 0, "init", "/sbin/init"),
        (100, 1, "bash", "bash -c true"),
        (pid, 100, "python", "python is_this_ai_test.py"),
    )
    _install(monkeypatch, FakePsutil(entries))
    monkeypatch.setattr("isthisai.processes.os.getpid", lambda: pid)
    table = read_process_table()
    assert set(table) == {1, 100, pid}


def test_read_process_table_stops_at_vanished_parent(monkeypatch):
    # Process 1 is missing, so the walk must stop at 100.
    entries = _chain(
        (100, 1, "bash", "bash -c true"),
        (200, 100, "python", "python is_this_ai_test.py"),
    )
    _install(monkeypatch, FakePsutil(entries))
    table = read_process_table(200)
    assert set(table) == {100, 200}


def test_read_process_table_degrades_denied_fields(monkeypatch):
    entries = _chain(
        (100, 1, "bash", "bash -c true"),
        (200, 100, "python", "python is_this_ai_test.py"),
    )
    entries[200]["raises"] = ("name", "cmdline")
    _install(monkeypatch, FakePsutil(entries))
    table = read_process_table(200)
    assert table[200] == ProcessInfo(200, 100, "", "")
    assert table[100].name == "bash"


def test_read_process_table_stops_on_unreadable_parent(monkeypatch):
    entries = _chain(
        (100, 1, "bash", "bash -c true"),
        (200, 100, "python", "python is_this_ai_test.py"),
    )
    entries[100]["raises"] = ("ppid", "name", "cmdline")
    _install(monkeypatch, FakePsutil(entries))
    table = read_process_table(200)
    assert set(table) == {100, 200}
    assert table[100] == ProcessInfo(100, 0, "", "")


def test_read_process_table_raises_when_target_is_missing(monkeypatch):
    entries = _chain((100, 1, "bash", "bash -c true"))
    _install(monkeypatch, FakePsutil(entries))
    with pytest.raises(ProcessTableError, match="200"):
        read_process_table(200)


def test_read_process_table_raises_on_psutil_error(monkeypatch):
    _install(
        monkeypatch,
        FakePsutil({}, target_error=FakeError("no /proc on this system")),
    )
    with pytest.raises(ProcessTableError, match="no /proc"):
        read_process_table()


def test_read_process_table_survives_pid_cycle(monkeypatch):
    entries = _chain(
        (1, 2, "bash", "bash"),
        (2, 1, "bash", "bash"),
    )
    _install(monkeypatch, FakePsutil(entries))
    table = read_process_table(1)
    assert set(table) == {1, 2}


def test_ancestors_walks_up_to_missing_parent():
    table = {
        200: ProcessInfo(200, 100, "python", ""),
        100: ProcessInfo(100, 1, "bash", ""),
        1: ProcessInfo(1, 0, "init", ""),
    }
    chain = [process.pid for process in ancestors(200, table)]
    assert chain == [200, 100, 1]


def test_ancestors_stops_at_cycle():
    table = {
        1: ProcessInfo(1, 2, "bash", ""),
        2: ProcessInfo(2, 1, "bash", ""),
    }
    chain = [process.pid for process in ancestors(1, table)]
    assert chain == [1, 2]


def test_ancestors_yields_nothing_for_unknown_pid():
    assert list(ancestors(999, {})) == []
