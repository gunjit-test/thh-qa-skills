# 06 - Verifier pass (kill false positives)

The finder wants the bug to be real. The verifier wants it to be false. Keep them separate.

## Rules

- The verifier gets the claim, repro, and evidence - **not** the finder's chain of reasoning.
- The verifier re-runs the repro on the **same SHAs**, then tries every refutation below.
- Outcome: CONFIRMED / REFUTED (with disproof) / UNVERIFIED (with blocker).
- Agent "confirmed" without a re-run is not verification. In one past run 4 of 5 agent-confirmed
  findings were refuted on re-check.

## Refutation checklist (try each)

1. **Stale code** - is the env actually on the SHA under test? Was the server restarted after pull?
   Did a migration not run? Is stage behind dev?
2. **Wrong actor** - was the test user really the role/account type claimed? (A "Mini" group that
   was actually normal accounts invalidates the result.)
3. **Test-data artefact** - is the bad state caused by seeding, not by the product? Would a real
   user ever reach it? A hand-made token, link or payload proves nothing if no live code path
   issues it - grep for the issuer (e.g. the signer's `dumps`/salt) before calling it exploitable.
   **Data provenance (mandatory when the finding depends on existing rows):**
   - Where did the rows come from? Seed prefix in names/emails, many rows with the same
     `created_at` second, or rows from an older run = direct seed, not product.
   - Can the product write that state? Find the writer (API/UI save path) and its guards, e.g. a
     panelist mapped to an AI-mode round, a status a flow never sets, a FK combo the UI blocks.
   - If only a raw INSERT makes the state: re-create it through the UI/API (including the
     "change it later" path, e.g. switch round mode after assignment). Reached -> keep. Not
     reached -> **REFUTED (seed artefact)**. Not tried -> **UNVERIFIED**, never CONFIRMED.
   - A frontend guard that is missing but only matters on seed-only state is a hardening note,
     not a bug.
4. **Intended behaviour** - is there a spec, a comment, or a deliberate clamp/limit? (e.g. a score
   clamp that looks like a bug but is designed.) Intended but still costly to the user -> do not
   drop it: REFUTED as a bug, re-check it as a product gap (method/12).
5. **Harness artefact** - mocks, stubs, intercepted requests, a blocked analytics host, cookie
   sync, a different port with different CORS/CSP.
6. **Already fixed / already filed** - search open and recent tickets; check `git log` after the
   SHA.
7. **Read path** - is the display reading the wrong field while the stored data is right (or the
   reverse)?
8. **Absence claims** - is there a negative control? Was any list truncated?
9. **Environment** - timezone of DB vs app, missing worker, missing local dependency (PDF engine,
   storage creds) that does not exist in prod.
10. **Scope of impact** - does it really hit every account type in the Affects line?
11. **Provider already handles it** - when an external service sits in the path (WhatsApp/Meta,
   SES, Razorpay, Google Calendar, AiRA, LLM), ask what that service does natively: opt-out or
   block, retries, dedupe, bounce/suppression lists, rate limits, consent. Settle it from provider
   docs, the provider console, or the user. Unresolved -> **UNVERIFIED (provider behaviour
   unknown)**, never CONFIRMED. See the provider table in `09-integrations.md`.
12. **Self-named doubt** - any doubt the finder or verifier wrote down ("unless Meta...", "if AiRA
   also...") must be resolved before CONFIRMED. A confidence percentage is not a resolution.

## Origin check (every CONFIRMED finding, in modes with a baseline)

Was the bug already there before this change? Run after CONFIRMED, before drafting tickets.

**Baseline ref:** pull -> old SHA; PR/branch -> `git merge-base <branch> <base>`; release -> prod SHA.
Record it in run-report section 0.

**How - token-light ladder. Stop at the first step that decides; record which step decided.**
1. **History trace** (every finding) - `git log -L` / `git blame` on the root-cause lines +
   `git diff --stat <baseline>..<new>` on the path. Root-cause lines and their callers untouched in
   the range -> PRE-EXISTING. Lines new/changed in the range -> INTRODUCED. Path newly reachable
   via a changed caller/route/flag -> EXPOSED. Mark proof `history`.
2. **Baseline API repro** - when history is ambiguous and the bug shows in a response or DB row:
   same request on baseline, compare. Never use the browser for this. Mark proof `baseline-api`.
3. **Baseline UI repro** (last resort) - only when steps 1-2 cannot decide AND (the bug is purely
   visual - layout/overflow/z-index/style with CSS or shared components changed in range - OR sev is
   critical/major). Mark proof `baseline-ui`.

minor/trivial findings stop after step 1; undecided -> `ORIGIN-UNKNOWN (low sev, history only)`.

**Baseline runtime (steps 2-3 only):** start it lazily - only if at least one finding needs it - and
once per run. `git worktree add <scratchpad>/baseline <sha>` (detached, outside the product tree),
own port + own scratch DB + seeded data. Run all baseline repros in one batch. Send install /
migration / server output to `<run>/logs/baseline-*.log`; print only pass/fail. Never check out the
baseline in the main tree; never use stage/prod as baseline (forbidden env). Remove the worktree at
cleanup.

**Tag (one per finding):**
| Tag | Meaning |
|---|---|
| `INTRODUCED` | Fails on new ref, passes on baseline. The change caused it. |
| `EXPOSED` | Faulty code existed on baseline but was unreachable; the change made it reachable. Counts as the change's bug. |
| `PRE-EXISTING` | Fails the same way on baseline. Not caused by this change. |
| `ORIGIN-UNKNOWN` | Baseline could not be run or traced. Write the blocker. |

**Evidence:** one line per finding - `Origin: <tag> via <history|baseline-api|baseline-ui> @ <sha>`
plus the deciding proof (blame line + commit, or both responses as
`<run>/evidence/<id>_new.json` / `<id>_baseline.json`). A baseline screenshot exists only when step 3
ran: save `<run>/evidence/<id>_baseline_<width>.png` at the same viewport as the new one, and do not
open it unless the DOM/layout check itself was inconclusive.

**Effect on report:** PRE-EXISTING bugs go to run-report section 2b, not 2. They never block a
pull/release verdict on their own (a PRE-EXISTING critical is still flagged to the user). They are
still drafted as tickets; dedupe against open tickets first - an old bug is often already filed.

## Output

Update each finding's `Verifier:` and `Origin:` fields and move REFUTED items to the "do not re-file" list in
run-report.md with the one-line disproof. Future runs read that list first.
