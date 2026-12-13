"""Detector for the T3 Code agent harness.

T3 Code is a harness that runs other coding agents, such as Claude
Code or Codex, as its providers.
This detector identifies T3 Code itself, not the agent it runs; the
agent's own detector reports the agent.

T3 Code passes its server environment, including T3CODE_CLI_PATH and
T3CODE_DESKTOP_HOST_SCOPE, to the agents it starts.
In the process table, the T3 Code desktop app is an ancestor of every
agent it runs.
On macOS, its processes are named ``T3 Code`` or ``T3 Code (Beta)``;
on Linux, its executable is ``/opt/T3 Code (Beta)/t3code``.

The app is also an ancestor of a shell in its integrated terminal,
where a human types; that terminal only keeps T3CODE_THREAD_ID of the
``T3CODE_*`` variables.
So the environment check matches agent sessions only, while the
process check matches the integrated terminal, too.
"""

import re

from isthisai.detector import AgentDetector, ExpectedValue


class T3CodeDetector(AgentDetector):
    """Detect the T3 Code harness in the environment and process table."""

    name = "T3 Code"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("T3CODE_CLI_PATH", None),
        ("T3CODE_DESKTOP_HOST_SCOPE", None),
    )

    #: Process patterns that identify the T3 Code desktop app; a pattern
    #: must fully match the process name, a command line token, or the
    #: basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile(r"T3 Code( \(Beta\))?"),
        re.compile("t3code"),
    )
