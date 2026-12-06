"""Detect whether the current process runs inside an AI agent harness."""

from importlib import metadata

from isthisai.detection import Detection, detect, is_this_ai
from isthisai.detector import AgentDetector
from isthisai.errors import IsThisAiError, ProcessTableError

__all__ = [
    "AgentDetector",
    "Detection",
    "IsThisAiError",
    "ProcessTableError",
    "detect",
    "is_this_ai",
]

# __version__ attribute as suggested by (deferred) PEP 396:
# https://www.python.org/dev/peps/pep-0396/
#
# Single-source package definition as suggested (among several
# options) by:
# https://packaging.python.org/guides/single-sourcing-package-version/
__version__ = metadata.version('isthisai')
