"""Entry point for ``python -m isthisai`` and the console scripts.

The module imports without ``click``, so that a library-only
installation, one without the ``cli`` extra, reports how to install
the command line interface instead of failing with a traceback.
"""

import os
import sys

_DEFAULT_PROG_NAME = "isthisai"
_INSTALL_HINT = "install it with: pip install isthisai[cli]"


def main(prog_name: str | None = None) -> None:
    """Run the command line interface.

    Args:
        prog_name: The program name for usage messages. Defaults to
            the name the interpreter was invoked as, which the console
            scripts derive from their own name.

    Raises:
        SystemExit: With the exit code of the CLI, or with 2 when the
            ``click`` package is missing.
    """
    try:
        from isthisai.cli import main as cli_main
    except ModuleNotFoundError as exc:
        if exc.name != "click":
            raise
        _report_missing_click(prog_name)
        raise SystemExit(2) from exc
    if prog_name is None:
        cli_main()
    else:
        cli_main(prog_name=prog_name)


def _report_missing_click(prog_name: str | None) -> None:
    """Print how to install the CLI to stderr."""
    name = prog_name or os.path.basename(sys.argv[0]) or _DEFAULT_PROG_NAME
    print(
        f"{name}: the CLI requires the click package; {_INSTALL_HINT}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main(prog_name="isthisai")
