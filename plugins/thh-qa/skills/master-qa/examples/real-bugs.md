# Real bugs by lens pattern (anonymised from ~500 filed tickets)

Use these to calibrate what a good finding looks like. Each shows the pattern, the cheapest proof
that confirmed it, and the oracle.

| Pattern | Bug (plain title) | Proof | Oracle |
|---|---|---|---|
| 21 Client / workspace scope | Client-limited admin sees other clients' jobs after switching workspace | L2: list endpoint as scoped user, compare client ids in rows | invariant: rows ⊆ user's client ids |
| 6 Permission / tenancy | Saving an Edit-user form with no changes gives a collaborator access to every client | L2: PUT unchanged payload, read grants table | edit-without-change must not widen grants |
| 8.2 Sessions | Old or stolen login session can still set a password | L2: old token -> set-password succeeds | sensitive action needs re-auth |
| 8.3 Injection | Admin CSV export runs formulas typed by public visitors | L2: submit `=HYPERLINK(...)`, open export | values starting `= + - @` escaped |
| 7 Idempotency / 8 Concurrency / 13 Money | Paying through an activation link can grant credits twice | L2 + race: 2 parallel webhook/confirm calls | balance changes once |
| 26 Client-trusted | Slot Buy can charge more than the button shows | L2: compare quoted vs charged amount | server recomputes price; equals UI |
| 13 Money / currency | USD and EUR refunds shown in rupees in admin | L2 + DB: refund currency column vs display | same currency across surfaces |
| 19 Cascade | Budget keeps old amount in new currency after location change | L3 + DB | derived fields rebuilt when source changes |
| 19 Lifecycle | After pausing and reactivating a job, candidates whose interview was cancelled are stuck | L2: state of bookings after pause/resume | resume restores or clearly flags |
| 16 Durability | Applicant claimed for scoring but never scored if worker dies | L1: kill worker after claim | claim released or retried |
| 18 Premature commit | AI interview report shows green integrity when no proctoring data arrived | L2: report with empty proctoring rows | no data = "unknown", never "pass" |
| 10 AI | JD generator invents a real company name when company name is junk | L1 x3 runs | output never names a company not in input |
| 24 Chat routing | Chat answers about the previous job on list pages | L3 | answer context = current page |
| 22 Layout | Dropdown lists cut off or open below the screen across many fields | L3 at 1440 + 390 | list fully inside viewport, above overlays |
| 22 Layout x state | Job details card stretched 3x with 118px row gaps only while HM approval is pending (#1750) | L3 state sweep: same page in approval vs live | same section, same spacing in every state |
| 23 Autosave | Removing the last chip is never saved | L3 + L2: reload after removal | empty list persists as empty |
| 15 Expiry | Expired client invite can still be accepted | L2 at t+1s | expired = rejected |
| 3 Shared read | Seat banner reads a stale stored user count | L2 + DB: live count vs stored | display = live count |
| 12 Backward compat | Existing AI chat history disappears after the workspace release | L2 on legacy rows | old rows still visible |

## Refuted examples (do not re-file patterns)

- A scoring clamp that looked like a bug was a designed floor; spec confirmed.
- A "parser drops CTC" claim was a display reading a global field; read path, not extraction.
- A "regression" that was stage running behind dev.
- **#1743 (2026-11-30)** "Replying 'Stop.' with punctuation does not opt out" - filed major, rejected
  by the owner: WhatsApp handles that opt-out, not our webhook. Miss: our own footer copy was the
  oracle, the doubt about Meta was written down but never resolved, and Meta was stubbed. Lens:
  06 checks #11 (provider already handles it) and #12 (self-named doubt).
- **Panelist dashboard (2026-12-01)** "AI-interview rounds show 'Set your times' to the panelist" -
  reported Major, dropped before filing. The panelist was mapped to AI rounds only because an
  11-19 run raw-seeded `job_interviewers_mapping` (all rows same `created_at` second, `qa1119-`
  prefix); the product never assigns panelists to AI rounds. Miss: reused old seed rows without
  checking how they were made. Lens: 06 check #3 data provenance.
