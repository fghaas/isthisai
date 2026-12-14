# `isthisai` (Is This AI?)

A Python library and CLI that detects whether the current process runs in the context of an agentic coding harness.

## What's this for?

`isthisai` hides rather complicated heuristics in a simple library function call, which tells you with reasonable accuracy whether it's being invoked in the context of a coding agent harness or not.

You might use this

* in a Git `commit-msg` hook, to ensure that an agent-created commit includes `Assisted-by` or `Generated-by` in the commit message.
* in conditional test cases, so you can run them only if your agent invokes your test suite.
* anywhere in your own code, in case you want it to behave differently when run inside or outside an agent harness.

## Installation

`isthisai` requires Python 3.10 or newer.

To use just the library, whose only runtime dependency is `psutil`, add this to your own project's `pyproject.toml`:

```bash
dependencies = [
    "isthisai",
]
```

To install the command line interface, include the `cli` extra, which adds the `click` dependency:

```bash
pip install isthisai[cli]
```

With `pipx`:

```bash
pipx install "isthisai[cli]"
```

## Python API

```python
from isthisai import is_this_ai

if is_this_ai():
    print("Hello, agent.")
```

`is_this_ai()` returns `True` when the current process runs in the context of an AI agent harness and `False` otherwise.
Error conditions, such as an unreadable process table, raise `isthisai.IsThisAiError`.

`is_this_ai()` accepts a `loglevel` parameter with the values understood by `logging.setLevel()`, defaulting to `logging.WARNING`.
The logger is named `isthisai`.
The checks performed and the detected harnesses are logged at INFO level, and every individual test performed and heuristic applied at DEBUG level:

```python
import logging

from isthisai import is_this_ai

if is_this_ai(loglevel=logging.DEBUG):
    print("Hello, agent.")
```

To see which harnesses matched, call `isthisai.detect()`:

```python
from isthisai import detect

result = detect()
print(result.is_ai, result.harnesses)  # True ("OpenCode",)
```

By default, `detect()` stops at the first harness that matches.
Pass `all=True` to test every known agent; `is_this_ai()` accepts the same parameter.

Both functions accept a `modes` parameter that selects the detection modes and their order.
By default, both modes run, environment first.

Note that the library call does *not* honour the `ISTHISAI_*` environment variables that the CLI supports (see below).
This is deliberate: when invoking the library call, the caller is expected to fully define the configuration.

## Command line

`isthisai` (or its alias, `is-this-ai`) reports whether it was invoked from an AI agent harness.
It is also available as a Python module, and `python -m isthisai` behaves identically to `isthisai`.

| Exit code | Meaning                                    |
|-----------|--------------------------------------------|
| 0         | Invoked by an AI agent harness             |
| 1         | Not invoked by an AI agent harness         |
| >=2       | Error (such as an unreadable process table, or the `cli` extra not being installed) |

By default, the command is silent, to be least intrusive in a shell script:

```console
$ isthisai
$ echo $?
0
```

With `-v` or `--verbose`, the checks performed and the detected harnesses are logged to stderr at INFO level.
`--debug` additionally logs every individual test performed and heuristic applied at DEBUG level.

```console
$ isthisai -v
INFO: checking environment variables for OpenCode
INFO: checking the process table for OpenCode
INFO: detected agent harness: OpenCode
```

By default, detection stops at the first harness that matches.
With `-a` or `--all`, every known agent is tested and all matches are reported.

By default, both detection modes run, and the environment is scanned first.
Pass `-m` or `--mode` to select the detection modes and their order:

* `-m proc`: scan the process table only.
* `-m proc -m env`: run both modes, process table first.
* `-m env -m proc`: run both modes in the normal order (the same as not passing `-m` at all).

Running *only* the environment detector (just `-m env`) is not supported.

Several options can also be set through an environment variable:

| Option           | Variable           |
|------------------|--------------------|
| `-a`/`--all`     | `ISTHISAI_ALL`     |
| `-v`/`--verbose` | `ISTHISAI_VERBOSE` |
| `--debug`        | `ISTHISAI_DEBUG`   |

