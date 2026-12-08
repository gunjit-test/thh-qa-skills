# Regression net

Bugs that come back after "fixed" are the most expensive bugs. Every confirmed bug leaves behind a
test that would catch it again.

## Rule

For each CONFIRMED finding, write a regression stub in `<run folder>/regression/` at the **lowest
level that can see the bug**:

| Bug lives in | Test level | Example |
|---|---|---|
| pure logic (pricing, matching, parsing) | unit | `test_slot_price_matches_button_amount` |
| endpoint, permissions, DB state | integration (test client + test DB) | `test_scoped_admin_cannot_list_other_client_jobs` |
| race / double-submit | integration with parallel calls | `test_activation_link_grants_credits_once` |
| layout / UI state | component or e2e (Playwright) at the failing viewport | `test_dropdown_inside_modal_is_visible_390px` |
| AI behaviour | eval case with fixed input + assertion on output property | `test_jd_never_invents_company_when_name_blank` |

## Stub shape

```
# Regression for <ticket/finding id>: <plain title>
# Fails on <bad sha>, passes on <fix sha>.
# Arrange: <fixture: tenant, role, account type, data shape>
# Act:     <the exact action>
# Assert:  <the oracle, stated as an invariant>
```

Write it in the project's test framework when known (from config or repo); otherwise as the stub
above plus pseudocode. Never write or commit it into the product repo - keep it in the run folder and hand it over.

## Recheck link

In `recheck` mode, if a regression stub exists for a ticket, run it as part of the B1 decision.
A ticket whose stub fails is B4 regardless of manual results.

## Escape loop

When a bug escapes anyway, run `postmortem` mode. Its output (lens row, matrix rule, refutation
check, preflight item) is proposed as an edit to this skill so the class is covered forever.
