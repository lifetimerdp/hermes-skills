# Plan — <name>

Derived from `docs/product.md`. One row per task. A task without a re-runnable verify command is not a task.

Levels: T1 = pure logic unit check · T2 = build + script gate (CI or local) · T3 = on-device/human check.
Verify: `local` (command here) or `ci` (workflow run to wait for → record URL in verify.md).

| # | Task | Covers | Level | Verify command | Done when |
|---|---|---|---|---|---|
| 1 | <task> | C-DATA-LOCAL | T1 | `<command>` | <observable result> |
| 2 | <task> | C-UI-MOBILE | T2 | `ci: <workflow>` | run green |
| 3 | <task> | C-DIST-OFFSTORE | T3 | <manual step for the owner> | owner confirms |

## Decisions

ADR entries go to `docs/decisions.md` (use `templates/adr.md`). Spikes: throwaway code only, result written here, spike deleted before G3.

## Order and stop point

1. <…>
2. <…>

Not in this plan (see non-goals): <…>
