# `isthisai`: A Python library and CLI to detect AI agent harnesses

Create a Python library that examines the environment to determine whether it is running in the context of an agentic coding harness.

- Follow PEP 8.
- Define the project in a modern `pyproject.toml` file.
- Use `tox` for testing, configured natively in `pyproject.toml`.
- Use the Click library to build the CLI.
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

## Library organization

Every agent being detected has its own module in `isthisai.detectors`:

- OpenCode: `isthisai.detector.opencode`
- Goose: `isthisai.detector.goose`
- Pi: `isthisai.detector.pi`
- etc.

Every detector implements the `AgentDetector` interface, defined in `src/isthisai/detector/__init.py__`, that defines the following methods:

- `detect_environment()`: scan the environment for matching variables
- `detect_process()`: search the process table for matching process names

For both detection modes, it supports regex matching.

## Selecting detection modes

By default, both detection modes are on, with the environment being scanned first.

This can be overriden by setting the `-m` or `--mode` option in the CLI:

- `-m env`: scan environment variables only
- `-m proc`: scan the process table only
- `-m proc -m env`: run both modes, but in reverse order
- `-m env -m proc`: run modes in the normal order (this is equivalent to not passing `-m` at all)

## Excluding detectors

Individual detectors can be excluded (with `-e` or `--exclude`) to work around false positives:

- `-e goose`: Turn off the Goose detector
- `-e goose -e pi`: Turn off the Goose and Pi detectors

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
- The method logs the detected agent harness with `logging.INFO`.
- The method additionally logs every test performed and heuristic applied with `logging.DEBUG`.

For the `isthisai` CLI,

- the `-v` or `--verbose` option invokes `is_this_ai(loglevel=logging.INFO)`,
- the `--debug` option invokes `is_this_ai(loglevel=logging.DEBUG)`.

## Environment variables

Every command line option corresponds to an environment variable:

- `--all`: `ISTHISAI_ALL`
- `-m`/`--mode`: `ISTHISAI_MODE`
- `-e`/`--exclude`: `ISTHISAI_EXCLUDE`
- `-v`/`--verbose`: `ISTHISAI_VERBOSE`
- `--debug`: `ISTHISAI_DEBUG`

## Tests

Tests are based on `pytest`, with coverage via `pytest-cov`.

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
