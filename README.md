# thh-qa-skills

Claude Code plugin marketplace for TheHireHub QA. Contains one plugin, `thh-qa`, with the
`master-qa` skill. Use it to test the feature you are building on your local stack before you
push.

## Install (once)

In Claude Code:

```
/plugin marketplace add gunjit-test/thh-qa-skills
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

1. **Repo access.** Ask QA to add your GitHub account as a collaborator on
   `gunjit-test/thh-qa-skills`. Git on your machine must be signed in to GitHub (Git Credential
   Manager, `gh auth login`, or SSH).
2. **Local THH stack.** Backend and frontend running on your machine, on **your own local DB**.
   Never a shared, stage or prod DB: the skill seeds test rows (prefixed `qa<MMDD>-`) and cleans up
   after.
3. **Outbound turned off in the backend `.env`.** Email goes to a sink (Mailpit, or SMTP/SES keys
   unset), Telegram/Slack/WhatsApp tokens unset, payment keys in test mode. Preflight refuses to run
   runtime tests otherwise, so no real customer gets an email from your test.
4. **Python 3 packages** for the helper scripts:
   ```
   pip install pyyaml requests pymysql pyjwt psutil
   ```
5. **Browser automation, for UI checks:** BrowserSkill (`bsk` CLI + Chrome extension + its
   `browser-skill` Claude skill). Install with the
   [BrowserSkill guide](https://github.com/Tencent/BrowserSkill/blob/main/AGENT_INSTALL.md), then
   run `bsk doctor`. Without it, UI checks cannot run.
6. **Optional:** lead-engine MCP, only if QA asks you to file tickets.

## First run: set up your config

Your config lives **outside the plugin**, at `~/.claude/thh-qa/project.yaml`, so plugin updates never
wipe it. On first run the skill copies `config/project.example.yaml` there and asks you to fill it in.
Set your own:

- absolute repo paths, local ports, local DB name
- `evidence_dir` (absolute, outside the product repos)
- `outbound`: email must be `stub` or `mailpit`, payments `test_mode`, messaging `off`.
  Preflight refuses runtime tests if anything is `live`.
- leave `skill_repo` empty (QA maintainers only)

Scripts take the same file: `python preflight.py --config ~/.claude/thh-qa/project.yaml --env local`.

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

When the skill confirms a bug its risk lens did not predict, it learns a new lens row. Where that
edit goes depends on your config:

- **Developers (`skill_repo` empty):** the skill does not touch its own files (they live in the
  plugin cache and are overwritten on update). It appends the proposed edit to
  `~/.claude/thh-qa/learned.md`. Send that file to QA now and then.
- **QA maintainer (`skill_repo` set to your clone of this repo):** the skill edits the clone and leaves
  the change uncommitted. Review with `git diff`, commit, push.

## Repo layout

```
.claude-plugin/marketplace.json        marketplace listing
plugins/thh-qa/.claude-plugin/plugin.json
plugins/thh-qa/skills/master-qa/       the skill (SKILL.md, method/, modes/, scripts/, ...)
```

## Maintaining (QA)

1. Clone this repo and set `skill_repo` in your `~/.claude/thh-qa/project.yaml` to the clone path.
2. Install the plugin like everyone else and remove any loose `~/.claude/skills/master-qa` copy.
3. Edit files in the clone (by hand, or let auto-learn do it), review `git diff`, bump `version` in
   `plugins/thh-qa/.claude-plugin/plugin.json`, commit, push.
4. Everyone runs `/plugin marketplace update thh-qa-skills` and restarts Claude Code.

To try an edit before pushing, add the clone as a second marketplace
(`/plugin marketplace add <path-to-clone>`), update it, and restart.
