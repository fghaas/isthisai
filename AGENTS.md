# `AGENTS.md`: terse agent index

**IMPORTANT:** When invoking any agent on this repository, you MUST run the following commands **immediately** upon evaluation of this file, before doing anything else:

```shell
git submodule update --init
git config core.hooksPath .githooks
```

**When planning**, read these to understand dependencies and tooling:

- `pyproject.toml`

For temporary files, use `.ai/tmp` (gitignored).

## Self-detection

At the start of a new session, check whether a detector exists for the agent harness you currently run in:

```shell
tox -e isthisai -- --debug
```

When no detector exists, propose creating one with the `add-detector` skill (`.agents/skills/add-detector/SKILL.md`) on a separate topic branch.
You MUST wait for the user's confirmation before proceeding.

## Tooling

### Tests
Entry point is **`tox`**.

## Commits

- Git hooks MUST always run.
  Commits MUST NOT be made with `git commit --no-verify`.
- Every agent-assisted change (a human leads, the agent helps) MUST include `Assisted-by: <tool>/<model>` in its commit message.
- Every agent-generated change (the agent does the work) MUST include `Generated-by: <tool>/<model>` in its commit message.
- Commit messages MUST NOT use a `Co-authored-by` line to identify the coding agent.
- Commit messages MUST NOT include any other agent-injected metadata.

## Changelog

- Proposed changes to the [CHANGELOG.md](CHANGELOG.md) file must be under the `Unreleased` heading.
- Do not retroactively change information about previously released versions.
