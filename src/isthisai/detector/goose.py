"""Detector for the Goose agent harness.

Goose (developer extension shell) sets GOOSE_TERMINAL=1, AGENT=goose,
and AGENT_SESSION_ID=<session id> in the commands it runs.
It also leaves processes in the process table whose executable is
named ``goose``, either directly or as a script.
"""

import re
from collections.abc import Mapping

from isthisai.detector import AgentDetector, ExpectedValue, _check_variable


class GooseDetector(AgentDetector):
    """Detect the Goose harness in the environment and process table."""

    name = "goose"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("GOOSE_TERMINAL", None),
        ("AGENT", "goose"),
        ("AGENT_SESSION_ID", None),
    )

    #: Process patterns that identify a Goose process; a pattern must
    #: fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("goose"),
    )

    def detect_environment(self, env: Mapping[str, str]) -> bool:
        """Return True when any Goose variable is set in ``env``."""
        matches = [
            _check_variable(env, variable, expected, self.name)
            for variable, expected in self.variables
        ]
        return any(matches)
