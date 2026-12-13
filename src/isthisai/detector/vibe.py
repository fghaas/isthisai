"""Detector for the Mistral Vibe agent harness.

Mistral Vibe sets VIBE_SESSION=1 in the commands it runs.
It also leaves processes in the process table named ``vibe-rs``
(command line ``vibe``) and ``vibe-app-server``; its ACP entry point
is ``vibe-acp``.
"""

import re

from isthisai.detector import AgentDetector, ExpectedValue


class VibeDetector(AgentDetector):
    """Detect the Mistral Vibe harness in the environment and process table."""

    name = "Mistral Vibe"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("VIBE_SESSION", "1"),
    )

    #: Process patterns that identify a Mistral Vibe process; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("vibe"),
        re.compile("vibe-(rs|app-server|acp)"),
    )
