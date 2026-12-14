"""Detector for the Gemini CLI agent harness.

Gemini CLI sets GEMINI_CLI=1 and GEMINI_CLI_NO_RELAUNCH in the commands it runs.
It also leaves processes in the process table whose executable or command
line tokens are named ``gemini`` or ``gemini-cli``.
"""

import re

from isthisai.detector import AgentDetector, ExpectedValue


class GeminiCLIDetector(AgentDetector):
    """Detect the Gemini CLI harness in the environment and process table."""

    name = "Gemini CLI"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("GEMINI_CLI", "1"),
        ("GEMINI_CLI_NO_RELAUNCH", None),
    )

    #: Process patterns that identify a Gemini CLI process; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("gemini"),
        re.compile("gemini-cli"),
        re.compile(r".*/@google/gemini-cli/.*"),
    )
