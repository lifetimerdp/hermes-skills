---
name: android-app-quality
description: Use for QA, QC, or testing of any Android app change.
---

# Android App Quality — QA · QC · Test Engineering

Universal rules for any Android app, any owner, any change. Three lenses, in this order: **QA before code → Test Engineering during code → QC before saying "done"**.

Last reviewed: 2026-12-23. Re-review when `targetSdk` changes or by 2027-06 (see `references/governance.md`).

## The three lenses

| Lens | Question | Owns | Reference |
|---|---|---|---|
| QA (process) | Are we working in a way that cannot produce the defect? | contract, replace-not-add, deletion, file ceilings, feature map, waivers | `references/qa-process.md` |
| Test Engineering (bridge) | Can this be proven by a machine, and is that proof wired into the daily flow? | testable design, test layers, CI gate, regression tests | `references/test-engineering.md` |
| QC (product) | Does the built artifact match the request, with nothing old left behind? | diff inspection, UI defect checklist, data safety, evidence report | `references/qc-product-checks.md` |

## Rules (cite the ID in the contract and the report)

Each rule names its enforcement. A rule with no enforcement is a note — do not add one without it (G-1).

**QA — process**

1. **QA-1 Replace, never stack.** A new control or logic for a task that already has one deletes or replaces the old one in the same commit. Two controls for one task is a defect, not a preference.
2. **QA-2 No contract, no code.** Fill `templates/change-contract.md` first: goal, old → new, files allowed, acceptance, not-touched. Ambiguity is decided by the owner (numbered options); record the answer.
3. **QA-3 Delete in the same commit.** Old paths, dead private functions, unused helpers, superseded screens go with the change that supersedes them, never "later".
4. **QA-4 One writer per file, atomic change.** Parallel subagents get disjoint files. One task lands as one reviewable commit.
5. **QA-5 Size ceiling 400 lines.** A screen file over the ceiling is split before the next feature lands in it. *Enforced: script `big_file`, ratchet, blocking in CI.*
6. **QA-6 Reuse before writing.** Material 3 widgets (`FilterChip`, `SegmentedButton`, `NavigationBar`, `TopAppBar`, `AlertDialog`, `ModalBottomSheet`) and existing project symbols come before any new helper.
7. **QA-7 Feature map in the same commit.** `docs/features.md` (from `templates/features.md`): one row per user-visible task, edited on replacement, deleted on removal — never a second row for the same task.
8. **QA-8 Deviation is written, dated, and approved.** Any rule skipped needs a waiver row in `docs/quality-ledger.md` (rule ID, reason, owner approval, expiry, exit plan). No silent exceptions.

**Test Engineering**

9. **TE-1 Testable by design.** Core logic is pure Kotlin (no `android.*`, clock passed in); data layer works over a directory/File so fakes are trivial.
10. **TE-2 Every bug fix lands with a failing test that reproduces it**, same commit.
11. **TE-3 Every acceptance statement maps to a test name or an explicit phone check.**
12. **TE-4 Tests are deterministic.** No real clock, network, or sleep; fixed seed; no shared static state without reset. A flaky test is fixed or deleted, never retried into green.
13. **TE-5 The CI gate blocks.** Unit tests, lint, APK build, and the mechanical check fail the run. No `|| true`. *Enforced: `templates/android-ci.yml`.*
14. **TE-6 No test-only branches in production code.**

**QC — product**

15. **QC-1 Evidence before "done".** Tests run, lint clean, APK built (CI link), diff read. Anything not run is reported as "not checked", never implied.
16. **QC-2 Read the deletions, not only the additions.** The contract's old element must appear as removed lines; diff stats must show the replacement.
17. **QC-3 Walk the checklists** for every touched screen (`references/qc-product-checks.md`) and the risk checklist when a risky area is touched (`references/android-risk-checklist.md`).
18. **QC-4 Report in plain language**: what changed, what was removed, evidence, what only the owner's phone can confirm.
19. **QC-5 State the blind spot.** Green unit tests say nothing about UI unless UI tests ran.

