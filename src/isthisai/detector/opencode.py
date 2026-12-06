"""Detector for the OpenCode agent harness.

OpenCode (shell tool) sets AGENT=1, OPENCODE=1, AI_AGENT=opencode,
and OPENCODE_SESSION_ID=<session id> in the commands it runs.
It also leaves processes in the process table whose executable is
named ``opencode`` or starts with ``opencode-``, either directly or
as a script.
"""

import re
from collections.abc import Mapping

from isthisai.detector import AgentDetector, ExpectedValue, _check_variable


class OpenCodeDetector(AgentDetector):
    """Detect the OpenCode harness in the environment and process table."""

    name = "OpenCode"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("OPENCODE", None),
        ("OPENCODE_SESSION_ID", None),
        ("AI_AGENT", "opencode"),
    )

    #: Process patterns that identify an OpenCode process; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("opencode"),
        re.compile("opencode-.*"),
    )

    def detect_environment(self, env: Mapping[str, str]) -> bool:
        """Return True when any OpenCode variable is set in ``env``."""
        matches = [
            _check_variable(env, variable, expected, self.name)
            for variable, expected in self.variables
        ]
        return any(matches)
