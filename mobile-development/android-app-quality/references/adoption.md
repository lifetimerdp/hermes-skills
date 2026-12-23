# Adoption — using the skill on an existing project (first week)

Existing projects have debt. The goal is to stop new debt first, pay old debt
slowly, never block delivery on a rewrite.

## Day 1 — make the gate real

1. Copy `templates/android-ci.yml` into `.github/workflows/`, drop any `|| true`.
2. Run `python3 scripts/check_android_quality.py . --init-baseline` and commit
   `.quality-baseline.json`. From then on the check fails only on **new**
   findings; the baseline may only shrink (`--update-baseline`).
3. Write `docs/features.md` from `templates/features.md` by reading each screen
   file once: every user-visible task gets one row. This is the map that exposes
   stacked controls. Where two controls do the same task, mark the row
   `DUPLICATE` — do not fix in the same pass.

## Week 1 — stop the bleeding and clean the worst spot

4. Every new task uses the change contract. Nothing else changes.
5. One cleanup task per week, ordered by damage: duplicate controls → screens
   over the line ceiling → dead private code → duplicate function names. Each
   cleanup is its own contract ("old → new") with a ratchet baseline shrink.
6. Create `docs/quality-ledger.md` from `templates/quality-ledger.md`; record
   any rule skipped during adoption as a waiver with expiry.

## Rules that only apply after the project is green

- TE-2 (a regression test per bug fix) starts immediately.
- TE-5 (blocking CI) starts immediately.
- QA-5 splitting of big files is ticketed debt until the first split lands; it
  cannot be waived for *new* files or for *added* logic in an existing file.

## Do not

- Rewrite the whole app to fit the skill.
- Waive a rule "until next quarter" without a row and an owner name.
- Raise the baseline. Never.
