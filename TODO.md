# `amiai`: A Python library and CLI to detect AI agent harnesses

Create a Python library that examines the environment to determine whether it is running in the context of an agentic coding harness.

- Follow PEP 8.
- Define the project in a modern `pyproject.toml` file.
- Use `tox` for testing, configured natively in `pyproject.toml`.
- Use the Click library to build the CLI.
- Use `setuptools` as the build backend.
- Keep the source in a `src` layout and the tests in `tests`.
- Document the tool in `README.md`, and record changes in `CHANGELOG.md` under the `Unreleased` heading.
- Set up git hooks in a `.githooks` directory (enabled with `git config core.hooksPath .githooks`) that run the full tox suite before a commit and lint the commit message with gitlint.
- Otherwise, minimise external dependencies.

## Input

The library should consider the following inputs:

- Known environment variables set by agent harnesses.
- Known identifiers of agent harnesses found in the process table.

## Interfaces

- When imported as a Python module, a single `am_i_ai()` method must return `True` if run in the context of an AI agent harness, and `False` otherwise.
  Any error condition must result in an exception.
- When invoked as command-line application, `am-i-ai` must exit with 0 if invoked by an AI agent harness, and 1 otherwise.
  Any error condition must result in an exit code of 2 or greater.

## Supported environments

The library should reliably detect the following agent harnesses:

| Name     | Git repository                          | Reference docs                          |
|----------|-----------------------------------------|-----------------------------------------|
| OpenCode | <https://github.com/anomalyco/opencode> | <https://opencode-tutorial.com/en/docs> |
| Goose    | <https://github.com/aaif-goose/goose>   | <https://goose-docs.ai/>                |
| Pi       | <https://github.com/earendil-works/pi>  | <https://pi.dev/docs/latest>            |

## Logging and debugging

`am_i_ai()` must contain a parameter named `loglevel`, mapping to log levels as understood by `logging.setLevel()`.

- The default log level is `logging.WARNING`.
- The method must log the detected agent harness with `logging.INFO`.
- The method must additionally log every test performed and heuristic applied with `logging.DEBUG`.

For the `am-i-ai` CLI,

- the `-v` or `--verbose` option invokes `am_i_ai(loglevel=logging.INFO)`,
- the `--debug` option invokes `am_i_ai(loglevel=logging.DEBUG)`.

## Tests

Tests are based on `pytest`, with PEP8 enforcement via `pytest-flake8` and coverage via `pytest-cov`.

The tox suite must run the pytest suite, gitlint, and a markdown lint, and pass without manual setup.

Generate coverage reports with `tox -e report`.
HTML coverage reports are in `htmlcov` (gitignored).
XML coverage report is in `coverage.xml` (gitignored).
