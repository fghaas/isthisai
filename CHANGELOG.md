# Changelog

All notable changes to this project are documented in this file.

## Unreleased

- Add GitLab Duo harness detection.

## Version 0.5.0 (2026-12-20)

- Move the CLI into the `cli` extra.
  `pip install isthisai` now installs the library with `psutil` as its only dependency, and `pip install isthisai[cli]` adds the CLI with its `click` dependency.
  Without `click`, the `isthisai` commands report how to install the CLI and terminate with exit code 2.
- Add Antigravity harness detection.
- Add Grok Build (Cursor) harness detection.
- Add Codex harness detection.
- Add Gemini CLI harness detection.

## Version 0.4.0 (2026-12-13)

- Add T3 Code harness detection.
  T3 Code runs other agents, such as Claude Code or Codex; its detector reports the T3 Code harness, not the agent it runs.
- Stop supporting the env-only detection mode.
  Running `isthisai -m env`, or passing `modes=("env",)` to `detect()` or `is_this_ai()`, now raises an error.

## Version 0.3.0 (2026-12-13)

- Add GitHub Copilot harness detection.
- Add Claude Code harness detection.
- Make `AgentDetector` a concrete base class that implements `detect_environment()` over the detector's `variables` and `detect_process()` over its `process_patterns`.
  A detector now only declares its markers, and overrides a check method only when the defaults do not fit.
- Stop reading the `ISTHISAI_MODE` environment variable.
  `-m`/`--mode` is now settable only on the command line.

## Version 0.2.0 (2026-12-12)

- Drop the `--exclude` option (make it a little harder for an agent to disable its own detection).

## Version 0.1.0 (2026-12-12)

- Initial release of `isthisai`.