A truthy value such as `1` or `true` enables the option; a falsy value such as `0` or `false` leaves it off.

If a command-line argument conflicts with an environment variable, the command-line argument wins.

## Mode of Operation

Detection combines two inputs:

1. Environment variables that agent harnesses set in the commands they run.
2. Known harness identifiers in the process table, found by walking the parent chain of the current process.

A match in either input counts as detection.
By default, the environment is scanned first, and the process table only for the detectors that the environment did not identify.
Detection stops at the first harness that matches.
The generic `AGENT` and `AI_AGENT` indicators are tested only as a fallback, when no specific harness is detected.

### Environment variables

| Harness  | Variable              | Matching value        |
|----------|-----------------------|-----------------------|
| Antigravity | `ANTIGRAVITY_AGENT` | `1` |
| Antigravity | `ANTIGRAVITY_CONVERSATION_ID` | the conversation id |
| Antigravity | `ANTIGRAVITY_TRAJECTORY_ID` | the trajectory id |
| Claude Code | `AI_AGENT` | `claude-code`, optionally followed by a version suffix (as in `claude-code_2-1-332_agent`) |
| Claude Code | `CLAUDECODE` | `1` |
| Claude Code | `CLAUDE_CODE_ENTRYPOINT` | the entrypoint, such as `cli` |
| Claude Code | `CLAUDE_CODE_SESSION_ID` | the session id |
| Codex | `CODEX_SESSION_ID` | the session ID |
| Codex | `CODEX_THREAD_ID` | the thread ID |
| Gemini CLI | `GEMINI_CLI` | `1` |
| Gemini CLI | `GEMINI_CLI_NO_RELAUNCH` | any non-empty value |
| GitHub Copilot | `COPILOT_AGENT_SESSION_ID` | the session id |
| GitHub Copilot | `COPILOT_CLI`   | `1`                   |
| Goose    | `AGENT_SESSION_ID`    | the session id        |
| Goose    | `AGENT`               | `goose`               |
| Goose    | `GOOSE_TERMINAL`      | `1`                   |
| Grok Build (Cursor) | `AGENT_TRANSCRIPTS` | the transcript directory path |
| Grok Build (Cursor) | `CURSOR_AGENT` | the agent flag, typically `1` |
| Grok Build (Cursor) | `CURSOR_CONVERSATION_ID` | the conversation id |
| Grok Build (Cursor) | `CURSOR_REQUEST_ID` | the request id |
| OpenCode | `AI_AGENT`            | `opencode`            |
| OpenCode | `OPENCODE_SESSION_ID` | the session id        |
| OpenCode | `OPENCODE`            | `1`                   |
| Pi       | `AI_AGENT`            | `pi`                  |
| Pi       | `PI_CODING_AGENT`     | `true`                |
| Pi       | `PI_SESSION_FILE`     | the session file path |
| Pi       | `PI_SESSION_ID`       | the session id        |
| T3 Code | `T3CODE_CLI_PATH` | the path of the `t3` CLI |
| T3 Code | `T3CODE_DESKTOP_HOST_SCOPE` | the desktop host scope |
| any      | `AGENT`               | any non-empty value   |
| any      | `AI_AGENT`            | any non-empty value   |

The `Matching value` column describes what the value of a variable must be for the harness to match.
Matches can be for any non-empty value, case-insensitive string comparison, or a regular expression.

Variables that a user sets to *configure* a harness (like `GOOSE_PROVIDER` or `PI_OFFLINE`) are deliberately not used: they do not prove that a command runs inside a harness.

### Process table

The parent chain of the current process is walked and every process in it is checked for known harness identifiers:

