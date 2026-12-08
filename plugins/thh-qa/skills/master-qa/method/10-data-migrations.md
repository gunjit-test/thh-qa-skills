# 10 - Data and migrations

Run whenever the scope includes a migration, a backfill, a model/column change, or a change in how
existing data is read.

## Migrations

1. **Chain health** - single head; no two migrations with the same parent; release branch order
   matches dev; every migration referenced by code is in the branch that ships.
2. **Apply on prod-shaped data** - a scratch DB restored from a masked snapshot or a seeded copy
   with realistic volume and legacy rows. Record duration and any lock-heavy operations.
3. **Down / rollback** - does downgrade work, or is it explicitly one-way and documented?
4. **App on old schema** - if BE can deploy before the migration runs (deploy skew), does it crash?
5. **Applied at all** - after deploy, confirm the target env is at the expected revision.

## Backfills

- Idempotent: run twice, same result.
- Restartable: kill midway, rerun, no duplicates or gaps.
- Covers nulls, legacy shapes, soft-deleted rows, and rows in every tenant.
- Counters/denormalized copies recomputed and checked against a live count.

## Legacy data cases (pattern 12)

For each main entity touched: open, edit, export, and AI-summarise one row created **before** the
change. Old rows missing new fields must render and save without errors or silent data loss.

## Data integrity probes

- Orphans after delete/archive (children pointing at nothing).
- Duplicate rows where one was expected (same person twice, same booking twice).
- Stored derived values vs recomputed values (drift = stale cascade, pattern 19).
