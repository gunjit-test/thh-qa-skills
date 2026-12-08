# Mode: plan - Pareto test cases before testing (was /testcases)

Goal: a SMALL ranked set of the highest-leverage test cases for a change (default 6-10, hard cap
14) - the ~20% that catch ~95% of impactful bugs in and around it. Plan mode stops after core
loop step 3 (no runtime). Other modes call this logic internally for their case lists.

## Inputs

| Input | Action |
|---|---|
| PR number | `gh pr diff <n>` + `gh pr view <n>` for intent |
| path | diff file, changed source file, or dir |
| description | plain-English change, no code needed |
| `--code` | also emit test stubs for the top ~3 (match the repo's framework) |
| `--n=<k>` | override count (cap 14) |
| `--deep` | read every consumer found in the blast radius, not just list them |

## Honest coverage ceiling (state it in the output)

Catches logic, flow, data, permission, and integration bugs in the changed area and everything
that reads/writes the same data. Does NOT reliably catch load-only races, third-party outages,
pixel drift, or a wrong spec - flag those as "needs load test / visual QA / confirm spec".

## Why misses happen (what this mode fights)

1. **Old code the change quietly affects** - a shared read query, a cached value, a sibling
   endpoint (new round-2 write, old latest-only status query).
2. **States never set up** - the bug needed 2 rounds; testing used 1. Unreached = untested.
3. **The unhappy path** - timeout, 500, partial write, retry, empty, expired.
4. **The oracle gap** - output was seen, but nobody knew what correct looked like.

## Steps

1. **Model the change** (1-2 lines; flag guesses). If intent is unclear, ask - cases against a
   guessed behaviour are worse than none.
2. **Blast radius** - method/01, mandatory. Name the gates the change sits behind first (lens 14).
   For each new query: does it filter tightly enough (tenant, user, round, parent id)? Ask "what OLD
   code now returns something different?" Trace write -> store -> read -> transform -> render ->
   every other surface.
   **Integration mandate:** if the blast radius crosses more than one module/surface, the top 1-2
   cases MUST be `[integr]` (act here -> assert the effect THERE). Unit-only output on a
   multi-module ripple is a failed run.
3. **Risk lens** - method/02 and matrix cells from method/03.
4. **Oracle + precondition per case** - exact state to reach (flag the hard ones); precise pass
   condition. For AI output use bounds/invariants, not exact match.
5. **Score, tag, cut** - score = impact (1-3) x likelihood given THIS diff (1-3) x reachability by
   a real user (1-3). Severity S1 data loss/security/blocks core flow, S2 major feature broken, S3
   degraded, S4 cosmetic (maps to critical/major/minor/trivial). Keep top 6-10; cut the rest as
   one-liners; merge cases that test the same failure.
6. **Coverage self-audit** - which patterns stayed quiet and why; what can't be covered here.
7. **Dedup against existing tests** - search `tests/`, `__tests__`, `*_test.py`, `*.spec.*`;
   write "already covered by <file>" instead of regenerating.

## Output shape (exact)

```
## Test cases for: <change summary>
Model of change: <1-2 lines. Flag guesses.>
Blast radius: <other readers/writers of the touched data - OLD code now affected>
Gates: <approval/bypass/plan gates the change sits behind, or "none">

| # | Test case (verb-phrased) | Type | Pattern | Sev | Matrix cell | Why it matters | Priority |
|---|---|---|---|---|---|---|---|
| 1 | <runs as steps> | integr | 1 Multiplicity | S1 | rpo_full / client_scoped | <1 line> | P0 |

### Steps (P0/P1 cases)
**#1 - <title>**  ·  Precondition: <exact state; flag if hard to reach>
1. ...
Oracle (pass): <observable, precise>
Failure looks like: <what the bug shows as>

### Cut (lower priority, not zero)
- <one-liner> · <pattern> · <why cut>

### Coverage self-audit
- Patterns quiet: <#: reason> ...
- Can't cover here: <load / visual / spec / live integration - route elsewhere>
- Already covered by existing tests: <file> ...

### Automate these
<1-3 cases worth a regression test + why. With --code, stubs follow with real import paths.>
```

## Rules

- **Read-only on product code.** Name an obvious bug (`file:line` + what is wrong); never fix it.
- **Step 2 is non-negotiable.** New code passing tests is not old code still correct.
- **Small on purpose.** Urge to add a 15th case -> cut a weaker one.
- **Verb-phrased.** "Report survives move to round 2", not "report exists".
- **Every case: pattern + severity + matrix cell + oracle + precondition.** Can't name them? Cut.
- **Unhappy path is not optional** on any async/AI/external call - it is usually the P0.
- **Terse.** Table + steps, no preamble.

Worked examples: `examples/worked-examples.md`.
