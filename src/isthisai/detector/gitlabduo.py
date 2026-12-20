"""Detector for the GitLab Duo agent harness.

GitLab Duo (Duo Agent Platform) sets DUO_WORKFLOW_WORKFLOW_ID=<workflow
id> in the commands it runs.
It leaves no identifiers of its own in the process table, because the
agent runs inside a host process such as an IDE, so this detector
checks the environment only.
# Source https://docs.gitlab.com/user/duo_agent_platform/agents/external/\
# #cicd-variables-for-external-agents
"""

from isthisai.detector import AgentDetector, ExpectedValue


class GitLabDuoDetector(AgentDetector):
    """Detect the GitLab Duo harness in the environment."""

    name = "GitLab Duo"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs; see :data:`ExpectedValue` for the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("DUO_WORKFLOW_WORKFLOW_ID", None),
    )
