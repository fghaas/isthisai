"""Exception types raised by isthisai."""


class IsThisAiError(Exception):
    """Base class for all isthisai errors."""


class ProcessTableError(IsThisAiError):
    """Raised when the process table cannot be read."""
