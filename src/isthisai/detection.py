"""Core detection logic."""

import logging
import os
from collections.abc import Mapping
from dataclasses import dataclass

from isthisai.detector import DETECTORS
from isthisai.processes import ProcessInfo, ancestors, read_process_table

#: Logger used by the package. Applications configure handlers; the
#: level is set by :func:`is_this_ai` from its ``loglevel`` argument.
logger = logging.getLogger("isthisai")

#: The detection modes, in their default order.
_MODES: tuple[str, ...] = ("env", "proc")


def _resolve_modes(modes: tuple[str, ...]) -> tuple[str, ...]:
    """Return the detection modes to run, in the order to run them.

    An empty tuple runs both modes, environment first.
    Duplicates keep their first position.

    Raises:
        ValueError: If ``modes`` holds an unknown mode.
    """
    unknown = [mode for mode in modes if mode not in _MODES]
    if unknown:
        raise ValueError(f"unknown detection mode(s): {', '.join(unknown)}")
    if not modes:
        return _MODES
    return tuple(dict.fromkeys(modes))


def _resolve_exclusions(exclude: tuple[str, ...]) -> tuple[str, ...]:
    """Return the detector names to exclude, folded and deduplicated.

    Names compare case-insensitively against the detector registry.

    Raises:
        ValueError: If ``exclude`` holds an unknown detector name.
    """
    known = {detector.name.casefold() for detector in DETECTORS}
    folded = [name.casefold() for name in exclude]
    unknown = [name for name in folded if name not in known]
    if unknown:
        raise ValueError(f"unknown detector name(s): {', '.join(unknown)}")
    return tuple(dict.fromkeys(folded))


@dataclass(frozen=True)
class Detection:
    """The outcome of a detection run.

    ``harnesses`` holds the names of the harnesses that matched, in
    registry order: by default at most one name, the first harness
    that matched, and with ``all=True`` every match.
    """

    harnesses: tuple[str, ...] = ()

    @property
    def is_ai(self) -> bool:
        """Return True when at least one harness was identified."""
        return bool(self.harnesses)


def detect(
    env: Mapping[str, str] | None = None,
    processes: Mapping[int, ProcessInfo] | None = None,
    pid: int | None = None,
    all: bool = False,
    modes: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
) -> Detection:
    """Determine whether process ``pid`` runs inside an AI agent harness.

    Two inputs are combined:

    - environment variables that the supported harnesses set in the
      commands they run (``env``, default: ``os.environ``), and
    - known harness identifiers found in the process table by walking
      the parent chain of ``pid`` (default: the current process).

    Every detector in :data:`isthisai.detector.DETECTORS` is applied in
    registry order, with the selected modes in the selected order.
    Detectors named in ``exclude`` are skipped, including the generic
    fallback.
    A detector whose harness is identified by one mode stops there
    and skips the remaining modes.
    A match in either input counts as detection.
    By default, both modes run, environment first, and detection
    stops at the first harness that matches.
    With ``all=True``, every known agent is tested.
    The generic ``ai-agent`` fallback is tested only when no specific
    harness is detected.

    Args:
        env: The environment to inspect. Defaults to ``os.environ``.
        processes: A process table mapping. Defaults to a live read.
        pid: The process whose parent chain to walk. Defaults to the
            current process.
        all: Test every known agent instead of stopping at the first
            detected harness.
        modes: The detection modes to run, in order: ``"env"`` scans
            the environment, ``"proc"`` scans the process table.
            Defaults to both modes, environment first.
        exclude: The names of the detectors to turn off, matched
            case-insensitively against the detector names.

    Returns:
        A :class:`Detection` with the names of the harnesses that
        matched, in registry order.

    Raises:
        ProcessTableError: If the process table cannot be read.
        ValueError: If ``modes`` holds an unknown mode or ``exclude``
            holds an unknown detector name.
    """
    if env is None:
        env = os.environ
    if pid is None:
        pid = os.getpid()
    run_modes = _resolve_modes(modes)
    excluded = _resolve_exclusions(exclude)
    table = processes
    chain: Mapping[int, ProcessInfo] | None = None
    matched: list[str] = []
    for detector in DETECTORS:
        if not all and matched:
            break
        if detector.name.casefold() in excluded:
            logger.debug("skipping excluded detector %s", detector.name)
            continue
        if detector.fallback and matched:
            logger.debug(
                "skipping fallback detector %s: a specific harness was detected",
                detector.name,
            )
            continue
        matched_detector = False
        for mode in run_modes:
            if mode == "env":
                logger.info("checking environment variables for %s", detector.name)
                matched_detector = detector.detect_environment(env)
            else:
                if chain is None:
                    if table is None:
                        table = read_process_table()
                    chain = {
                        process.pid: process
                        for process in ancestors(pid, table)
                    }
                logger.info("checking the process table for %s", detector.name)
                matched_detector = detector.detect_process(chain)
            if matched_detector:
                break
        if matched_detector:
            matched.append(detector.name)
    return Detection(harnesses=tuple(matched))


def is_this_ai(
    loglevel: int = logging.WARNING,
    all: bool = False,
    modes: tuple[str, ...] = (),
    exclude: tuple[str, ...] = (),
) -> bool:
    """Return True when this process runs inside an AI agent harness.

    Args:
        loglevel: The level to set the ``isthisai`` logger to, using the
            same values as understood by ``logging.setLevel()``.
            Defaults to ``logging.WARNING``. The checks performed and
            the detected harnesses are logged at ``logging.INFO``, and
            every individual test and heuristic at ``logging.DEBUG``.
        all: Test every known agent instead of stopping at the first
            detected harness.
        modes: The detection modes to run, in order: ``"env"`` scans
            the environment, ``"proc"`` scans the process table.
            Defaults to both modes, environment first.
        exclude: The names of the detectors to turn off, matched
            case-insensitively against the detector names.

    Raises:
        ProcessTableError: If the process table cannot be read.
        ValueError: If ``modes`` holds an unknown mode or ``exclude``
            holds an unknown detector name.
    """
    logger.setLevel(loglevel)
    result = detect(all=all, modes=modes, exclude=exclude)
    if result.is_ai:
        logger.info("detected agent harness: %s", ", ".join(result.harnesses))
    else:
        logger.info("no agent harness detected")
    return result.is_ai
