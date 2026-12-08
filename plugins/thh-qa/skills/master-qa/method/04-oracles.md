# 04 - Oracles (how you know the answer is wrong)

A test without an oracle is a demo. Write the oracle before running the case.

## Oracle types, strongest first

1. **Spec / ticket acceptance text** - quote it. If spec and product disagree and the spec is
   vague, this is a product question, not a bug (see 05 bucket D).
2. **DB truth** - the stored value is the ground truth for counts, states, ownership, money.
   Compare DB to API to UI. Three layers that disagree point to the layer with the bug.
3. **Invariants** - things that must always hold: balance = grants - spends; one active booking per
   slot; a scoped user only sees rows with their client ids; totals equal the sum of the parts.
4. **Differential** - same input on old vs new commit, or account type A vs B, or two surfaces
   (UI vs export vs email vs PDF). Any difference must be explained.
5. **Metamorphic (great for AI and search)** - change the input in a way that should or should not
   change the output: reorder words, add an irrelevant field, change only the location, run 3x.
6. **Human judgment** - only for copy/UX; say so explicitly.

## Negative controls (mandatory for "X is missing / never happens" claims)

Before claiming absence, prove the check can see presence:
- "Email never sent" - show the same query finds an email that was sent.
- "Filter returns nothing" - show it returns something for a known match.
- "List is missing item" - never truncate the list you inspect; read the full output.
- "Key missing in response" - a missing key alone is not proof; show the UI or downstream reads it.

## DB reading rules

- Read-only session on any shared env.
- Select only needed columns; never dump PII into evidence. Mask emails/phones.
- Save the exact query and row count next to the result.

## Read path before write path

When a wrong value is displayed, trace the **read** path (what the screen actually queries) before
blaming the write/extraction path. Many "parser" bugs are display reading the wrong column.
