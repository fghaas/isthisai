---
name: add-detector
description: Add a detector for your own agent harness to the isthisai library. Use when isthisai does not detect the harness you run in.
---

# Add a detector for your own agent harness

You are an agentic coding harness, and this skill makes isthisai detect you.
You work in the `isthisai` repository, and all paths below are relative to its root.
isthisai reports harnesses through two inputs: the environment variables a harness sets in the commands it runs, and the identifiers a harness leaves in the process table.

## When to use this skill

- `isthisai` exits with `1`, or reports only `ai-agent`, for your session.
- A developer asks you to make isthisai detect your harness.

If isthisai already reports your harness name, a detector for you exists.
Stop, and tell the developer.

## 1. Check the current detection

Run this from the repository root:

```bash
tox -e isthisai -- --debug
```

The output lists every environment variable check and every process check, then the detected harnesses.
Note which checks already match, and which do not.

## 2. Choose your name

Use your harness's public name, for example `OpenCode` or `goose`.
isthisai reports this name in `Detection.harnesses`, and the CLI logs it, so keep it stable and consistent with how the harness styles itself.
Derive a lowercase module slug from it (for example `opencode`), and a PascalCase detector class name (for example `OpenCodeDetector`).

## 3. Discover your environment variables

Print the environment of your shell commands, and pick out the variables your harness sets:

```bash
printenv | sort
```

A variable qualifies when it proves that a command runs inside you:

- Its value is your name, case-insensitively, such as `AI_AGENT=opencode`; record it with your name as the expected value.
- It only exists in your sessions, such as a session id or a flag like `OPENCODE_SESSION_ID`; record it with no expected value.
- Its value varies around a fixed pattern, such as a versioned name; record it as a compiled regular expression that fully matches the value.

Do not record variables that users set to configure you, such as model, provider, path, or version settings.
They do not prove that a command runs inside a harness.
Do not record `AGENT` or `AI_AGENT` with a value that is not your name.
The generic detector already covers them.

## 4. Discover your process identifiers

Walk your own process chain, because the commands you run are children of your processes:

```bash
python - <<'EOF'
import psutil

process = psutil.Process()
while process is not None:
    print(process.pid, process.ppid(), process.name(), " ".join(process.cmdline()))
    process = process.parent()
EOF
```

Identify how you appear in the process table:

- Your main process's executable name, for example `opencode`.
- A command line token that identifies you, such as a package directory that contains your project name, for example `pi-coding-agent`.
- A script named after you that a JS interpreter (`node`, `nodejs`, `bun`, `deno`) runs, for example `node /usr/local/bin/pi`.

If none of these apply, your harness has no process identifiers.
Then leave the default `detect_process` in place, as `GenericAgentDetector` does.
It reports no match without iterating the table.

## 5. Write the detector module

Create `src/isthisai/detector/<slug>.py`, modeled on `src/isthisai/detector/opencode.py`:

```python
"""Detector for the Example agent harness.

Example sets EXAMPLE=1 and AI_AGENT=example in the commands it runs.
It also leaves processes in the process table whose executable is
named ``example``, either directly or as a script.
"""

import re
from collections.abc import Mapping

from isthisai.detector import AgentDetector, ExpectedValue, _check_variable


class ExampleDetector(AgentDetector):
    """Detect the Example harness in the environment and process table."""

    name = "Example"

    #: Environment variables the harness sets, as (variable, expected
    #: value) pairs.
    #: ``None`` matches any non-empty value, a string compares
    #: case-insensitively, and a compiled regular expression must
    #: fully match the value.
    variables: tuple[tuple[str, ExpectedValue], ...] = (
        ("EXAMPLE", None),
        ("AI_AGENT", "example"),
    )

    #: Regular expressions that identify an Example process; a
    #: pattern must fully match the process name, a command line
    #: token, or the basename of a command line token.
    process_patterns: tuple[re.Pattern[str], ...] = (
        re.compile("example"),
    )

    def detect_environment(self, env: Mapping[str, str]) -> bool:
        """Return True when any Example variable is set in ``env``."""
        matches = [
            _check_variable(env, variable, expected, self.name)
            for variable, expected in self.variables
        ]
        return any(matches)
```

Replace the placeholders with your discovered values, and keep the structure:

- Every recorded variable goes into the `variables` tuple.
  `None` matches any non-empty value, a string compares case-insensitively, and a compiled regular expression must fully match the value.
- Every process identifier goes into the `process_patterns` tuple as a compiled regular expression.
  A pattern must fully match the process name, a command line token, or the basename of a command line token, with the case sensitivity given by its flags.
- `detect_environment` checks every variable, and the default `detect_process` checks every process in the chain.
  Neither stops at the first match, so the DEBUG log records every test.
  A plain substring of an argument never matches, so an editor that merely opens a file named after you must not match.
- When the patterns cannot express your identifiers, override `detect_process` and model it on `src/isthisai/detector/pi.py`, which combines a name check, a command line token check, and an interpreter check.

## 6. Register the detector

Add your module's import to `src/isthisai/detector/__init__.py` alongside the other detector imports, in alphabetical order and with the same `# noqa: E402` marker.
Add your detector instance to the `DETECTORS` tuple there, before `GenericAgentDetector()`.
The registry order defines the order of the DEBUG log lines, and the generic detector stays last.

## 7. Add tests

Create `tests/test_detector_<slug>.py`, modeled on `tests/test_detector_opencode.py`:

```python
"""Tests for the Example detector."""

import pytest

from isthisai.detector.example import ExampleDetector
from isthisai.processes import ProcessInfo

detector = ExampleDetector()


def test_detector_name():
    assert detector.name == "Example"


@pytest.mark.parametrize(
    "env",
    [
        {"EXAMPLE": "1"},
        {"AI_AGENT": "example"},
    ],
)
def test_matching_environment(env):
    assert detector.detect_environment(env) is True


@pytest.mark.parametrize(
    "env",
    [
        {},
        {"EXAMPLE": ""},
        {"AI_AGENT": "other"},
        {"EXAMPLE_MODEL": "gpt"},
    ],
)
def test_unmatching_environment(env):
    assert detector.detect_environment(env) is False


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("example", "example run"),
        ("node", "node /usr/local/bin/example"),
    ],
)
def test_matching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is True


@pytest.mark.parametrize(
    ("name", "cmdline"),
    [
        ("python", "python app.py"),
        ("bash", "bash -c true"),
        ("vim", "vim example.md"),
    ],
)
def test_unmatching_process(name, cmdline):
    table = {100: ProcessInfo(100, 1, name, cmdline)}
    assert detector.detect_process(table) is False
```

The suite must cover, at least:

- Your reported name.
- One matching environment per recorded variable, plus an empty value, a value from another harness, and a user configuration variable that must not match.
- One matching process per recorded identifier, plus an unrelated process and an argument that merely mentions your name.

## 8. Update the documentation

Update `README.md` and `CHANGELOG.md`, keeping their one-sentence-per-line style:

- README: add your variables to the Environment variables table, a row with your identifiers to the Process table section, a row with your repository and reference docs to the Supported harnesses table, and a bullet with your module to the Library organization list.
  Ask the user for the repository and docs URLs if you do not know them.
- CHANGELOG: add an entry under `Unreleased` that mirrors the existing harness entries.

## 9. Verify and commit

Run `tox` from the repository root, and fix what it reports.
The pre-commit hook runs the full suite again when you commit, so never bypass the git hooks.
Re-run the command from step 1.
Your harness name must appear in the result, and `isthisai` must exit with `0` in your session.
Commit on a topic branch, following the repository's commit conventions and any commit skill your harness provides.
