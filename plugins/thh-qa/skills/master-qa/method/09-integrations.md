# 09 - Real integrations (in sandbox, never stubbed silently)

Stubs are fine for hunting. They are not proof that money moves or mail arrives. Paths that touch
money, email, generated files, or third-party calendars need at least one L4 run before a fix is
passed.

## Setup per integration (one-time, record in config)

| Integration | Sandbox | What L4 proves |
|---|---|---|
| Email | local SMTP sink (e.g. Mailpit/MailHog) or provider sandbox | sent once, right recipient, renders, links work, language right |
| Payments | gateway test mode + test webhook secret; replay webhooks | one charge, one grant, refund amounts + currency, failure path |
| PDF / DOCX | the real render engine installed locally | file opens, fonts (incl. non-Latin), images/logos, empty-data case |
| File storage | a test bucket or local emulator (e.g. MinIO) | upload, preview, download, permissions, missing file |
| Calendar / video | test accounts on the provider | event created once, timezone right, cancel/reschedule propagate |
| Enrichment / sourcing / LLM | real with a spend cap, or recorded responses | right request shape, error/limit handling, cost per action |
| Queues / workers / cron | run the real worker process | job runs once, retries, dead-letter, idempotent |

## What the provider already does (check before filing)

| Provider | Handles natively - check before calling our code wrong |
|---|---|
| WhatsApp / Meta | user opt-out / block, template category + approval, 24 h service window, quality rating, webhook retries |
| SES | bounce + complaint suppression list, sandbox recipient limits |
| Razorpay | webhook retries, payment idempotency, refund status |
| Google Calendar | attendee invites, timezone display, cancellation notices |
| AiRA | candidate consent switch, per-kind push mute, duplicate-push guard |

Our own UI copy (e.g. "Reply STOP...") is not an oracle for provider behaviour. A test with the
provider stubbed proves only **our code**: label such a finding "our code: confirmed; provider:
unverified" until the provider side is checked.

## Rules

- If an integration cannot be reached, the finding is **UNVERIFIED (integration blocked)**, and the
  run report says which path is unproven. Never write "works" for a stubbed path.
- Test the **failure** path too: gateway decline, webhook arriving twice or late or out of order,
  bounce, render failure, storage 403, provider rate limit. The user must see a truthful message.
- Check the record of the side effect matches reality: "sent"/"paid"/"booked" is stored only after
  the provider confirmed (pattern 18).
- Watch for local-only failures (missing engine, 403 on a bucket you have no creds for). Mark them
  as environment, not product, unless prod config shares the cause.
