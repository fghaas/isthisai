"""Detector for the Gemini CLI agent harness.

Gemini CLI sets GEMINI_CLI=1 and GEMINI_CLI_NO_RELAUNCH in the commands it runs.
It also leaves processes in the process table whose executable is named
``gemini`` or ``gemini-cli``, or that run a Gemini CLI script from a JS
interpreter (such as ``node``, ``bun``, or ``deno``).
"""

import os
from collections.abc import Mapping

from isthisai.detector import (
    AgentDetector,
    ExpectedValue,
    _check_process,
)
from isthisai.processes import ProcessInfo

#: Interpreters that may run the Gemini CLI as a script.
_INTERPRETERS = frozenset({"node", "nodejs", "bun", "deno"})

#: Process names that identify Gemini CLI executable binaries or wrappers.
_GEMINI_NAMES = frozenset({
    "gemini",
    "gemini-cli",
    ".gemini-wrapped",
    ".gemini-cli-wrapped",
})

#: Script basenames that identify Gemini CLI when run by a JS interpreter.
_GEMINI_SCRIPT_BASENAMES = frozenset({
    "gemini",
    "gemini-cli",
    "gemini-cli.js",
})


class GeminiCLIDetector(AgentDetector):
    """Detect the Gemini CLI harness in the environment and process table."""

    name = "Gemini CLI"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("GEMINI_CLI", "1"),
        ("GEMINI_CLI_NO_RELAUNCH", None),
    )

    def detect_process(self, processes: Mapping[int, ProcessInfo]) -> bool:
        """Return True when the chain holds a Gemini CLI process."""
        matches = [
            _check_process(process, self._is_gemini, self.name)
            for process in processes.values()
        ]
        return any(matches)

    @staticmethod
    def _is_gemini(process: ProcessInfo) -> bool:
        """Return True when the process identifies as Gemini CLI."""
        if process.name in _GEMINI_NAMES:
            return True
        tokens = process.cmdline.split()
        if any(
            "/@google/gemini-cli/" in token or "/gemini-cli/" in token
            for token in tokens
        ):
            return True
        if process.name in _INTERPRETERS:
            basenames = {os.path.basename(token) for token in tokens}
            if basenames & _GEMINI_SCRIPT_BASENAMES:
                return True
        return False
