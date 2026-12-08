# Adapter: lead-engine (THH Ops Deck, `lead-engine` MCP) - was /lead-engine-ops

Requires the `lead-engine` MCP server connected. Load the tools you need in one ToolSearch call.

## Token contract (do not violate)

1. **List before detail.** `list_my_tickets` / `list_tickets` are thin (one line per card). Call
   `get_ticket(id)` only for cards you actually work. Never `get_ticket` a whole list.
2. **Trust the structure.** Cards come back as Problem / Steps / Expected / Actual. Act on the slots;
   do not re-summarise a well-formed card back to the user.
3. Output is already compact (labels, empty fields dropped). Pass it through; don't inflate it.
4. `list_tickets` caps results (~500). For older history, filter by status, query, or id range.

## Enums

- **kind:** task · bug · feature_request · idea · incident · tech_debt · spike · improvement
- **status:** todo · in_progress · dev_pushed · dev_qa_passed · prod_pushed · prod_qa_passed · done
- **priority** (tasks): low · med · high · urgent
- **severity** (bugs): trivial · minor · major · critical
- **effort:** XS · S · M · L · XL

## Filing a bug - one `create_bug` call

Map from reporting/ticket-format.md:

| ticket-format | create_bug field |
|---|---|
| Title (plain; optional **area** prefix like "(Job slots)") | `title` - environment goes in `environment`, NOT in the title |
| Description incl. Affects + Roles lines | `problem` (1-2 plain sentences + Affects line) |
| Steps | `steps` - list, numbered, one action each |
| Expected / Actual | `expected` / `actual` |
| Severity | `severity` (always set) |
| Env | `environment`: dev / staging / prod (always set) |
| error_text | `error_text` - SHAs, requests, queries, file:line, proof level, verifier result |
| Owner | `assignee_ids` - resolve with `list_users` (cache for the session); default from config.owners |
| Attachments | `upload_screenshot(<local path>)` first, then pass the URLs in `attachment_urls` (max config.tickets.max_attachments) |

Tasks -> `create_task` (title, description, priority, effort).

If the user's report is vague, ask ONLY for the missing slot(s).

## Dedup before filing

`list_tickets(q="<key nouns>")` across open statuses plus recent `dev_qa_passed`. A match -> draft a
`comment` on it instead of a new ticket.

## Recheck moves (modes/recheck.md buckets)

| Bucket | Action (only on explicit user order) |
|---|---|
| B1 fixed on dev/staging | `move_status(id, "dev_qa_passed")`; on prod -> `"prod_qa_passed"`; closed -> `"done"` |
| B2 needs UI/env | no move; optional `comment` naming the blocker |
| B3 partial / B4 not fixed | per config.tickets.reject_style: `add_qa_remark` (auto-@mentions assignee + creator and kicks back to the matching *_pushed stage) **or** `comment` + `move_status(id, "todo")` |

Every comment states: what was checked, SHA, account types covered, result, evidence.

## Developer use (picking up assigned tickets)

1. `list_my_tickets(statuses=["todo","in_progress"])` -> pick one.
2. `get_ticket(id)` -> work from the slots + error_text. Fetch screenshots with `get_attachment(url)`
   then Read the returned path - only when the visual matters.
3. `move_status(id, "in_progress")` -> after deploy `move_status(id, "dev_pushed")`.
4. Questions for QA -> `comment(id, body, mention_ids=[<qa id>])`.

## People

`list_users` -> `id  name  (role)`. `list_tickets(creator_ids=[15])` = the QA lead's tickets.
