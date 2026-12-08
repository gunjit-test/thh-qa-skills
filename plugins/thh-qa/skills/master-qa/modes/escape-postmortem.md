# Mode: postmortem - a bug escaped to stage/prod (was /testcases-regression)

Goal: two failures happened, not one - the **code bug** (the dev fixes it) and the
**test-process bug** (the case was never written or the state never reached). This mode fixes the
second permanently: a regression test that locks the bug out, plus a skill upgrade so the whole
CLASS is caught next time. Blameless - the question is what the process missed, not who.

## Inputs

| Input | Action |
|---|---|
| bug description | plain-English what broke |
| ticket id | fetch via the ticket adapter (`get_ticket` for lead-engine) |
| `--no-skill-edit` | do RCA + test; propose the skill edit but never apply it |

Default: write the regression test AND propose the skill edit (ask before applying).

## Steps

1. **Reproduce + root-cause the code bug** (2-3 lines): what, exact faulty `file:line`, introducing
   commit (`git log -S`, blame), and the **minimal trigger condition** - it becomes the test's
   precondition.
2. **Root-cause the test miss** - answer all:
   - **Which lens pattern** (method/02, all rows) would have caught it? None -> new pattern (step 4).
   - **Why was the state never reached?** Usually a hard precondition (2 rounds, expired token,
     second tenant, legacy row, paused parent). Name it exactly.
   - **Blast-radius miss?** Was the bug in OLD code the change affected? Why didn't method/01 flag it?
   - **Matrix miss?** Right flow, wrong cell (account type, role, viewport, currency, data shape)?
   - **Oracle gap?** Was the bug seen but not recognised as wrong?
   - **Proof / verifier miss?** Passed at L0/L1 where L2+ was needed; false "fixed"; ticket moved
     on order?
   - **Environment?** Stub, DB timezone, missing worker, stale SHA, stage behind dev?
   - **Process?** Pushed without PR, fix omitted from release (lens 27)?
3. **Write the permanent regression test** (regression/regression-net.md):
   - find the suite (`tests/`, `__tests__`, `*_test.py`, `*.spec.*`); read a neighbour test first
     and mirror its imports, fixtures, style;
   - set up the EXACT trigger precondition; assert the oracle;
   - it must FAIL on buggy code and PASS on fixed code - if you cannot confirm that, say so;
   - name it for the class (`test_report_survives_move_to_round_2`);
   - no automatable seam -> a permanent MANUAL checklist entry (precondition + oracle + why manual).
   Hand it over in the run folder; never write it into or commit it to the product repo. Never edit product code.
4. **Upgrade master-qa** - minimal, concrete diff to this skill:
   - existing pattern should have fired -> sharpen its "Fires when" with this bug's signal;
   - new failure mode -> append a numbered row to method/02 (merge, don't sprawl);
   - precondition-reach failure -> add the hard state to method/03 fixtures or the plan-mode
     "flag hard preconditions" guidance;
   - verifier/env/process miss -> add a check to method/06 or safety/env-guardrails.md;
   - distinct class -> one line in examples/worked-examples.md.
   Show the exact diff. Unless `--no-skill-edit`, ask, then apply.
5. **Siblings** - grep for the same faulty pattern elsewhere; list hits as leads (not bugs until
   proven).

## Output

```
## Regression post-mortem: <bug one-liner>

### Code bug
<what, file:line, introducing commit, trigger condition>

### Test miss
- Missed pattern: <#N name, or NEW>
- State not reached: <exact precondition, why hard>
- Blast-radius miss?: <yes/no - why>
- Matrix miss?: <cell>
- Oracle / proof / env / process gap?: <...>

### Regression test (-> <target file>)
<test code matching suite conventions>  |  <manual checklist entry if not automatable>
Fails on <bad sha>: <confirmed / not confirmed>

### master-qa upgrade
<exact diff>
Apply? (skip with --no-skill-edit)

### Sibling leads
<file:line - why it looks similar>
```

## Rules

- **Fix the process, not just the instance.** Test without the lens upgrade = half the job.
- **The precondition is the lesson.** Name the unreached state loudly in the test and the edit.
- **A test that doesn't run is worse than none.** Match the suite.
- **Terse. Diff-first for the skill edit.**

Worked example: `examples/worked-examples.md` section 5.
