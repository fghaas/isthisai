"""Detector for the Codex agent harness."""

import re

from isthisai.detector import AgentDetector, ExpectedValue
from isthisai.processes import ProcessInfo


class CodexDetector(AgentDetector):
    """Detect Codex shell environment markers and native processes."""

    name = "Codex"

    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("CODEX_THREAD_ID", None),
        ("CODEX_SESSION_ID", None),
    )
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile(r"codex(?:\.exe)?", re.IGNORECASE),
    )

    def _matches_pattern(self, process: ProcessInfo) -> bool:
        # A command line argument named "codex" could just be a file.
        return any(pattern.fullmatch(process.name) for pattern in self.process_patterns)
