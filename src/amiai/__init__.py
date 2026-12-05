"""Detect whether the current process runs inside an AI agent harness."""

from importlib import metadata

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

# __version__ attribute as suggested by (deferred) PEP 396:
# https://www.python.org/dev/peps/pep-0396/
#
# Single-source package definition as suggested (among several
# options) by:
# https://packaging.python.org/guides/single-sourcing-package-version/
__version__ = metadata.version('amiai')
