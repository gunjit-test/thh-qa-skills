# Mode: feature - deep audit of one feature or a spec

Goal: exhaustively test one feature area (or compare a spec document to the product), including
flows nobody changed recently.

## Inputs

Feature name, or a spec/PRD/PDF path, plus the account types and roles that should have it.

## Steps (core loop deltas)

1. **Model the feature** - entities, states, transitions, roles, surfaces, side effects, money,
   AI calls. Draw the state machine in plan.md (text table is fine).
2. **Spec diff** (if a spec is given) - for every spec line: implemented / different / missing /
   extra-in-product. Differences are bucket D (product question) unless the spec is unambiguous.
3. **Scope** - 01 over the whole feature, not a diff.
4. **Lens + matrix** - every pattern in 02; full role list; every account type; every viewport for
   UI. Expect 30-150 cases; use parallel finder agents by sub-flow.
5. **Mid-flight changes** - for every long-running object (job, interview, invite, payment),
   change its parent while it is in progress: pause, delete, edit, reassign, change currency or
   location, switch workspace. This class is routinely under-tested.
6. **Passes** - 07/08/09/10 are expected to apply; justify any "not applicable". Run the full
   product-gap catalog (method/12) on every journey step.
7. **Verify / report / exit gate** - as core loop. Coverage map is the main deliverable.
