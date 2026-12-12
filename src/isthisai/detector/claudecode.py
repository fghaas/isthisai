"""Detector for the Claude Code agent harness.

Claude Code sets CLAUDECODE=1, CLAUDE_CODE_ENTRYPOINT,
CLAUDE_CODE_SESSION_ID, and AI_AGENT=claude-code_<version>_agent in
the commands it runs.
It also leaves processes in the process table whose executable is
named ``claude``, either directly or as a script, or that run the
``cli.js`` script of the ``claude-code`` npm package.
"""

import re
from isthisai.detector import AgentDetector, ExpectedValue


class ClaudeCodeDetector(AgentDetector):
    """Detect the Claude Code harness in the environment and process table."""

    name = "Claude Code"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("CLAUDECODE", "1"),
        ("CLAUDE_CODE_ENTRYPOINT", None),
        ("CLAUDE_CODE_SESSION_ID", None),
        ("AI_AGENT", re.compile(r"claude-code([_/-].*)?", re.IGNORECASE)),
    )

    #: Process patterns that identify a Claude Code process; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    #: Wrapped installations, such as the Nix package, name their
    #: executable ``.claude-wrapped``.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("claude"),
        re.compile(r"\.claude-wrapped"),
        re.compile(r".*/claude-code/cli\.js"),
    )
