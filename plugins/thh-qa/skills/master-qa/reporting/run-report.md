# Run report template (the exit gate)

Copy into `<run folder>/run-report.md`. Every section is required. A section with nothing in it
says "none" - an empty heading is not allowed.

```markdown
# <mode> run - <target> - <YYYY-MM-DD>

## 0. Under test
Env: <env>   Backend SHA: <sha>   Frontend SHA: <sha>   Previous SHA (pull/release): <sha>
Baseline ref for origin check: <sha>   Baseline runtime: not started | worktree :<port>
Origin decided by: history N / baseline-api N / baseline-ui N / unknown N
Preflight: P1-P14 results (fails listed)

## 1. Headline
Confirmed: N (critical a / major b / minor c / trivial d)   Refuted: N   Unverified: N
Origin: introduced N / exposed N / pre-existing N / unknown N
Product questions: N   Product gaps: N (high a / med b / low c)   Not tested areas: N   Unfiled confirmed: N
Release verdict (release mode only): SHIP | SHIP WITH KNOWN ISSUES | DO NOT SHIP

## 2. Confirmed bugs - caused by this change (INTRODUCED / EXPOSED / ORIGIN-UNKNOWN)
| ID | Title | Sev | Proof | Origin (+ how checked) | Affects | Evidence (new / baseline) | Ticket (draft/filed #) |

## 2b. Confirmed bugs - pre-existing (also fail on baseline)
| ID | Title | Sev | Proof | Affects | Evidence (new / baseline) | Already filed? | Ticket (draft/filed #) |

## 3. Refuted - do not re-file
| ID | Claim | Disproof (one line) |

## 4. Unverified
| ID | Claim | Blocker | What would unblock it |

## 5. Product questions
| ID | Behaviour | Question for product |

## 5b. Product gaps (method/12) - not bugs, not in bug counts
| ID | G-row | Gap (user outcome) | Who it hurts | Impact | Effort | Proof | Evidence | Task (draft/filed #) |
Parked ideas: one line each, or "none".
G-rows run: fired <list> / quiet <list> / skipped (reason).

## 6. Coverage map
(see method/03-matrix-coverage.md)

## 7. Passes
| Pass | Result | Notes |
| 07.1 Performance | ran / n.a. / blocked | p95s, regressions |
| 07.2 Concurrency | | |
| 07.3 Accessibility | | |
| 07.4 Viewports | | |
| 07.5 i18n / currency / timezone | | |
| 08 Security | | |
| 09 Integrations (L4) | | which paths are stub-only |
| 10 Data / migrations | | |
| 12 Product gaps | full / G1-G5 / n.a. | rows fired |

## 8. Explicitly NOT tested
Bullet list with a reason each. Nothing may be silently missing.

## 9. Unfiled confirmed bugs
Must be "none" or each item has: reason, owner, date to decide.

## 10. Tickets moved / commented (recheck mode)
| Ticket | Bucket | Proof level | Moved by (evidence / user order) |

## 11. Regression stubs written
| Bug ID | Test file | Level (unit/integration/e2e) |

## 12. Cleanup
Seeded rows deleted per table; config/env reverts; leftovers.

## 13. Lens feedback
Learn step (core loop 9): rows added / sharpened this run, or "none - all findings fit rows #...".
```
