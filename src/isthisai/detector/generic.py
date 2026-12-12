"""Detector for generic agent harness indicators.

Some harnesses identify themselves with the plain AGENT and AI_AGENT
environment variables, without a harness-specific value.
These generic indicators have no signatures in the process table.
"""

from isthisai.detector import AgentDetector, ExpectedValue


class GenericAgentDetector(AgentDetector):
    """Detect generic agent harnesses from the environment only.

    This is a fallback detector: it is tested only when no specific
    harness was detected.
    """

    name = "ai-agent"

    fallback = True

    #: Environment variables that indicate a generic agent harness, as
    #: (variable, expected value) pairs; see :data:`ExpectedValue` for
    #: the matching rules.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("AGENT", None),
        ("AI_AGENT", None),
    )
