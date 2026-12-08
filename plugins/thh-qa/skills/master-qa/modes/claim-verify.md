# Mode: claim - verify a client or user complaint

Goal: confirm or refute a real-world report quickly and say exactly what is happening.

## Inputs

The claim in the reporter's words, screenshots, and any ids (job, user, company, time). Ask for the
missing ids once; continue with what you have.

## Steps

1. **Restate the claim** as a testable sentence: actor, action, expected, actual, where, when.
2. **Get the data shape from the reporter, not from their env.** Stage/prod are `forbidden` - do
   not read them. Ask for screenshots, ids, settings, and what they did. Many claims are explained by
   data: wrong settings, self-test by the reporter, a different job than assumed, a currency/location
   mismatch - list which of these the evidence rules in or out.
3. **Read path** - trace what the screen in the screenshot actually reads.
4. **Reproduce locally** - seed the same data shape on local (seed prefix, no PII) on the current
   SHA and run it. This is the only runtime proof allowed.
5. **Decide:**
   - CONFIRMED - product defect, reproduced. File per ticket-format with the reporter's ids.
   - EXPLAINED - behaviour is by design or caused by data/settings; write a plain reply the
     support person can send.
   - CANNOT REPRODUCE - list what was checked and what extra data would settle it.
6. Look for **siblings** - the same defect elsewhere (other account types, other surfaces).

Never touch the reporter's environment (stage/prod) - no writes and no reads. Local only.
