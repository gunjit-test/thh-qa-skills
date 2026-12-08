# Mode: pull - audit a new dev pull / PR / diff

Goal: find the bugs this change introduced or exposed, before they reach QA-passed.

## Inputs

Commit range (`<old_sha>..<new_sha>`), PR number(s), or a branch. Ask for the old SHA if it is not
given; "latest dev" alone is not a range.

## Steps (core loop deltas)

1. **Preflight** - pull both repos, record old and new SHAs, run migrations on the **local scratch
   DB only**, restart servers. Confirm the running server reports the new SHA.
2. **Scope** - `git log --oneline old..new` and `git diff --stat`. Group commits into flows
   (one flow = one user-visible feature). For each flow run 01-scope-blast-radius.
   Note commits pushed directly without a PR - they get one extra regression case each.
3. **Lens + matrix** - 02 + 03 per flow. Target 6-15 cases per flow, ranked. Write plan.md.
4. **Hunt** - one finder agent per 1-3 flows if more than 3 flows. Each agent: own port, own
   scratch DB, own browser profile, own seed prefix.
5. **Passes** - 07/08/09/10 decision per flow; product-gap rows G1-G5 on touched flows (max 3 gaps).
6. **Verify** - verifier agent per batch of findings, then origin check (06) against the old SHA:
   history first; baseline worktree only if a finding needs it (06 ladder).
7. **Report** - tickets-draft.md. Do not file unless told.
8. **Exit gate** - run-report.md, regression stubs, cleanup.

## Also check in every pull

- Backend and frontend test suites: run them, record pass/fail counts vs the previous pull. A jump
  in failures is itself a finding.
- Fixes in this pull that claim to close tickets: hand them to `recheck` logic for those ids.
- Reverted commits: anything previously QA-passed that this pull reverts -> reopen candidate.
