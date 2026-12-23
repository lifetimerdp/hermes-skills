---
name: software-factory
description: Use when building or shipping an app, service or feature.
---

# Software Factory — 7-gate SDLC orchestrator

Prevents "prototype-asal-jadi": code first, fix on error, claim done when it looks like it works.

**Modes.** *lite* — default for one feature, a fix, or a project under ~20 source files: G0 → G1 → G3 → G4 → G5. *full* — new product shipping to users, or a "production-ready" claim: G0 → G1 → G2? → G3 → G4 → G5 → G6. Unsure: lite.

Never write implementation code before `docs/plan.md` exists on disk. Never say done without G4 evidence on disk.

## Gates (in order)

| Gate | Do | Pass condition | Artifact |
|---|---|---|---|
| G0 INTENT | choose one archetype, select capabilities from `references/profiles.md` + `references/capabilities.md` | every capability has status + reason; non-goals listed | `docs/product.md` |
| G1 PLAN | split into tasks; each has acceptance + verify command + test level T1–T3 | every task has a re-runnable verify | `docs/plan.md` |
| G2 SPIKE | only for a genuine unknown; throwaway code | chosen path written into the plan; spike code deleted | `docs/plan.md` |
| G3 BUILD | failing test first, smallest change, one commit per task | RED run shown before GREEN | `docs/verify.md` |
| G4 VERIFY | run every verify command, capture its output | all PASS; a `ci` check records the run URL | `docs/verify.md` |
| G5 REVIEW | fresh-context subagent that wrote none of the code | findings fixed or waived with a reason | `docs/verify.md` |
| G6 AUDIT | full-mode checklist below | every line answered | `docs/verify.md` |

A check is real only if it can be re-run from a command printed in the plan, or from a CI run URL.

## Hard rules

- H1 No implementation code before G1 is written.
- H2 No "done" without captured G4 output and the G5 record.
- H3 No self-review: G5 needs a fresh subagent.
- H4 Failing test first for logic; tests deterministic — no real clock, network, or sleep.
- H5 No secrets, tokens, or keys in code, logs, or commits.
- H6 Same test still failing after two fix attempts → stop, return to G1, re-plan. No blind patching.
- H7 Ambiguity that changes scope or architecture → ask the owner (numbered options, recommendation first) before G1 closes; at most 3 questions per gate.
- H8 A skipped gate is written in `docs/verify.md` with its reason. A silent skip fails the gate.
- H9 If this host cannot build or test (weak VPS, Android without SDK), the verify is type `ci`: push, wait for the run, record the URL. Never drop verification; never run a 2 GB-RAM-unfit build locally.
- H10 Don't load the reference files before G0; read them once per project.

## G6 checklist (full mode)

1. Every capability marked `required` has evidence it works, not only that it compiles.
2. Error path: bad input, offline, missing permission — each handled or declared out of scope.
3. Data: user data survives restart; anything that cannot be regenerated has a tested restore (`B-BACKUP-DR` in the product doc or a written waiver).
4. Privacy/security items from the product doc answered; secrets never committed.
5. Revert path exists (tag, rollback, or "delete the file" for a local tool).
6. Install/run instructions in the README, tested from a clean state.
7. Known gaps listed in plain language for the owner, with what only the owner's device/account can confirm.

## Loop

1. **G0** — fill `templates/product.md`; cite DR ids for every `required` and every `not_needed` that DR covers.
2. **G1** — fill `templates/plan.md`; record decisions in `templates/adr.md` → `docs/decisions.md`.
3. **G3** — per task: test fails → minimal code → passes → `docs/verify.md` row; commit per task.
4. **G4/G5** — run the script, capture output; hand a fresh subagent the diff, contract, and evidence to review.
5. **Report** — what changed, what was removed, evidence, what was not checked.

## Mechanical check

```bash
python3 scripts/check_factory.py <project_root>                 # artifacts are complete and filled
python3 scripts/check_factory.py <project_root> --claim-done    # additionally: every verify PASS + review pass
```

The script is stdlib-only and read-only. `scripts/selftest.py` proves its checks still fire.

## Target is Android?

Also load `android-app-quality` at G3: its rules (replace-never-stack, delete in same commit, 400-line file ceiling, feature map) and its `check_android_quality.py` gate are the Android enforcement layer of G3/G4. Do not restate those rules here.

## Supporting files

- `references/capabilities.md` — capability catalog (C-* and B-*), decision rules DR1–DR18, non-negotiable baseline.
- `references/profiles.md` — archetypes P1–P14 with starting capabilities and build order.
- `templates/product.md`, `templates/plan.md`, `templates/adr.md`, `templates/verify.md` — gate artifacts.
- `scripts/check_factory.py` — artifact check; `scripts/selftest.py` — its self-test.

## Pitfalls

- Gates are pass/fail, not prose. A plan task without a re-runnable verify is not a task.
- Do not scaffold "for later": a capability with no requirement is `not_needed`, not "recommended for future".
- Dropping an architectural layer the product needs (e.g. local data store) to keep it "lightweight" is the commonest miss; check DR2 before choosing `not_needed`.
- Cheapest check that could fail wins: unit test before integration test, script before LLM review.
- On a weak host, several small commits with a CI run each cost minutes; batch a task into one push, but one task per commit.
