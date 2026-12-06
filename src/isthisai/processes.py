"""Process table access via psutil and parent-chain traversal."""

import os
from collections.abc import Iterator, Mapping
from dataclasses import dataclass

import psutil

from isthisai.errors import ProcessTableError


@dataclass(frozen=True)
class ProcessInfo:
    """A single entry of the process table."""

    pid: int
    ppid: int
    name: str
    cmdline: str


def read_process_table(pid: int | None = None) -> dict[int, ProcessInfo]:
    """Read the parent chain of ``pid`` from the process table.

    The chain is read with psutil, from ``pid`` (default: the current
    process) up to the first ancestor that no longer exists or cannot be
    read.

    Args:
        pid: The process whose parent chain to read. Defaults to the
            current process.

    Returns:
        A mapping of process id to :class:`ProcessInfo`, holding ``pid``
        and every readable ancestor of it.

    Raises:
        ProcessTableError: If the process table cannot be read.
    """
    if pid is None:
        pid = os.getpid()
    try:
        target = psutil.Process(pid)
    except psutil.NoSuchProcess as exc:
        raise ProcessTableError(
            f"unable to read the process table: process {pid} not found"
        ) from exc
    except psutil.Error as exc:
        raise ProcessTableError(f"unable to read the process table: {exc}") from exc

    table: dict[int, ProcessInfo] = {}
    seen: set[int] = set()
    process: psutil.Process | None = target
    while process is not None and process.pid not in seen:
        seen.add(process.pid)
        table[process.pid] = _describe(process)
        process = _parent(process)
    return table


def ancestors(pid: int, table: Mapping[int, ProcessInfo]) -> Iterator[ProcessInfo]:
    """Yield the process chain from ``pid`` up to the first unknown parent."""
    seen: set[int] = set()
    while pid in table and pid not in seen:
        seen.add(pid)
        info = table[pid]
        yield info
        pid = info.ppid


def _describe(process: psutil.Process) -> ProcessInfo:
    """Read one process, degrading to empty fields when access is denied."""
    try:
        ppid = process.ppid()
    except psutil.Error:
        ppid = 0
    try:
        name = process.name()
    except psutil.Error:
        name = ""
    try:
        cmdline = " ".join(process.cmdline())
    except psutil.Error:
        cmdline = ""
    return ProcessInfo(pid=process.pid, ppid=ppid, name=name, cmdline=cmdline)


def _parent(process: psutil.Process) -> psutil.Process | None:
    """Return the parent of ``process``, or None when it cannot be read."""
    try:
        return process.parent()
    except psutil.Error:
        return None
