# 03 - Matrix and coverage map

## Dimensions (values come from config)

account type x role x viewport x locale/currency x data shape (empty / typical / huge / legacy)
x client environment (browser engine Chromium/WebKit/Gecko x device/camera/mic output - only for flows that take browser-made media or files)

The full product is too big to run. Pick cells deliberately:

1. **Every changed flow x every account type** at least once at L2 (API + DB). Logic that "looks
   shared" across account types is a claim, not a fact. Prove it with one run per account type.
2. **Every role that can reach the changed surface** - one positive case (can do what it should)
   and one negative case (cannot do what it should not).
3. **UI changes x every configured viewport x every state of the page** (lifecycle status,
   conditional sections, empty / flooded / long data). Layout bugs are the top UI yield, and many
   only show in one state (07.4b).
4. **Money flows x every configured currency.**
5. **One legacy-data cell** - a row created before the change (old shape, nulls, missing new
   columns).
6. **Browser-made media/files x every format the client can send** (lens 32) - one synthetic
   fixture per container/codec/frame-size the FE mime list allows, through the real server function.
   Oracle: output exists, plays, same duration as input. Real Safari/iPhone is L3; synthetic is L1.

## Fixtures to set up once per project

- One user per role per account type, in **two separate tenants** (needed for 08-security-pass).
- One record of each main entity in each state of its lifecycle.
- One legacy row per main entity (copied shape from before recent migrations).
- One media fixture kit (made with the project's own ffmpeg): normal webm, odd-size webm, audio-only,
  Safari-style fragmented MP4 split into timeslices, 4:4:4 colour.
- Name everything with the seed prefix.
- Prefer seeding through the product API/UI. Raw INSERTs can create states the product never
  writes; any finding that rests on a raw-seeded row needs the 06 #3 provenance check.
- Reusing rows from an earlier run? Record which run made them and how (API or raw INSERT).

## Coverage map (mandatory in run-report.md)

Rows = flows in scope. Columns = matrix cells chosen. Each cell holds one mark:

| Mark | Meaning |
|---|---|
| `L3` / `L2` / `L1` | ran, highest proof reached |
| `L0` | code-read only |
| `-` | not run, reason in the notes column |
| `X` | ran, bug found (ticket ref) |

Example:

| Flow | normal/admin | mini/admin | full/client_scoped | full/client_contact | 390px | notes |
|---|---|---|---|---|---|---|
| Pause job | L2 | L2 | X #1671 | L2 | L3 | |
| Copy job | L2 | L0 | - | - | - | client roles cannot copy (spec) |

The map makes uneven coverage visible. A reviewer should see at a glance what was **not** tested.
