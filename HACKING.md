# Hacking

This document tells you how to work on `isthisai`.
Its main purpose is to show developers how they instruct their own agent to add a detector for itself.

## Development setup

Python 3.10 or newer and `tox` are the only prerequisites.

Enable the git hooks with `git config core.hooksPath .githooks`; they run the full suite before a commit and lint the commit message with gitlint.
The `commit-msg` hook also fails when the commit is made in an AI agent harness and the message includes neither `Assisted-by` nor `Generated-by`.

`tox` runs flake8, the pytest suite with coverage, gitlint, and a Markdown lint.
`tox -e report` additionally writes `coverage.xml` and `htmlcov/` at the repository root.
`tox -e build` builds the sdist and wheel in `dist/`.

## Commits

For any changes (Git commits) in this repository, the `Author` field in the commit must always identify a human.
Regardless of whether your change is entirely unassisted, or agent-assisted, or agent-generated, you (the author) are fully responsible for your commit.

Follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification.

Always be sure to not only describe the change itself, but also its purpose and motivation.

Credit the agent in the body of the commit message.
An agent-assisted change, where a human leads and the agent helps, must include `Assisted-by: <tool>/<model>`.
An agent-generated change, where the agent does the work, must include `Generated-by: <tool>/<model>`.
The `commit-msg` hook enforces one of the two trailers when the commit is made in an AI agent harness.

## Testing

Tests and checks run through `tox`, configured in `pyproject.toml`:

| Environment    | Purpose                                         |
|----------------|-------------------------------------------------|
| `py`           | pytest suite with coverage                      |
| `flake8`       | PEP 8 over `src` and `tests`                    |
| `report`       | pytest suite plus XML and HTML coverage reports |
| `markdownlint` | pymarkdown over all Markdown                    |
| `gitlint`      | commit message lint, used by the git hooks      |

PEP 8 is enforced by flake8 in its own `tox` environment, over `src` and `tests`.
`tox -e report` writes `coverage.xml` and `htmlcov/` at the repository root (both are gitignored).

Git hooks live in `.githooks` (enable with `git config core.hooksPath .githooks`).
The `pre-commit` and `pre-push` hooks run the full tox suite, and `commit-msg` lints the commit message with gitlint.
When `isthisai` detects an AI agent harness, the `commit-msg` hook also requires an `Assisted-by` or `Generated-by` trailer in the message.

## Add a detector for your agent

`isthisai` detects an agent harness through the environment variables it sets and the identifiers it leaves in the process table.
Each harness has its own detector module in `src/isthisai/detector/`, and the repository ships a skill that teaches an agent to add one for itself.

First, check whether your agent is detected.
Run `isthisai` from one of its shell commands; it exits with `0` when a harness is detected and `1` otherwise.
When your agent is not detected, or only detected as `ai-agent`, instruct it to read and follow the skill:

```text
You run in the Foobar harness.
isthisai does not detect you.
Read .agents/skills/add-detector/SKILL.md and follow it to add a detector for your harness.
```

Replace the harness name with your agent's own name.
The skill walks the agent through the whole job: it discovers your harness's environment variables and process identifiers from your live session, writes `src/isthisai/detector/<name>.py`, registers the detector, adds tests, updates `README.md` and `CHANGELOG.md`, and commits the change.

## Library organization

Each detected harness has its own detector module in `isthisai.detector`:

- OpenCode: `isthisai.detector.opencode`
- Goose: `isthisai.detector.goose`
- Grok Build (Cursor): `isthisai.detector.grokbuild`
- Pi: `isthisai.detector.pi`
- Claude Code: `isthisai.detector.claudecode`
- T3 Code: `isthisai.detector.t3code`
- Antigravity: `isthisai.detector.antigravity`
- generic agent indicators: `isthisai.detector.generic`

Every detector extends the `AgentDetector` base class defined in `isthisai.detector`, which is also importable from `isthisai`.
Its `detect_environment()` method scans the environment variables and its `detect_process()` method searches the process table.

## Detector layout

- `src/isthisai/detector/__init__.py`: the `AgentDetector` base class, the shared check helpers for environment variables and process patterns, and the `DETECTORS` registry.
- `src/isthisai/detector/<harness>.py`: one module per harness; each detector records its environment variables in `variables` and its process identifiers in `process_patterns`; the current detectors cover OpenCode, Goose, Grok Build (Cursor), Pi, Claude Code, T3 Code, Antigravity, and the generic `ai-agent` fallback.
- `tests/test_detector_<harness>.py`: one test module per detector.
