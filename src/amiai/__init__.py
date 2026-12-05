"""Detect whether the current process runs inside an AI agent harness."""

from amiai.detection import Detection, am_i_ai, detect
from amiai.detector import AgentDetector
from amiai.errors import AmiAiError, ProcessTableError

__all__ = [
    "AgentDetector",
    "AmiAiError",
    "Detection",
    "ProcessTableError",
    "am_i_ai",
    "detect",
]

__version__ = "0.1.0"
