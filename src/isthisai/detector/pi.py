"""Detector for the Pi agent harness.

Pi sets AI_AGENT=pi, PI_CODING_AGENT=true, PI_SESSION_ID, and
PI_SESSION_FILE in the shell sessions it runs.
It also leaves processes in the process table that are named ``pi``,
contain ``pi-coding-agent`` in their command line, or run a script
named ``pi`` from a JS interpreter.
"""

import os
from collections.abc import Mapping

from isthisai.detector import (
    AgentDetector,
    ExpectedValue,
    _check_process,
    _check_variable,
)
from isthisai.processes import ProcessInfo

#: Interpreters that may run the Pi CLI as a script.
_INTERPRETERS = frozenset({"node", "nodejs", "bun", "deno"})


class PiDetector(AgentDetector):
    """Detect the Pi harness in the environment and process table."""

    name = "Pi"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("AI_AGENT", "pi"),
        ("PI_CODING_AGENT", None),
        ("PI_SESSION_ID", None),
        ("PI_SESSION_FILE", None),
    )

    def detect_environment(self, env: Mapping[str, str]) -> bool:
        """Return True when any Pi variable is set in ``env``."""
        matches = [
            _check_variable(env, variable, expected, self.name)
            for variable, expected in self.variables
        ]
        return any(matches)

    def detect_process(self, processes: Mapping[int, ProcessInfo]) -> bool:
        """Return True when the chain holds a Pi process."""
        matches = [
            _check_process(process, self._is_pi, self.name)
            for process in processes.values()
        ]
        return any(matches)

    @staticmethod
    def _is_pi(process: ProcessInfo) -> bool:
        """Return True when the process identifies as Pi."""
        tokens = process.cmdline.split()
        basenames = {os.path.basename(token) for token in tokens}
        return (
            process.name == "pi"
            or any("pi-coding-agent" in token for token in tokens)
            or (process.name in _INTERPRETERS and "pi" in basenames)
        )
