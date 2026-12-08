# 08 - Security pass

Not a pentest. A systematic pass so that critical access bugs are found on purpose, not by luck.
Past criticals were almost all in this class: cross-tenant reads, scoped admins escalating, session
takeover, CSV formula injection.

**Precondition:** two tenants with users in every role (03 fixtures). Without them, mark 8.1 as
blocked - do not skip silently.

## 8.1 Authorization / IDOR (every endpoint in scope)

For each endpoint x each role x {own tenant, other tenant, other client inside same tenant}:
- read, update, delete, export, download by id -> must be 403/404 for the wrong scope;
- list/search/count endpoints must not include other-scope rows (check totals, not just page 1);
- "switch workspace/client" then repeat; cached lists must refresh;
- edit-without-change must not widen permissions (saving an unchanged form);
- a role can never create or promote a role above itself;
- 403 vs 404 must not reveal existence (pattern 25).
Script it: generate the (actor, target) pairs and assert status + body. Record the matrix.

## 8.2 Sessions, tokens, links

- Old/stolen session after password change or logout: rejected?
- Sensitive actions (set password, change email, change role) require re-auth or a fresh token.
- One-time links (invite, booking, reset): single use, expiry enforced, bound to the intended user.
- OTP/login flows: cannot be completed for another account's email.

## 8.3 Injection and output safety

- CSV/XLSX exports: values starting with `= + - @` are escaped.
- HTML/rich text, names, JD text: no script execution in UI, email, or PDF.
- Links built from stored/user values (LinkedIn, website, portfolio): only absolute http(s) becomes
  an `href`; `javascript:`/`data:` and scheme-less values never reach the DOM raw (lens 28).
- AI prompts: user-supplied text cannot override system instructions to leak other tenants' data.
- File uploads: type and size enforced server-side; filenames sanitised.

## 8.4 Abuse and rate limits

- Public forms (lead, apply, demo, try-it): rate limit exists, message is human-readable.
- Expensive actions (LLM, enrichment, sourcing): per-user and per-tenant caps enforced server-side.

## 8.5 Server trusts client (pattern 26)

Replay requests with edited price, quantity, currency, role, tenant id, owner id, feature flags,
"is_admin"-style fields. Server must recompute or reject.

## 8.6 Data exposure

- API responses do not carry fields the UI hides (emails, phones, internal notes, other clients' names).
- Analytics/telemetry do not receive PII (emails typed into forms).
- Error messages do not leak stack traces, SQL, or internal ids.
