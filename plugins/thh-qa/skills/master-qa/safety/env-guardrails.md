# Environment guardrails

Real incidents this file exists to prevent: live chat-bot posts from a local run, queued emails to
real staff, a real OTP sent, a real customer's invites touched, 20 non-test sessions altered on a
shared DB, an accidental paid sourcing run, a tester's own account used as a test user.

## Preflight checklist (run before any runtime step; record results in plan.md)

| # | Check | How | Fail action |
|---|---|---|---|
| P1 | Commit SHAs recorded for every repo under test | `git rev-parse HEAD` per repo | stop |
| P2 | Target env mode is `full` for writes | config `envs.<env>.mode` | reads only / stop |
| P3 | Read-only envs enforced at the connection | `SET SESSION TRANSACTION READ ONLY` (or replica user); HTTP GET only | stop |
| P4 | Outbound email not live | config + env vars (SES/SMTP keys unset or pointed at a sink like Mailpit) | refuse runtime |
| P5 | Payments in test mode | gateway keys are test keys; webhook secret is a test secret | refuse money flows |
| P6 | Messaging off (Telegram/Slack/SMS/WhatsApp) | tokens unset or stubbed | refuse runtime |
| P7 | Analytics blocked by exact host | do not block by substring - it breaks unrelated assets | warn |
| P8 | Paid third-party calls known | LLM, enrichment, sourcing APIs: estimate count x cost; ask if > a few dollars | ask user |
| P9 | Forbidden ids loaded | config `forbidden` | stop if empty and project has real users |
| P10 | Seed prefix set for this run/agent | `<seed_prefix><agent>-` | stop |
| P11 | DB timezone known | `SELECT @@session.time_zone` (or equivalent) | note in plan; see 07 timezone |
| P12 | Browser profile isolated | dedicated profile per agent; not the user's daily profile | stop for UI steps |
| P13 | Background workers state known | are email/queue/cron workers running? which ones? | note; affects what can be proven |
| P14 | Resource headroom | free RAM/disk; FE dev servers are memory-hungry | reduce parallel agents |

## During the run

- Every row you create starts with the seed prefix. Every user you create uses a sink email domain.
- Never run "bulk" or "source more" style actions that spend real credits unless the case needs it
  and the user approved the spend.
- If you notice an outbound side effect actually fired (an email, a post, a charge), stop, tell the
  user exactly what went out and to whom, and do not continue until they say so.
- Never share a port, scratch DB, or browser profile between two agents or with the user's own
  running app. If the user's app is running on the default port, use another one and do not stop it.

## Cleanup (part of the exit gate)

- Delete or archive every seeded row by prefix; list counts deleted per table in run-report.md.
- Revoke every minted test session (`config.auth.cleanup`).
- No config or `.env` file is changed during a run (hard rule 3). If one was changed anyway, report
  it as a rule breach in run-report.md and restore the original value.
- Stop servers you started; leave the user's own processes alone.
- If cleanup is impossible (shared env), list the leftover rows in run-report.md.