**Governance — keeps the skill from rotting**

20. **G-1 No rule without enforcement.** Every rule maps to the script, CI, a template field, or a named checklist question. The enforcement map is in `references/governance.md`.
21. **G-2 Rule changes go through a reason.** Edit + CHANGELOG entry + why (incident or evidence). Breaking changes bump the major version in `CHANGELOG.md`.
22. **G-3 Staleness is checked.** No hardcoded library versions in rules or templates; re-review by the date above or when `targetSdk`/AGP changes. Outdated rules are corrected, not kept for history.
23. **G-4 A recurring defect becomes a rule or a stronger check** (see defect log in `references/governance.md`).
24. **G-5 Official Android guidance wins** on conflict. This skill owns *process*, not the Android documentation.

## Run the mechanical check every change

```bash
python3 scripts/check_android_quality.py <project_root>              # fail on NEW findings
python3 scripts/check_android_quality.py <project_root> --init-baseline   # once, on adoption
python3 scripts/check_android_quality.py <project_root> --update-baseline # only shrinks
```

Reports: files over the ceiling, dead private declarations, duplicate top-level function names. The baseline `.quality-baseline.json` is a ratchet: it may only shrink, so existing debt can be paid down but never added to.

## Working loop

1. **QA**: fill the contract. Name the old element replaced (file + symbol). No old element? Write "add only, because …".
2. **TE**: failing test or check first; keep logic testable off-device.
3. **Code**: smallest change that satisfies the contract; feature map updated in the same commit.
4. **QC**: run the script, read the diff for deletions, walk the checklists, report to the owner.

## Pitfalls

- More subagents does not fix quality; splitting by "aspect" on the same file creates conflicts. Split by file; give each the full context including existing symbols to reuse.
- Restyling/"redesign" is where stacking happens most: require an explicit old → new element list before starting.
- A second helper with the same name in another file compiles fine and forks behaviour silently.
- On a weak host (1 vCPU, 2 GB) never run Gradle locally: build and test in GitHub Actions, write code locally. Report the run link.
- A waiver without an expiry is a permanent hole.

## Fit per project (do not force)

Rules assume a native Android app, Compose UI, tests in CI. For View/XML, KMP, or generated code: keep the process rules and record in the contract which mechanical rule does not apply, as a waiver (QA-8). Start with `references/adoption.md` when applying this skill to an existing project.

## Supporting files

- `references/qa-process.md` — contracts, feature map, structure rules, delegation brief, review gate, waivers.
- `references/qc-product-checks.md` — diff inspection, UI/data/permission checklists, report format.
- `references/test-engineering.md` — testable design, layers, Compose UI test, CI wiring, anti-flake rules.
- `references/android-risk-checklist.md` — ranked risk checklist (process death, security, permissions, Room, WorkManager, Compose perf, R8, a11y, Play policy) + test doubles.
- `references/governance.md` — rule lifecycle, enforcement map, defect feedback loop, staleness review.
- `references/adoption.md` — first-week steps on an existing project + retrofit of debt.
- `templates/change-contract.md` — fill before coding.
- `templates/features.md` — feature map starter.
- `templates/quality-ledger.md` — waiver and defect log starter.
- `templates/android-ci.yml` — GitHub Actions gate: mechanical check, unit tests, lint, APK.
- `scripts/check_android_quality.py` — mechanical checks (stdlib only, read-only).
- `scripts/selftest.py` — proves the script's detection and ratchet still work.
- Related skills: `android-app-delivery`, `requesting-code-review`, `systematic-debugging`, `test-driven-development`.
- Upstream: https://github.com/android/skills (official), https://github.com/skydoves/android-testing-skills, https://github.com/skydoves/compose-performance-skills.
