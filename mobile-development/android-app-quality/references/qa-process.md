# QA — Process rules (prevent the defect)

QA owns *how the work is done*. A change that follows these rules cannot silently stack a new feature on top of an old one.

## 1. Change contract (before any code)

Fill `templates/change-contract.md` and keep it in the task description / PR body. Minimum fields:

```
Goal:            one user-visible sentence
Old → new:       element(s) removed or replaced, with file + symbol/line when known
Files allowed:   explicit list; anything else needs a reason in the report
Acceptance:      2–4 machine-checkable or phone-observable statements
Not touched:     behaviour that must stay identical (regression surface)
Checks:          test names or script + the screen/flow to inspect
```

Rules:
- If the request is ambiguous (look, wording, which behaviour wins), ask with numbered options (A/B/C…) and a recommendation; record the chosen letter in the contract. Only the owner's answer decides.
- If "Old → new" is empty while a control for the same task exists, the contract is wrong: go find the old one first (`grep` the label, check `docs/features.md`, open the screen file).
- A "redesign" is a list of old → new pairs, not a mood. No list, no start.

## 2. Feature map — `docs/features.md`

One row per user-visible task, per screen. Updated in the same commit as the code.

```
| Screen | Task (what the user wants) | Control | File |
|---|---|---|---|
| Data | Download a month range | UnduhCard | ui/DataScreen.kt |
| Data | Save a backup | BackupCard | ui/DataScreen.kt |
```

Rules:
- One task = exactly one row = exactly one control. Two controls with the same Task column is a defect.
- Changing a control edits its row; removing a control deletes its row. Never append a second row for the same task.
- Reviewing a change: diff of the feature map must show the replacement, not only an addition.

## 3. Structure rules (Android / Kotlin)

- Package split by responsibility: `core/` (pure logic, no `android.*` imports), `data/` (IO, storage, network), `ui/` (screens) + `ui/components/` (shared composables).
- One screen file = one screen. Ceiling ~400 lines; split by card/section before adding the next feature. Shared pieces (`Chip`, `Fold`, section headers) live in `ui/components/` and use Material 3 widgets underneath where one exists.
- State: screen state in a state holder / plain data class; composables take state + callbacks. No business logic inside composables (keeps them testable and prevents two copies of the same computation).
- Labels the user reads: one source per label if reused (constant or `strings.xml`); identical buttons with different wording for the same action are a defect (pick one wording, delete the other).
- Dependencies: stdlib + platform + already-installed libraries first. A new library needs a stated reason (size, licence, maintenance) and the owner's awareness if it costs anything.

## 4. Delegation (leader → subagent) — the brief must contain

1. The filled contract (goal, old→new, acceptance, not-touched).
2. Files the subagent may edit, and that it is the only writer on them.
3. Existing symbols to reuse: names + files (`Chip` in ui/components/Chip.kt, `MonthField`, …). "Do not create a helper if one already does the job."
4. What to delete, explicitly.
5. How to verify: the exact test command or the script; the output to return (diff summary + test results + anything not verified).
6. Rule: if it finds a duplicate of what it is building, it replaces it and says so in its summary.

Subagent summaries are self-reports: the leader checks the diff (`git show --stat`, list of files, removed lines) before accepting.

## 5. Review gate (leader, before commit/PR)

- [ ] Diff stats show deletions matching the replaced element (not only `+` lines).
- [ ] `python3 scripts/check_android_quality.py <root>` clean or justified.
- [ ] `docs/features.md` updated with the replacement.
- [ ] No new helper duplicating an existing name (script) or an existing Material 3 widget.
- [ ] Tests for the acceptance statements exist and were run; failures are reported, not hidden.
- [ ] Commit message states outcome and what was removed/replaced (`ganti`, `hapus`, `→`), not only "tambah".
- [ ] Owner-facing report says what was removed as clearly as what was added.

## 6. When a bug arrives anyway

Use `systematic-debugging`: reproduce → root cause → fix → regression test in the same change → note in the feature map if the task changed. Never patch by adding a parallel path next to the broken one; fix or replace the broken path.
