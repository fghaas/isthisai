"""Detector for the Antigravity agent harness.

Antigravity sets ANTIGRAVITY_AGENT=1, ANTIGRAVITY_CONVERSATION_ID, and
ANTIGRAVITY_TRAJECTORY_ID in the commands it runs.
It also leaves processes in the process table named ``Antigravity`` or
``antigravity``, or language server processes invoked with
``antigravity`` in their command line.
"""

import re

from isthisai.detector import AgentDetector, ExpectedValue


class AntigravityDetector(AgentDetector):
    """Detect the Antigravity harness in the environment and process table."""

    name = "Antigravity"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("ANTIGRAVITY_AGENT", "1"),
        ("ANTIGRAVITY_CONVERSATION_ID", None),
        ("ANTIGRAVITY_TRAJECTORY_ID", None),
    )

    #: Process patterns that identify an Antigravity process; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("[Aa]ntigravity"),
    )
