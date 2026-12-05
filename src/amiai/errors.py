"""Exception types raised by amiai."""


class AmiAiError(Exception):
    """Base class for all amiai errors."""


class ProcessTableError(AmiAiError):
    """Raised when the process table cannot be read."""
