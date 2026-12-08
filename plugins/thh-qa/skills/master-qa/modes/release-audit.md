# Mode: release - release branch vs integration branch

Goal: decide whether this release is safe to ship and list blockers.

## Inputs

Release ref (branch/PR) and the integration ref it was cut from (dev). Also the current
production ref if known.

## Steps (core loop deltas)

1. **Preflight** - SHAs for release, dev, prod. Separate scratch DB built at prod revision, then
   migrated to release revision (tests the real upgrade path).
2. **Scope**
   - `prod..release` = what ships. Group into flows.
   - **Omitted fixes:** tickets QA-passed on dev whose commits are not in release. List each with
     ticket id. Each is a potential blocker if the bug is live in prod.
   - **Extra commits:** in release but not on dev (hotfix drift).
   - **Migration chain:** single head, same order as dev, all referenced revisions present
     (10-data-migrations).
   - **FE/BE skew:** FE calls an endpoint or field that release BE does not have, or the reverse.
3. **Lens + matrix** - cover every shipped flow x every account type at L2 minimum. Run the
   top-10 business flows end to end (smoke) even if untouched.
4. **Hunt / passes / verify** - as core loop. 09-integrations L4 is required for any money or email
   path in the release. Origin check (06) baseline = prod SHA: a bug that is PRE-EXISTING in prod
   is not a release blocker by itself, but list it under "Ship with known issues".
5. **Report** - findings split into **Blockers** (critical/major in shipped code, omitted fix for a
   live critical, broken migration), **Ship with known issues**, **Post-release follow-ups**.

## Exit gate extra

Release verdict line: `SHIP` / `SHIP WITH KNOWN ISSUES (list)` / `DO NOT SHIP (blockers)`. The user
makes the final call; the skill only recommends.
