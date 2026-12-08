# Mode: recheck - verify tickets sitting in QA

Goal: for each ticket in a QA status, decide whether the fix really works, with proof.

## Inputs

Ticket filter (status, id range, assignee) or explicit ids. Pull the list from the ticket system;
read each ticket's description, error_text, comments, and attachments.

## Buckets

| Bucket | Meaning | Proof needed | Suggested move |
|---|---|---|---|
| **B1 Fixed** | Repro no longer fails; oracle holds; no new break nearby | per 05 table (L2 backend, L3 UI, L4 money/email) | QA passed |
| **B2 Needs UI / env** | Code looks fixed but required level not reachable here | state blocker | stays; list blocker |
| **B3 Partial** | Some cases fixed, some not, or fixed for one account type only | repro of the failing part | back to todo + comment |
| **B4 Not fixed** | Original repro still fails | repro + evidence | back to todo + comment |

A ticket is never B1 on code-read alone. If the user orders a move without proof, record it in the
run report as "moved on order, proof level L0".

## Steps per ticket

1. Find the fix commit(s) (ticket comments, commit messages, `git log --grep`). None found -> B4
   candidate; still re-run the repro.
2. Re-run the **original** repro on the current SHA, at the required proof level, for **every
   account type in the ticket's Affects line**.
3. Run 2-3 neighbour cases from the risk lens (the fix's own blast radius). For auth / password /
   session tickets, list EVERY place the backend issues a session (password, OTP, SSO, magic links,
   invite accept, onboarding, re-minted tokens, API/MCP tokens) and test the weakest one against the
   fixed path - not only the login the finder happened to use.
4. Check for revert: is the fix still in HEAD?
5. Bucket it and draft the comment (what was checked, SHA, result, evidence). A leftover that the
   ticket's own steps or acceptance list names ("no orphaned constants", "all N spots") makes it
   B3, however trivial - not B1 with a note.

## Parked tickets

If the user parks a group ("do not touch B2"), keep the list in the run folder with the date and
skip them in later runs until the user lifts the hold. Every run report shows the parked count.
