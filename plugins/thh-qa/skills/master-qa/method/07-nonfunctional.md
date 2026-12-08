# 07 - Non-functional pass

Historically the biggest blind spot. For each section write: ran (results) / not applicable (why) /
blocked (blocker). The run report lists all five.

## 7.1 Performance baseline (cheap, every run that touches an endpoint or query)

- Time each changed endpoint 10x with realistic data volume; record p50/p95 and payload size.
- Compare to the previous SHA (differential). Flag > 30% regression or p95 > 2 s for interactive
  calls.
- Look for N+1: count DB queries per request (ORM echo / query log). Flag queries that grow with
  list size.
- Large inputs: biggest allowed upload, longest allowed text, max list size. Watch for timeouts and
  worker stalls.
- Not a load test. If the change is on a hot path (login, search, listing, apply), recommend a
  load test and say who should run it.

## 7.2 Concurrency and double-submit (mandatory for any paid, counted, or one-time action)

Use `scripts/race.py` to fire N identical requests at once (N = 2, 5, 20):
- **Money/credits/slots:** balance must change exactly once; one charge; one grant.
- **One-time links/tokens:** only one use succeeds.
- **Finish/submit/score:** exactly one result row.
- **Two tabs / two actors:** edit the same record from two sessions; last-write-wins must be
  visible, not silent.
- **Workspace / context switch mid-request:** a slow response from the old context must not
  overwrite the new one.

## 7.3 Accessibility (every UI change; full WCAG pass is a separate project)

- Keyboard only: reach, operate, and leave every new control; visible focus; no focus trap; Esc
  closes overlays.
- Labels: every input/select has an accessible name; icon buttons have aria-labels.
- Contrast: text >= 4.5:1, large text/icons >= 3:1.
- Dialogs: focus moves in and returns on close; background inert.
- Errors: announced, tied to the field, not colour-only.

## 7.4 Mobile and viewports (every UI change)

Use the configured browser driver (method/11-browser.md) at every width in `config.viewports`:
set the width, load the page, run `scripts/layout_check.js` inside it, take a full-page screenshot.
The script flags candidates; confirm each one on the screenshot before filing. Check:
- no horizontal page scroll; no clipped text in key values (names, emails, money, dates);
- dropdowns/popovers render inside the viewport and above overlays (portal check);
- floating widgets do not cover buttons, paging, or inputs;
- wheel/touch scroll not trapped by inner iframes or panels;
- tables have a mobile strategy (scroll container or stacked cards).
- nothing looks odd: no rows spread far apart, no card stretched far past its content
  (`rows spread out` / `card looks stretched` lines from the script).

### 7.4b State sweep (every changed page that has more than one state)

A page that renders fine in one state can break in another, because a state adds or removes a
section and the neighbours re-flow (#1750: the HM-approval card made the job details card
stretch to 3x its height). The viewport sweep alone misses this.

1. **List the states** the page can render, from its route/components: each lifecycle status
   (e.g. job: draft, HM approval, live, paused, closed), each account type, each role, and the
   conditional sections (banners, approval panels, empty vs filled lists).
2. **Real rows first.** For each state, find an existing row in the local DB that is really in
   that state (read-only query) and open the real page. That covers lifecycle and role states.
3. **Data shapes via UI Lab** (if installed, see 11-browser.md): on the same pages add
   `?uilab=-,empty`, `-,flood=30`, `-,long`, `-,fail`, `-,loading`. That covers data-shape states.
4. At each state x each viewport: run `scripts/layout_check.js` and take a screenshot.
5. **Compare the states side by side.** Same section, different state: any section that changes
   height, row spacing, or alignment more than the content change explains is a finding. Diff the
   script output between states - a line that appears in only one state points to the state that
   breaks the layout.
6. Before filing, re-check provenance (06 check 3 / 5): the state must be reachable by the
   product, and a UI Lab mock shape must match a real response.

## 7.5 Internationalisation, currency, timezone

- Currency: amount + symbol + format consistent across UI, export, email, PDF, admin, payments.
- Non-ASCII: names/text in Hindi, Thai, Arabic (RTL), emoji - in UI, search, PDF, email subject.
- Locale formats: dates, number grouping (12,00,000 vs 1,200,000).
- Timezone: run time-sensitive cases with DB and app in UTC **and** with the user in a far
  timezone. Test expiry exactly at the boundary (t-1s, t, t+1s). A QA DB in local time hides naive
  datetime bugs - preflight P11.
- AI features: does output language follow the selected language, including fixed intro/outro text?
