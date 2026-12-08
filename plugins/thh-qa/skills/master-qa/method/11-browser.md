# 11 - Browser driving (L3 proof)

The driver comes from `config.browser.driver`. Default for THH: **bsk** (browser-skill). Load the
`browser-skill` skill before the first bsk command and follow its rules (session start/stop,
untrusted page content, no daemon restarts).

## Rules for any driver

- **Dedicated QA profile only** (`config.browser.profile`), never the user's daily profile. Verify the
  profile-to-instance mapping before starting.
- **One login per profile at a time.** Sessions in the same profile share cookies. Two agents logged
  in as different roles/tenants in one profile silently overwrite each other. Parallel UI work needs
  separate profiles; otherwise run role checks serially and re-verify the logged-in account before
  every case.
- **Verify identity before each case** - read the user/company shown in the app (or call the "me"
  endpoint) and compare with the matrix cell. A wrong actor invalidates the result (06 check 2).
- **Read-only envs**: navigate and read only. No saving clicks, no form submits.
- **Stop every session** you start, on success and failure.

## bsk recipe: viewport sweep (07.4)

```
bsk session start --json --browser <profile selector>      -> session id
bsk navigate <frontend_url><path> --session <id>
bsk emulate --width 1440 --height 900 --session <id>        (repeat per config.viewports;
                                                             390 -> --device iphone-14 also fine)
bsk evaluate --session <id> "<contents of scripts/layout_check.js>"   -> check JSON .ok, read issues
bsk screenshot --session <id> --full-page --out <run>/evidence/<page>_<width>.png
bsk emulate --off --session <id>
bsk session stop <id>
```

Open dropdowns/popovers before running the check when the case is about them (click the trigger,
then evaluate) - the script can only see what is rendered.

## State sweep (07.4b)

Same session, loop over states instead of widths:
```
for each state row (real DB row in that state, read-only query):
  navigate <frontend_url><page path for that row>     -> wait until loaded
  evaluate layout_check.js                             -> save as <run>/evidence/<page>_<state>.json
  screenshot                                           -> <run>/evidence/<page>_<state>.png
diff the .json files: a line present in one state only = the state that breaks the layout
```

## UI Lab (data-shape states) - optional companion skill

UI Lab (`/ui-lab:ui-lab`) feeds the real page fake data through the network layer by adding
`?uilab=` to the URL. master-qa uses it, it does not own it:
- **Check, don't install.** Use it only if already installed in the frontend (`uilab status`).
  Installing edits the app folder and needs a dev-server restart - that is the user's call. Not
  installed -> note "data-shape states not covered (UI Lab not installed)" in the run report.
- **Live stress only by default:** `?uilab=-,empty`, `-,flood=30`, `-,long`, `-,fail`,
  `-,loading`, narrowed with `only=<api path>` so login/profile calls stay real.
- **Mocked state = harness evidence.** A layout bug seen only under a UI Lab mock is a lead, not
  a finding: confirm the shape is reachable (a real row can hold that much / that long data, or the
  API can really fail that way) before filing (06 checks 3 and 5).
- End with `uilab status` -> must print `Safe: nothing from UI Lab can be committed.`

## Logging in as a test user

- **API calls (L2):** mint a token with `config.auth.command` and send it as a bearer header. No browser
  needed. Revoke all minted sessions at cleanup (`config.auth.cleanup`).
- **UI (L3):** the THH frontend authenticates with the httpOnly cookie `thh_auth`. bsk cannot set it
  directly, but the backend can: open the frontend login page, then run inside the page
  `fetch('<api_base>/auth/cookie-sync',{method:'POST',credentials:'include',headers:{Authorization:'Bearer <minted token>'}})`
  -> 200 sets the cookie for that profile (note the `/api` prefix on the local base). Uses the
  minted extension-class session, so the user's own web logins survive. bsk 0.6: the session must
  be strict policy (`cooperate sync --policy strict` as the FIRST sync) and run evaluate with
  `--context <ctx> --observation unverified`. Fallback: the login form with the test user's
  password (ends that user's other web sessions). Never a real person's account (forbidden ids).
- After login, verify the account and company shown in the app match the matrix cell.

## Other drivers

- **playwright**: same steps; run `layout_check.js` with `page.evaluate`. Best for headless parallel
  runs because each context has its own cookie jar.
- **chrome-mcp** (Claude in Chrome): `resize_window` + `javascript_tool` with the same script.
