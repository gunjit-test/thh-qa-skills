# 05 - Proof ladder and finding buckets

## Proof levels

| Level | What you did | Evidence required |
|---|---|---|
| **L0** | Read the code | file:line + commit SHA + the exact reasoning |
| **L1** | Called the real function directly (no route, no auth stack) | script + output |
| **L2** | Real route through the full app stack (HTTP on a running app, or the in-process test client with real auth + DB) + DB check | request, response, query, rows |
| **L3** | Real UI run in a browser | screenshot(s) at stated viewport + steps |
| **L4** | Live integration in sandbox (real email to sink, gateway test mode, real PDF render, real storage) | sink message / gateway event / rendered file |

## What each level allows

| Action | Minimum level |
|---|---|
| File a bug | L1 (L0 allowed only with a `code-only` label and the user's OK) |
| File a UI bug | L3 |
| Pass a backend-only fix | L2 |
| Pass a UI fix | L3 |
| Pass a money / email / file-generation fix | L4 |
| Say "not a bug" | the same level that the claim would need |

Code-only findings were roughly 1 in 5 false positives in past runs. Push every L0 up the ladder
before filing.

## Finding buckets

- **A - Confirmed defect** - proven at required level, verifier failed to refute.
- **B - Confirmed, low impact** - real but cosmetic or very rare; file as minor/trivial or batch.
- **C - Unverified** - plausible, could not reach required level. Record the blocker
  (needs second tenant, live gateway, prod data...). Never silently drop.
- **D - Product question** - behaviour is consistent but may not be intended. Ask, do not file as bug.
- **E - Refuted** - disproved. Add to the run's "do not re-file" list with the disproof.

## Required finding schema (findings.md and agent outputs)

```
ID:            F-<run>-<n>
Title:         plain words, user-visible effect
Bucket:        A | B | C | D | E
Proof level:   L0..L4
Severity:      critical | major | minor | trivial
Affects:       normal: yes/no/untested | <each account type from config>
Roles:         which roles hit it
Env + SHAs:    env, backend SHA, frontend SHA
Repro:         numbered steps or exact requests
Expected:      with oracle source
Actual:
Evidence:      paths in evidence/
Root cause:    file:line (optional, never in ticket title)
Verifier:      CONFIRMED | REFUTED | UNVERIFIED (+ note)
```

## Provider-dependent findings

A finding whose user impact depends on what an external provider does cannot be rated above L2
while that provider is stubbed, and needs a provider check (docs or a sandbox run, see 09) before
it is filed.
