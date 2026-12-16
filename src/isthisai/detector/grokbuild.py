"""Detector for the Grok Build (Cursor) agent harness.

Grok Build sets CURSOR_AGENT, CURSOR_CONVERSATION_ID, CURSOR_REQUEST_ID,
and AGENT_TRANSCRIPTS in the commands it runs on every platform.
It also leaves IDE processes named ``Cursor`` (macOS), ``cursor``
(Linux), or ``Cursor.exe`` (Windows), and CLI processes named
``cursor-agent`` or a Node wrapper whose path contains
``cursor-agent``, in the process table.
"""

import re

from isthisai.detector import AgentDetector, ExpectedValue


class GrokBuildDetector(AgentDetector):
    """Detect Grok Build (Cursor) in the environment and process table."""

    name = "Grok Build (Cursor)"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("CURSOR_AGENT", None),
        ("CURSOR_CONVERSATION_ID", None),
        ("CURSOR_REQUEST_ID", None),
        ("AGENT_TRANSCRIPTS", None),
    )

    #: Process patterns that identify a Grok Build / Cursor process; a
    #: pattern must fully match the process name, a command line token,
    #: or the basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        # IDE binary: macOS ``Cursor``, Linux ``cursor``, Windows ``Cursor.exe``.
        re.compile(r"Cursor(\.exe)?", re.IGNORECASE),
        # Standalone / embedded Agent CLI executable name.
        re.compile("cursor-agent", re.IGNORECASE),
        # Windows CLI often runs as node …/cursor-agent/versions/…/index.js.
        re.compile(r".*[/\\]cursor-agent[/\\].*", re.IGNORECASE),
    )
