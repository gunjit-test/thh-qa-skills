# 01 - Scope and blast radius

Most escaped bugs are not in the changed lines. They are in code that **reads or writes the same
data** somewhere else: a dashboard counter, an export, an email template, a client view, a cron job.

## Step 1 - List what changed (facts, not guesses)

For a diff: files, functions, endpoints, DB columns/tables, migrations, config flags, FE routes,
shared components, prompts (for AI features). For a feature/spec: the entities and states it owns.

## Step 2 - For each touched data item, find every reader and writer

Search the whole codebase (backend AND frontend), not just the module:
- column/field name (snake_case and camelCase), table name, model name,
- endpoint path and its FE callers,
- the shared component name (a dropdown fix affects every form using it),
- denormalized copies (counters, cached totals, snapshots, search indexes, exports, PDFs, emails),
- background jobs, webhooks, schedulers that touch it,
- other surfaces: admin views, client/agency views, public pages, mobile layout, AI chat answers.

Write the result as a table in plan.md:

| Data / behaviour | Writers | Readers | Surfaces showing it | Denormalized copies |
|---|---|---|---|---|

## Step 3 - Classify each reader

- **Same module, same change** - covered by the change's own cases.
- **Other module, same data** - needs at least one case. This is where cross-module regressions live.
- **Stored copy** (counter, snapshot, cache, export) - needs a "change source, then read copy" case.
- **AI context** - does the LLM prompt or chat read this data? Then a changed value must change the
  answer.

## Step 4 - Write what is out of scope, with a reason

"Out of scope" is allowed. Silent omission is not. Example: "Payment webhook not re-tested - code
unchanged since SHA abc123 and no shared data touched."

## Release-specific extra (see modes/release-audit.md)

Compare the release branch to the integration branch: list fixes present in dev but missing from the
release (omitted fix), and migrations whose order differs.
