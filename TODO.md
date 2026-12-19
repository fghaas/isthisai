# `isthisai`: A Python library and CLI to detect AI agent harnesses

Create a Python library that examines the environment to determine whether it is running in the context of an agentic coding harness.

- Follow PEP 8.
- Define the project in a modern `pyproject.toml` file.
- Use `tox` for testing, configured natively in `pyproject.toml`.
- Use the Click library to build the CLI.
- Keep the CLI optional: `pip install isthisai` installs the library only, and its only dependency is `psutil`.
- Installing the CLI requires `pip install isthisai[cli]`, which adds the `click` dependency.
- Use the psutil library for process table manipulation.
- Use `setuptools` as the build backend.
- Keep the source in a `src` layout and the tests in `tests`.
- Document the tool in `README.md`, and record changes in `CHANGELOG.md` under the `Unreleased` heading.
- Set up git hooks in a `.githooks` directory (enabled with `git config core.hooksPath .githooks`) that run the full tox suite before a commit and lint the commit message with gitlint.
- Otherwise, minimise external dependencies.

## Input

The library must consider the following inputs:

- Known environment variables set by agent harnesses.
- Known identifiers of agent harnesses found in the process table.

## User interfaces

- When imported as a Python module, a single `is_this_ai()` method must return `True` if run in the context of an AI agent harness, and `False` otherwise.
  Any error condition must result in an exception.
- When invoked as command-line application, `isthisai` must exit with 0 if invoked by an AI agent harness, and 1 otherwise.
  Any error condition must result in an exit code of 2 or greater.
- `is-this-ai` is a CLI alias for `isthisai`.
  Any error condition must result in an exit code of 2 or greater.
- When invoked with `python -m isthisai`, the CLI must behave identically as if invoked as `isthisai`.

- The CLI comes with the `cli` extra.
  Without `click`, the `isthisai` commands report how to install the CLI and exit with a code of 2 or greater.

## Library organization

Every agent being detected has its own module in `isthisai.detector`:

- OpenCode: `isthisai.detector.opencode`
- Goose: `isthisai.detector.goose`
- Pi: `isthisai.detector.pi`
- etc.

Every detector extends the `AgentDetector` base class, defined in `src/isthisai/detector/__init__.py`, which implements the following check methods:

- `detect_environment()`: scan the environment for the detector's `variables`
- `detect_process()`: search the process table for the detector's `process_patterns`

A detector only declares its `name`, `variables`, and `process_patterns`, and overrides a check method only when the defaults do not fit.

The `DETECTORS` tuple in that module lists every detector, with the generic fallback detector last.

For both detection modes, it supports regex matching.

## Selecting detection modes

By default, both detection modes are on, with the environment being scanned first.

This can be overriden by setting the `-m` or `--mode` option in the CLI:

- `-m proc`: scan the process table only
- `-m proc -m env`: run both modes, but in reverse order
- `-m env -m proc`: run modes in the normal order (this is equivalent to not passing `-m` at all)

Running *only* the environment detector (i.e. running just `-m env`) is not supported.

## Supported environments

The library should reliably detect the following agent harnesses:

| Name     | Git repository                          | Reference docs                          |
|----------|-----------------------------------------|-----------------------------------------|
| OpenCode | <https://github.com/anomalyco/opencode> | <https://opencode-tutorial.com/en/docs> |
| Goose    | <https://github.com/aaif-goose/goose>   | <https://goose-docs.ai/>                |
| Pi       | <https://github.com/earendil-works/pi>  | <https://pi.dev/docs/latest>            |

If if cannot detect any specific agent, it tests for generic AI agents as a fallback.

## Multiple matches

Detection stops at the first detected agent harness, unless invoked with the `-a` or `--all` option, which forces tests for all known agents.

## Logging and debugging

`is_this_ai()` contains a parameter named `loglevel`, mapping to log levels as understood by `logging.setLevel()`.

- The default log level is `logging.WARNING`.
- The method logs the checks it performs and the detected agent harnesses with `logging.INFO`.
- The method additionally logs every individual test performed and heuristic applied with `logging.DEBUG`.

For the `isthisai` CLI,

- the `-v` or `--verbose` option invokes `is_this_ai(loglevel=logging.INFO)`,
- the `--debug` option invokes `is_this_ai(loglevel=logging.DEBUG)`.

## Environment variables

Several command line options correspond to an environment variable:

- `--all`: `ISTHISAI_ALL`
- `-v`/`--verbose`: `ISTHISAI_VERBOSE`
- `--debug`: `ISTHISAI_DEBUG`

## Tests

Tests are based on `pytest`, with coverage via `pytest-cov`.
The test dependencies are declared in the `test` dependency group.

PEP8 enforcement is via `flake8` (outside the `pytest` suite, i.e. in a separate `tox` testenv).

`tox` runs `flake8`, the pytest suite, gitlint, and a markdown lint.

Generate coverage reports with `tox -e report`.
HTML coverage reports are in `htmlcov` (gitignored).
XML coverage report is in `coverage.xml` (gitignored).

### CI

GitHub Actions workflows:

- `build.yml`: Runs all `tox` testenvs on `push` and `pull-request`.
  Sets the `checkout` action's `ref` parameter to `${{ github.event.pull_request.head.sha }}` to make sure that Gitlint lints the correct commit.
- `release.yml`: Publishes the package to PyPI using the [Trusted Publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/) approach, to an [environment](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) named `pypi`.

## Supported Python versions

The following Python versions are supported and covered in the test matrix:

- 3.10
- 3.11
- 3.12
- 3.13
- 3.14

## Documentation

`README.md` explains

- the purpose of the library and CLI,
- installation,
- usage.

`HACKING.md` contains

- developer information,
- contribution guidelines.

`AGENTS.md` contains

- instructions for agentic coding harnesses.
