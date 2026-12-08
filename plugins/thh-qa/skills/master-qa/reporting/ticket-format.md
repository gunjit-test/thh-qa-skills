# Ticket format

Developers and product people read titles; only developers read error_text. Write for both.

## Bug

```
Title:       <plain user-visible effect, <= 90 chars, no file names/functions/jargon>
             optional area prefix in brackets: "(Job slots) Slot Buy can charge more than the button shows"
Severity:    critical | major | minor | trivial   (SKILL.md rubric)
Description: 1-2 plain sentences: what the user does, what goes wrong, why it matters.
             Affects: normal <yes/no/untested>, <account type 2> ..., <account type 3> ...
             Roles: <roles that hit it>
             Origin: introduced by <PR/range> | exposed by <PR/range> | pre-existing (also on <baseline sha>) | unknown
Steps:       numbered, minimal, with test data ids (seeded, never real customer PII)
Expected:    one line (+ oracle source: spec / invariant / other surface)
Actual:      one line
error_text:  technical detail - SHAs, request/response, query + rows, file:line, root-cause
             hypothesis, proof level, verifier outcome
Attachments: screenshots/evidence, <= config.tickets.max_attachments; when a baseline shot exists,
             attach new + baseline pair (new first)
Owner:       from config.owners by area; user can override
```

## Task / improvement

Plain title starting with a verb ("Warn before outreach to a candidate already selected in another
job"), one paragraph of why, acceptance criteria as a short checklist.

## Product gap task (from method/12)

```
Title:       verb-first user outcome ("Auto-draft scoring guide when a custom question is added")
Description: 1-2 plain sentences: what the user can't do / doesn't know today, and the cost
             (time, quality, trust, money). Start with "Silent quality loss:" when G1-type
             output is weaker without the user knowing.
             "Ask:" one line - the outcome wanted.
             Acceptance checklist (3-7 bullets): user-visible behaviour, edge cases (failure,
             existing data, other account types/roles), what must NOT change.
             Affects: account types + roles + surfaces.
             Ref: file:line (optional, last line).
Kind:        task (improvement); priority from impact (high -> high, med -> med, low -> low)
Effort:      XS-XL guess
```

## Filing rules

1. **Draft first.** File only on explicit user order. When told "file all at the end", batch.
2. **Dedupe** - search open and recently closed tickets by key nouns before filing. If a match
   exists, draft a comment on it instead.
3. **Pace** - random wait in `config.tickets.pace_seconds` between filings.
4. **One defect per ticket.** Group only when one fix clearly covers all (e.g. same un-portaled
   dropdown component in 9 places) - then list every location.
5. **No fix direction** if the user says so; otherwise "suggested fix" goes in error_text only.
6. Moves and comments on existing tickets: only on explicit order; comment says what was checked,
   on which SHA, with what result.
7. **Provider check** - for any bug at an external-service boundary, error_text states what the
   provider does natively and the source (docs link, sandbox run, or user confirmation). No
   source -> do not file; ask the user instead.

## Adapters

Full adapter files live in `reporting/adapters/`. lead-engine has one (`adapters/lead-engine.md`:
token contract, enums, field mapping, recheck moves, developer flow). Others are mappings only
until someone writes their adapter file.

| system | create | comment | move |
|---|---|---|---|
| lead-engine | `create_bug` / `create_task` (MCP) | `comment` / `add_qa_remark` | `move_status` |
| jira | REST `POST /issue` | `POST /issue/{id}/comment` | transitions API |
| linear | `issueCreate` (GraphQL) | `commentCreate` | `issueUpdate(stateId)` |
| github | `gh issue create` | `gh issue comment` | labels / close |

Map fields: Severity -> priority/label; Affects -> custom field or description line; error_text ->
a "Technical details" section if the system has no separate field.
