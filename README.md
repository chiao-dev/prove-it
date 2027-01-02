# prove-it

English | [繁體中文](README.zh-TW.md)

A spec-driven AI development pipeline that takes a one-line request to a pull request with the evidence attached.

When an AI writes both the code and the tests, they share the same understanding of the request. Passing tests show that the two agree, not that either is right. prove-it requires a reproducible result behind every claim of correctness, so you can review intent and outcomes instead of reading code line by line.

> **Language:** the pipeline's prompts, reports, and detailed docs are currently in Traditional Chinese.

## How it works

| Stage | What happens | Who |
|---|---|---|
| Spec | Drafts the spec and looks for gaps and ambiguity | AI |
| **Approve** | You read a plain-language summary and settle any ambiguous points | **You** |
| Test | Writes tests from the spec before implementation, then reviews and locks them | AI |
| Implement | Changes product code only. The spec and locked tests are off limits | AI |
| Verify | Runs scripted gates, then a smoke test, then AI review | Scripts and AI |
| Deliver | Pushes the feature branch and opens a PR with an evidence report | AI |
| PR review | A fresh agent that is given only the diff and the spec reviews the PR and posts a comment. Its claims are not reproduced and never block the merge | AI |
| **Merge** | You check the evidence and merge | **You** |

Questions the spec does not cover are listed on the PR in two groups:

- **Needs your decision** (需要你決定): touches a high-risk area. Work waits for your answer
- **Merging means you agree** (合併即代表同意): everything else is accepted by default and does not block the pipeline. Read these before you merge

### Checks scale with risk

Low-risk work such as ordinary screens, lists, and settings takes a lighter path. The full set of checks runs when a change involves permissions, personal data, payments, irreversible data operations, security, or core entry points. When the risk is unclear, it is treated as high.

### Guarding against false passes

| Risk | Safeguard | Applies to |
|---|---|---|
| Tests that verify nothing | Each test's failure before implementation is recorded and checked | High risk |
| | When review suspects a gap in the tests, the code is deliberately broken to confirm the tests notice | All |
| Tests loosened until they pass | The spec and tests are locked and checked by hash. Changing them means going back through the process | All |
| Code and tests misread the spec the same way | Agents that cannot see the code interpret the spec independently | High risk |
| False alarms from AI review | Every finding needs an executable reproduction, or it is discarded | All |

Checks that did not run are marked as such in the evidence report. They are never shown as passed.

AI review uses the most tokens, so it starts only after every scripted gate passes.

## Installation

Requirements:

- [Claude Code](https://claude.com/claude-code)
- git, Node.js, and Python 3 with PyYAML
- `gh` or `glab`
- The `eli5` skill, used to produce the plain-language spec summary

```bash
git clone https://github.com/chiao-dev/prove-it.git
./prove-it/scripts/setup.sh
```

`setup.sh` installs the plugin and offers to install anything that is missing. Restart Claude Code when it finishes.

## Getting started

Steps 1 and 2 are needed once per project.

**1. Prepare the project files**

```bash
cp -n ./prove-it/templates/project-AGENTS.md.template <project-path>/AGENTS.md
./prove-it/scripts/init-project.sh ios <project-path>    # or android
```

`AGENTS.md` describes your project's architecture and rules, so fill it in to match. `init-project.sh` creates two skills, `test-writer` and `rd-implementer`, that tell the AI how to write tests and code for your stack. Other stacks have no template yet, so you need to create these two skills yourself in `.claude/skills/`.

**2. Configure the commands**

Open Claude Code in your project and run:

```
/prove-it:init
```

This asks for your test, lint, and smoke test commands and saves them to `specs/pipeline.yaml`.

**3. Describe what you want**

```
/prove-it:run Add a dark mode toggle to the settings page
```

> **Supported test frameworks:** the high-risk path has to parse test output, and currently supports only Swift Testing and Vitest. With any other framework, including the Android template, high-risk work stops at the test stage.

## Commands

| Command | Purpose |
|---|---|
| `/prove-it:run <request>` | Run the full pipeline |
| `/prove-it:init` | Configure a project |
| `/prove-it:spec` | Write the spec only |
| `/prove-it:test` | Write tests from an approved spec |
| `/prove-it:implement` | Implement against locked tests |
| `/prove-it:verify` | Run the gates, smoke test, and review |
| `/prove-it:dashboard` | Generate the evidence report |
| `/prove-it:runs` | Show all features in progress |
| `/prove-it:escape <description>` | Record a bug found after release and trace which gate missed it |

## Documentation

These documents are in Traditional Chinese.

- [Pipeline reference](skills/workflow-orchestrator/SKILL.md): the full rules for each stage
- [Measurement and tuning](docs/measurement.md): gate hit rates, token cost, and model settings
- [Development guide](docs/development.md): project structure, tests, and releases

## License

[MIT](LICENSE)
