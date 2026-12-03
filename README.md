# aep-starter

A template for projects built with coding agents (Claude Code), where the rules that must not be broken are enforced by code instead of by the prompt. It was extracted from a personal project that uses the same setup; nothing in it is specific to that project.

## Why this exists

An agent follows an instruction with some probability, and that probability drops as the context grows, as the task gets longer, or when a shortcut makes a test pass. A rule such as "never commit to `main`" written in a prompt is therefore a request, while the same rule written as a script that runs before the Git command and refuses it is a property of the environment that can be tested like any other code. This template keeps in the prompt (`AGENTS.md`) what only a model can judge, such as naming or design, and moves what can be decided mechanically into hooks, tests and CI:

- Git: no commits or pushes to `main`, no branches started from another branch, no `reset --hard`, no forced `clean`.
- Process: no code under `src/` until a constitution and one complete feature spec exist.
- Code quality: every edited Python file is linted and type-checked right after the edit, and rejected if it contains `# noqa`, `# type: ignore`, `sleep()`, or more than 5% comments.
- Completion: the agent cannot stop with uncommitted changes while tests fail.

## Architecture overview

```mermaid
flowchart LR
    I[Issue] --> S[Spec<br/>plan, requirements,<br/>validation]
    S --> G1{{Human gate<br/>approve spec}}
    G1 --> C["Implementation<br/>(fresh context)"]
    C --> R["Reviewers + CI<br/>security-reviewer<br/>pattern-reviewer<br/>CodeRabbit<br/>ruff, mypy, pytest"]
    R --> G2{{Human gate<br/>review and merge}}

    H["Hooks (PreToolUse, PostToolUse, Stop)<br/>guard-git, enforce-sdd,<br/>post_edit_quality, stop_tests"] -. block or reject .-> C
```

| Stage | Mechanism | Enforced by |
|---|---|---|
| Spec | `sdd-feature` skill interviews the user, writes three files, stops | skill instructions, `enforce-sdd.py` blocks `src/` until the files exist |
| Implementation | Agent works from the spec after `/clear` | `guard-git.py`, `post_edit_quality.py`, `stop_tests.py` |
| Review | Two read-only subagents before the PR, CodeRabbit on the PR, CI on both Ubuntu and Windows | `.claude/agents/`, `.coderabbit.yaml`, `.github/workflows/ci.yml` |
| Merge | A person reads the PR and merges | the agent is never asked to merge |

## Key design and implementation choices

**The spec is three files.** `plan.md` says how and may change during the work, `requirements.md` lists numbered, testable behaviors (`R1`, `R2`, ...), and `validation.md` names the check that proves each one, in the same order. Keeping them apart lets a reviewer, human or model, test the one-to-one mapping mechanically (a requirement without a check, or code without a requirement, is a finding), and lets the implementation start from the files alone after `/clear`, without the conversation that produced them.

**Hooks are Python scripts on `PreToolUse`.** A `PreToolUse` hook runs before the tool, and exit code 2 blocks the call and sends the message back to the model, which is the only point where a rule can be enforced instead of reported. Python with the standard library gives the same behavior on Windows and POSIX, and keeps the hooks testable: the suite exercises them against throwaway Git repositories, including quoting, chained commands, nested shells, aliases and PowerShell syntax. A small launcher (`run-hook.sh`) picks `.venv/Scripts/python.exe` or `.venv/bin/python`, falling back to the main checkout's `.venv` inside a linked worktree.

**Reviewers are read-only subagents, and CodeRabbit is a second opinion.** `security-reviewer` and `pattern-reviewer` have no `Edit` or `Write` tool, review only the diff against `main`, and report only findings with a concrete failure scenario, so that a long list of style remarks does not hide the one that blocks the PR. CodeRabbit reads the same `AGENTS.md` and spec files with a different model and configuration, and requests changes on the PR itself.

**Human gates.** A person approves the spec before any code exists, and a person merges. A command the guard blocks is handed to the user to run, not worked around. Tests may not be skipped or deleted to get green, and the same mistake made twice is turned into a ruff rule, a mypy setting, a test or a hook instead of another line of prose, unless no check can judge it.

**Limits.**

- The Git guard reads command text. It stops mistakes, not evasion: a script file that runs Git, a command built through a variable, or a heredoc fed to a shell are not seen. `TESTS.md` lists these cases.
- `enforce-sdd.py` covers `Edit` and `Write` only, and checks that the spec files exist, not that anyone approved them.
- The reviewers cannot edit files, but they do have `Bash`, so "read-only" rests on their instructions and tool list, not on a sandbox.
- The hooks target Claude Code. Other agents can reuse the tests, the CI and the spec structure, not the hook wiring.
- Nothing here measures how many defects the setup prevents; what is tested is that each rule is enforced.
- Branch protection (required CI, required review) and the CodeRabbit app are repository settings and are not created by the template.

## Repository structure

```
AGENTS.md                      rules for the agent (fill in the TODO markers)
CLAUDE.md                      imports AGENTS.md
.claude/
  settings.json                hook registration
  hooks/                       guard-git, enforce-sdd, post_edit_quality, stop_tests,
                               check-worktree-base, run-hook.sh (launcher)
  agents/                      security-reviewer, pattern-reviewer
  skills/                      sdd-feature, sdd-changelog
specs/                         mission, tech-stack, roadmap, features/<name>/, templates/
docs/adr/                      architecture decision records
tests/                         tests of the hooks and of the test map
TESTS.md                       map from properties to tests, checked by scripts/check_tests_map.py
.github/                       pull request template, CI workflow
.coderabbit.yaml               review configuration
src/app/                       placeholder package
```

## Quickstart

1. Click **Use this template** on GitHub and clone the new repository.
2. Create the environment and check that the hooks' own tests pass:
   ```
   python -m venv .venv
   .venv/Scripts/activate        # Windows; on Linux and macOS: source .venv/bin/activate
   pip install pytest ruff mypy
   pytest -x -q
   ```
3. Replace the `TODO` markers in `AGENTS.md` and fill `specs/mission.md`, `specs/tech-stack.md` and `specs/roadmap.md`. Rename `src/app` and update `packages` under `[tool.mypy]` in `pyproject.toml`.
4. Start Claude Code in the repository, create a branch, run `/sdd-feature`, approve the three spec files, run `/clear`, and let the agent implement against `validation.md`. Before the first PR, install the CodeRabbit app and require the CI check in branch protection.

## License

MIT
