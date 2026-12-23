# prove-it

English | [繁體中文](README.zh-TW.md)

A spec-driven AI development pipeline that takes a one-line request to a pull request with the evidence attached.

When an AI writes both the code and the tests, they share the same understanding of the request. Passing tests show that the two agree, not that either is right. prove-it requires a reproducible result behind every claim of correctness, so you can review intent and outcomes instead of reading code line by line.

> **Language:** the pipeline's prompts, reports, and detailed docs are currently in Traditional Chinese.

## How it works

| Stage | What happens | Who |
|---|---|---|
| Spec | Drafts the spec and looks for gaps. Two agents that cannot see the code interpret it independently to expose ambiguity | AI |
| **Approve** | You read a plain-language summary and settle any ambiguous points | **You** |
| Test | Writes tests from the spec, confirms they fail before implementation, then reviews and locks them | AI |
| Implement | Changes product code only. The spec and locked tests are off limits | AI |
| Verify | Runs scripted gates, then a smoke test, then AI review | Scripts and AI |
| Deliver | Pushes the feature branch and opens a PR with an evidence report | AI |
| **Merge** | You check the evidence and merge | **You** |

If a decision comes up along the way, the PR lists it for you.

### Guarding against false passes

| Risk | Safeguard |
|---|---|
| Tests that verify nothing | Tests must fail before implementation. Later, the code is deliberately broken to confirm the tests notice |
| Tests loosened until they pass | The spec and tests are locked and checked by hash. Changing them means going back through the process |
| Code and tests misread the spec the same way | Agents that cannot see the code interpret the spec independently |
| False alarms from AI review | Every finding needs an executable reproduction, or it is discarded |

AI review uses the most tokens, so it starts only after every scripted gate passes.

## Installation

Requires [Claude Code](https://claude.com/claude-code), Python 3 with PyYAML, and `gh` or `glab`.

```bash
git clone https://github.com/chiao-dev/prove-it.git
./prove-it/scripts/setup.sh
```

`setup.sh` checks the dependencies and installs the plugin. Restart Claude Code when it finishes.

## Getting started

Open Claude Code in your project and configure it once:

```
/prove-it:init
```

This asks for your test, lint, and smoke test commands and saves them to `specs/pipeline.yaml`. Then describe what you want:

```
/prove-it:run Add a dark mode toggle to the settings page
```

Templates are available for iOS and Android projects. Apply one before running `init`:

```bash
./prove-it/scripts/init-project.sh ios <project-path>
```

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
