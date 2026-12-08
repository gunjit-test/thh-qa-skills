# thh-qa-skills

Claude Code plugin marketplace for TheHireHub QA. Contains one plugin, `thh-qa`, with the
`master-qa` skill. Use it to test the feature you are building on your local stack before you
push.

## Install (once)

In Claude Code:

```
/plugin marketplace add thehirehub/thh-qa-skills
/plugin install thh-qa@thh-qa-skills
```

Get updates:

```
/plugin marketplace update thh-qa-skills
```

Run it:

```
/thh-qa:master-qa <mode> <target>
```

## Prerequisites

- Claude Code with access to this private repo (GitHub auth via `gh auth login` or SSH).
- Local THH backend and frontend running, pointed at a **local** QA database.
- Python 3 for the helper scripts: `pip install -r plugins/thh-qa/skills/master-qa/scripts/requirements.txt`.
- `bsk` CLI + browser extension, for UI checks (see `method/11-browser.md`).
- Optional: lead-engine MCP, only if you will file tickets.

## First run: set up your config

The skill reads `config/project.yaml` and stops if it is missing. On first run it copies
`config/project.example.yaml` and asks you to fill it in. Set your own:

- repo paths, local ports, local DB name
- `evidence_dir` (keep it outside the product repos)
- `outbound`: email must be `stub` or `mailpit`, payments `test_mode`, messaging `off`.
  Preflight refuses runtime tests if anything is `live`.

Your `project.yaml` lives inside the installed plugin folder and is per machine. It is never
committed here. Back it up: a plugin reinstall can remove it.

## How developers should use it

Start small, on your own branch:

| Goal | Command |
|---|---|
| Test cases for my change | `/thh-qa:master-qa plan <PR# or "describe the change">` |
| Test my feature end to end on local | `/thh-qa:master-qa feature <feature or spec>` |
| Check product gaps / UX holes in my feature | `/thh-qa:master-qa gaps <feature>` |
| Check my fix for a ticket really works | `/thh-qa:master-qa recheck <ticket#>` |

Other modes (`pull`, `release`, `claim`, `file`, `postmortem`) are mainly for QA.

## Rules

- **Local only.** Stage is read-only, prod is forbidden. The skill enforces this from config.
- **It does not file tickets unless you ask.** Fix your own findings before you push. Only file
  if QA asks you to.
- Findings come with a proof level (L0 code-read to L4 real end to end). Only L2+ counts as a bug.
- Never use real customer or staff accounts. `forbidden` ids in config are refused by the scripts.

## Auto-learn edits

The skill adds new risk-lens rows when it confirms a bug its lens missed. On your machine those
edits land in the installed plugin copy and are **lost on the next update**. If the skill learns
something useful, send it to QA so it is added here for everyone.

## Repo layout

```
.claude-plugin/marketplace.json        marketplace listing
plugins/thh-qa/.claude-plugin/plugin.json
plugins/thh-qa/skills/master-qa/       the skill (SKILL.md, method/, modes/, scripts/, ...)
```

## Contributing

QA owns this repo. Change the skill here, bump `version` in `plugin.json`, open a PR.
