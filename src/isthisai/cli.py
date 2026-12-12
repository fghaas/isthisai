"""Command line interface."""

import logging

import click

from isthisai import __version__
from isthisai.detection import is_this_ai, logger
from isthisai.detector import DETECTORS
from isthisai.errors import IsThisAiError

_LOG_FORMAT = "%(levelname)s: %(message)s"


def _program_name() -> str:
    """Return the name the CLI was invoked as, or ``isthisai`` outside a
    context."""
    try:
        return click.get_current_context().command_path
    except RuntimeError:
        return "isthisai"


@click.command()
@click.version_option(version=__version__)
@click.option(
    "-a",
    "--all",
    is_flag=True,
    default=False,
    envvar="ISTHISAI_ALL",
    show_envvar=True,
    help="Test every known agent instead of stopping at the first match.",
)
@click.option(
    "-m",
    "--mode",
    "modes",
    multiple=True,
    default=(),
    type=click.Choice(["env", "proc"]),
    envvar="ISTHISAI_MODE",
    show_envvar=True,
    help="Detection mode to run; pass multiple times to set their order.",
)
@click.option(
    "-e",
    "--exclude",
    "exclude",
    multiple=True,
    default=(),
    type=click.Choice([detector.name for detector in DETECTORS],
                      case_sensitive=False),
    envvar="ISTHISAI_EXCLUDE",
    show_envvar=True,
    help="Detector to turn off; pass multiple times to exclude several.",
)
@click.option(
    "-v",
    "--verbose",
    "loglevel",
    flag_value=logging.INFO,
    default=logging.WARNING,
    envvar="ISTHISAI_VERBOSE",
    show_envvar=True,
    help="Log the detection result to stderr (INFO level).",
)
@click.option(
    "--debug",
    "loglevel",
    flag_value=logging.DEBUG,
    default=logging.WARNING,
    envvar="ISTHISAI_DEBUG",
    show_envvar=True,
    help="Log every test and heuristic to stderr (DEBUG level).",
)
def main(all: bool, exclude: tuple[str, ...], loglevel: int,
         modes: tuple[str, ...]) -> None:
    """Report whether this process runs inside an AI agent harness.

    The result is the exit code: 0 when a harness is detected, 1
    otherwise. By default, detection stops at the first harness that
    matches; -a/--all tests every known agent. By default, both
    detection modes run, environment first; -m/--mode selects the
    modes and their order. Detectors named with -e/--exclude are
    skipped. With -v/--verbose the checks performed and the result,
    and with --debug every individual test, are logged to stderr.
    Every option can also be set through its ISTHISAI_* environment
    variable; the command line overrides the environment. Any error
    condition results in an exit code of 2 or greater.
    """
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logger.addHandler(handler)
    try:
        is_ai = is_this_ai(
            loglevel=loglevel, all=all, modes=modes, exclude=exclude
        )
    except IsThisAiError as exc:
        click.echo(f"{_program_name()}: {exc}", err=True)
        raise SystemExit(2) from exc
    except Exception as exc:
        click.echo(f"{_program_name()}: unexpected error: {exc}", err=True)
        raise SystemExit(2) from exc
    finally:
        logger.removeHandler(handler)
    raise SystemExit(0 if is_ai else 1)
