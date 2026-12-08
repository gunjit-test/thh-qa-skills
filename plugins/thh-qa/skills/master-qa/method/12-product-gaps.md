# 12 - Product-gap pass (enhancements, not bugs)

A **bug** breaks a promise: spec, ticket, the screen's own words, or obvious intent.
A **product gap** keeps every promise but still costs the user time, quality, trust, or money:
the flow works as built, and the build is the problem.

The bug hunt (02-06) is designed to throw gaps away ("intended behaviour" in 06 #4). This pass
catches them on purpose and keeps them in their own list, so they never inflate the bug count and
never get lost.

## Bug or gap? (decide first)

| Situation | Class |
|---|---|
| Contradicts spec / ticket / UI copy / obvious intent | bug (02-06) |
| Works as built, but the user silently gets a **wrong or weaker result they will act on** (score, match, report, charge) | bug, usually **major** - silent wrong result rule. File it as a bug, mention the gap angle in error_text |
| Works as built; user loses time, makes extra clicks, has no recovery, cannot see why, or misses a better outcome | **gap** (this file) |
| Deliberate product decision already recorded (ticket, memory, code comment, PRD) | not a gap - list under "Refuted" with the source |
| Only true on seeded / impossible state | not a gap (06 #3) |

Borderline cases (e.g. #1815: empty scoring guide scored against generic text) -> file as a task
but say "silent quality loss" in the first line so product can upgrade it to a bug.

## Gap catalog

Run every row against each screen / flow in scope. Mark **fires / quiet (why)** in plan.md, the
same way as 02. Rows G1-G20 are stable; add new rows at the end, never renumber.

| # | Pattern | Ask | Fires when | THH example |
|---|---|---|---|---|
| G1 | **Silent default / empty fallback** | When the user leaves a field empty, what fills it? Would they choose that if they saw it? | Any optional field consumed downstream (scoring, matching, email, report, pricing) with a generic default; `or "..."` / `?? default` / hardcoded type in code. | #1815 custom AI interview question: empty scoring guide -> generic rubric; type hardcoded "behavioral". |
| G2 | **Automation parity** | The system auto-fills / AI-drafts X in one place - is the same X manual in a sibling place? | AI-generated vs user-added rows in the same list; create-by-AI vs create-by-hand; one account type gets the helper, another not. | AI questions get a rubric, custom ones do not (#1815). |
| G3 | **No recovery after failure** | After a network drop, timeout, provider failure, or user mistake - can the user (or recruiter) redo, retry, resume, or re-request without support? | Completed/terminal states with damaged output; one-shot links; "resend only when expired"; background jobs that fail with no retry button. | AI interview completed with broken video: no retake, Resend only for expired links. |
| G4 | **Failure invisible** | When something fails or degrades, does the screen say so - or look normal? | Partial output (gaps in a recording, missing answers, skipped emails, unscored rows) rendered like a full one; toast-only errors that vanish; worker failures with no UI trace. | |
| G5 | **Dead end / no next action** | At the end of this screen or state, what can the user do next? Is the obvious next step one click away? | Empty results with no suggestion; terminal states (rejected, expired, completed, closed) with no action; error pages with no way back. | |
| G6 | **Repetitive manual work** | Does the user repeat the same action N times? Is there bulk, template, copy-from, or remember-last? | Per-row actions on lists that grow (candidates, questions, slots, emails); the same form filled per job; settings re-entered per client. | |
| G7 | **Cross-surface inconsistency** | Does the same entity / action behave or look different on another surface, role, or account type, with no reason? | Same data on job page vs person page vs kanban vs report vs MCP; normal vs RPO Mini vs RPO Full; recruiter vs HM vs panelist. | LinkedIn button shown for Passive only, not for applied candidates (#1798). |
| G8 | **Captured but never used** | Is data collected (form, event log, AI output, proctoring) that no screen, report, or decision ever shows? | Columns / JSON keys written but never read by FE or reports; analytics events with no dashboard. | Event log unused; interview notes hidden from reports (Reports PM audit 12-03). |
| G9 | **Buried or hard to find** | Is important information or a key action hidden in a sub-tab, menu, tooltip, or below the fold? | Risk signals, AI warnings, or primary CTAs not on the first view; info only in the PDF and not in the app (or the reverse). | Weak communication result only in a sub-tab (#1806). |
| G10 | **Unclear copy / meaning** | Would a recruiter understand this label, icon, state, or number without asking? | Icons without labels (✕/✓ with two meanings), internal terms, scores without scale or reason, two names for one thing. | Keywords ✕ meaning "not found" confused with "removed" (#1747); Match vs Summary report naming (#1759). |
| G11 | **AI decision not explained** | When AI scores, rejects, ranks, or drafts - can the user see why, and correct it? | Scores without reasons or evidence; AI-filled fields with no "AI drafted" tag; no way to give feedback or override. | |
| G12 | **No undo / weak safety on destructive or costly actions** | Can a delete, reject, send, publish, or spend be undone or previewed? Does the confirm say what will happen? | One-click irreversible actions; bulk actions without preview; confirms with generic copy. | |
| G13 | **Cost / credit surprise** | Does the user know the credit / money cost before acting, and what they got after? | Credit-spending actions (sourcing, AI interview, enrichment, slots) without a cost line or balance check; no receipt or history. | Resend may use another AI interview credit - said only in the dialog. |
| G14 | **Stale work, no nudge** | Do items sit forever without a reminder, SLA, or escalation? | Pending approvals, unanswered feedback, unscheduled candidates, drafts, invites never opened; no "overdue" state. | |
| G15 | **Missing lifecycle step** | Can the user create it but not edit, duplicate, archive, export, reassign, or delete it (or the reverse)? | CRUD gaps per entity; no export of a list the user clearly needs elsewhere; no transfer when the owner leaves. | |
| G16 | **Empty / first-run state** | What does a new account, new job, or zero-data screen show? Does it teach the next step? | Blank tables, zero charts, or "No data" with no guidance or sample. | |
| G17 | **Input help missing** | Does the form help the user enter good data - autocomplete, examples, format hints, duplicate warnings, live validation? | Free text where a picker exists elsewhere; city / skill / company typed without suggestions; duplicates found only after save. | City alias mismatch bangalore / Bengaluru (#1801). |
| G18 | **Collaboration handoff gap** | When work moves between people (recruiter -> HM -> panelist -> client), does the next person get notified, context, and a clear action? | Approvals, feedback requests, mentions, reassignments; external users who only get email. | |
| G19 | **External-user experience** | For candidates, HMs, panelists, clients with no account: is the flow clear on mobile, recoverable, and in their language? | Public links, apply forms, interview pages, feedback forms, emails. | |
| G20 | **Small-screen capability gap** | Can the core task be done on a phone (not just "renders"), especially for external users? | Kanban, tables, multi-step forms, video on 390px. | Kanban toolbar unreachable at 390px. |

## Where to look (cheap signals before a UI walk)

- **Code:** fallback literals (`or "`, `?? "`, `|| "`, `default=`), hardcoded enums on user-authored
  rows, `TODO` / `not supported` / `coming soon`, disabled buttons with no tooltip, `toast.error`
  as the only error path, catch blocks that log and continue.
- **Data:** columns / JSON keys with writers but no FE or report reader (grep the key in the FE
  and in report renderers).
- **Tickets and memory:** past claims, send-backs, and user complaints in the same area - repeated
  confusion is a gap even when each report was closed as "not a bug".
- **Sibling compare:** the same feature on the other account type, role, or surface (G2, G7).

## Proof and verification

- A gap needs **evidence it exists on the SHA under test**: a screen walk (L2/L3 preferred) or, for
  code-only gaps like G1/G8, a `file:line` plus the reader/writer trace (L1 is acceptable for gaps,
  never for bugs).
- Verifier (06) checks, in this order: exists on this SHA -> not seed-only (06 #3) -> not already
  ticketed or planned (search tickets + memory) -> not a recorded product decision -> real user
  impact in one sentence. A failed check -> REFUTED with the source.
- Rate each confirmed gap: **impact** high / med / low (who loses what, how often) and a rough
  **effort** guess XS-XL. Rank by impact first.
- **Noise cap:** at most 10 gaps per run in the main list. The rest go to "Parked ideas" in one
  line each. A gap no one would act on this quarter is not worth a ticket.

## Writing a gap

Describe the **user outcome**, not the implementation: what the user cannot do or does not know
today, who it hurts, and what "good" looks like as a short acceptance checklist (house task format
in `reporting/ticket-format.md`). No code-level fix direction in the description; a code pointer
(`file:line`) may go in a final "Ref:" line.

## Learn

A gap the user agreed to file that fits no row, or whose row's "Fires when" would not have sent you
there -> add / sharpen a G-row at the end of this file (same rules as SKILL.md core loop step 9,
including where the edit goes), and log it in `method/lens-changelog.md` with the row as `G<n>`.
