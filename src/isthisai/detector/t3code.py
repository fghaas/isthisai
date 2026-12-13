"""Detector for the T3 Code agent harness.

T3 Code is a harness that runs other coding agents, such as Claude
Code or Codex, as its providers.
This detector identifies T3 Code itself, not the agent it runs; the
agent's own detector reports the agent.

T3 Code passes its server environment, including T3CODE_CLI_PATH and
T3CODE_DESKTOP_HOST_SCOPE, to the agents it starts.
Its integrated terminal strips every ``T3CODE_*`` variable except
T3CODE_THREAD_ID, so those two variables only appear in agent
sessions, while T3CODE_THREAD_ID also appears in a human's terminal.
For the same reason, the detector checks no process identifiers: the
T3 Code app is an ancestor of a human's terminal, too.
"""

from isthisai.detector import AgentDetector, ExpectedValue


class T3CodeDetector(AgentDetector):
    """Detect the T3 Code harness in the environment."""

    name = "T3 Code"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("T3CODE_CLI_PATH", None),
        ("T3CODE_DESKTOP_HOST_SCOPE", None),
    )