| Harness  | Identifiers                                                                                                                               |
|----------|-------------------------------------------------------------------------------------------------------------------------------------------|
| Antigravity | process name `Antigravity` on macOS, executable name `antigravity` on Linux, or `language_server` invoked with `antigravity` in its command line |
| Claude Code | executable name `claude` or `.claude-wrapped`, or a command line running `claude-code/cli.js` |
| Codex | process name `codex` or `codex.exe` |
| Gemini CLI | executable name `gemini`, `gemini-cli`, or `.gemini-wrapped`, a command line containing `gemini-cli`, or a script named `gemini` run by a JS interpreter (`node`, `bun`, `deno`) |
| GitHub Copilot | executable name `copilot`, `copilot-agent-supervisor`, or `copilotd-sandbox`, or the Copilot CLI executable in a command line |
| Goose    | executable name `goose`                                                                                                                   |
| Grok Build (Cursor) | executable name `Cursor` / `cursor` / `Cursor.exe` (case-insensitive), `cursor-agent`, or a command line path containing `cursor-agent` (Node CLI wrapper on Windows) |
| OpenCode | executable name `opencode`, or a name starting with `opencode-`                                                                           |
| Pi       | executable name `pi`, a command line containing `pi-coding-agent`, or a script named `pi` run by a JS interpreter (`node`, `bun`, `deno`) |
| T3 Code | process name `T3 Code` or `T3 Code (Beta)` on macOS, executable name `t3code` on Linux (the desktop app, also an ancestor of its integrated terminal) |

Process identifiers can be regular expressions, which must fully match the process name, a command line token, or the basename of a command line token, with the case sensitivity given by their flags.
Only ancestors of the current process are considered, so a harness that runs elsewhere on the same host does not count.

The process table is read with [psutil](https://pypi.org/project/psutil/): the walk starts at the current process and follows `Process.parent()` up to the first ancestor that no longer exists or cannot be read.
Fields that cannot be read degrade to empty values instead of failing the whole read.

## Supported harnesses

| Name     | Repository                                                  | Reference docs                                                 |
|----------|-------------------------------------------------------------|----------------------------------------------------------------|
| Antigravity | [google-antigravity/antigravity-cli](https://github.com/google-antigravity/antigravity-cli) | [antigravity.google/docs](https://antigravity.google/docs) |
| Claude Code | [anthropics/claude-code](https://github.com/anthropics/claude-code) | [code.claude.com](https://code.claude.com/docs) |
| Codex | [openai/codex](https://github.com/openai/codex) | [Codex documentation](https://developers.openai.com/codex/) |
| Gemini CLI | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) |
| GitHub Copilot | [github/copilot-cli](https://github.com/github/copilot-cli) | [GitHub Copilot CLI docs](https://docs.github.com/en/copilot/concepts/agents/about-copilot-cli) |
| Goose    | [aaif-goose/goose](https://github.com/aaif-goose/goose)     | [goose-docs.ai](https://goose-docs.ai/)                        |
| Grok Build (Cursor) | [cursor.com](https://cursor.com) | [docs.grok.com](https://docs.grok.com/build/agents-window/agent/tools/terminal) |
| OpenCode | [anomalyco/opencode](https://github.com/anomalyco/opencode) | [opencode.ai](https://opencode.ai/docs) |
| Pi       | [earendil-works/pi](https://github.com/earendil-works/pi)   | [pi.dev](https://pi.dev/docs/latest)                           |
| T3 Code | [pingdotgg/t3code](https://github.com/pingdotgg/t3code) | [t3.codes](https://t3.codes) |

## Limitations

* Detection relies on markers that the harnesses document or ship today.
  A harness that removes its markers may go undetected.
* Generic markers such as `AGENT` can produce a false positive if a non-harness process sets them.

## A note on naming, and related projects

This was originally called `amiai`, being inspired by Jess Frazelle's [`amicontained`](https://github.com/genuinetools/amicontained), but then I found out that [`amiai`](https://pypi.org/project/amiai/) already existed on PyPI, so `isthisai` it is.

If your codebase is JavaScript/TypeScript/Node.js rather than Python, you may want to check out [`am-i-vibing`](https://github.com/ascorbic/am-i-vibing) instead.

## License

Copyright 2026 Florian Haas and contributors (see [CONTRIBUTORS.md](https://github.com/fghaas/isthisai/blob/main/CONTRIBUTORS.md))

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

<http://www.apache.org/licenses/LICENSE-2.0>

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
