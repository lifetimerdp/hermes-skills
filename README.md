# hermes-skills

Skills for Hermes Agent, one folder per category. Two categories today: `mobile-development` (Android app quality + delivery) and `software-development` (7-gate software factory).

Version 0.3.0 · MIT · see `CHANGELOG.md` for rule history, `mobile-development/android-app-quality/references/governance.md` for how rules are added, changed, and retired.

## Layout

One folder per category. A category folder exists only once it has a skill.

```
mobile-development/        Android / iOS app building
  android-app-quality/     QA · QC · Test Engineering rules for any Android app change
  android-app-delivery/    planning and delivering an Android app for a non-coder owner
software-development/      building software in general
  software-factory/        7-gate SDLC orchestrator: intent, plan, build, verify, review, audit
```

Each skill is `SKILL.md` plus optional `references/`, `templates/`, `scripts/`.

## Categories

| folder | what goes in it |
| --- | --- |
| `mobile-development/` | building Android / iOS apps: quality rules, delivery for a non-coder owner |
| `software-development/` | building software in general: software factory / SDLC field guide and its capability catalog, archetype profiles, gate templates, artifact checker |

Rules for this repo:

- One folder per category at root; one folder per skill inside it. A category folder appears with its first skill; never nested deeper than category/skill.
- Builtin Hermes skills are not copied here (no duplicate, no drift). For `software-development` those are already builtin: `codebase-inspection`, `dogfood`, `github`, `requesting-code-review`, `simplify-code`, `spike`, `systematic-debugging`, `test-driven-development`. Only non-builtin skills live in this repo.
- Every category's skills are listed in `skills.sh.json` so the tap groups them by pill.
- A new skill folder must contain `SKILL.md` with `name` + `description` (<=60 chars) in frontmatter.
- No private project data in this repo: no project/app names, broker or data-source names, symbol lists, phone budgets, file paths to plans, or anything about a specific client/user project. Skills stay generic; project notes live privately (`~/.hermes/private/<project>/`).

## Install one skill

```bash
hermes skills install lifetimerdp/hermes-skills/mobile-development/android-app-quality --category mobile-development
hermes skills install lifetimerdp/hermes-skills/mobile-development/android-app-delivery --category mobile-development
hermes skills install lifetimerdp/hermes-skills/software-development/software-factory --category software-development
```

`--category` installs into `~/.hermes/skills/<category>/<skill>/`, which is where Hermes groups skills by heading.

## List the whole repo at once (tap)

Hermes taps walk ONE level under the tap path, so each category needs its own entry. `hermes skills tap add` writes only the default `skills/` path, so add the entries by editing `~/.hermes/skills/.hub/taps.json`:

```json
{"taps": [
  {"repo": "lifetimerdp/hermes-skills", "path": "mobile-development/"},
  {"repo": "lifetimerdp/hermes-skills", "path": "software-development/"}
]}
```

A `skills.sh.json` at repo root is also read by Hermes for category pills:

```json
{"groupings": [{"title": "mobile-development", "skills": ["android-app-quality", "android-app-delivery"]}, {"title": "software-development", "skills": ["software-factory"]}]}
```

## `mobile-development/android-app-quality`

1. Read `SKILL.md` — 24 rules, each with an enforcement.
2. New to an existing project? Follow `references/adoption.md` (baseline + CI gate first, then debt).
3. Every change: contract (`templates/change-contract.md`) → test → code → run `scripts/check_android_quality.py` → report.

Self-check of the skill itself:

```bash
python3 mobile-development/android-app-quality/scripts/selftest.py
```

Runs the detectors on throwaway projects, proves the ratchet blocks new debt, and audits that every rule ID in `SKILL.md` has an enforcement row and every named file exists. Run it before every release.

## `mobile-development/android-app-delivery`

Use when the owner does not code and the work runs on the Hermes VPS (1 vCPU, 2 GB RAM, no Android Studio): stack choice, feasibility probes, GitHub Actions build path, reviewing plans written by other AI tools.

- `templates/android-ci.yml` — GitHub Actions starter: JDK 21, unit tests, lint, debug APK artifact

## `software-development/software-factory`

Use when building, changing or shipping software of any kind. Seven gates (intent → plan → spike? → build → verify → review → audit) with rules for skipping a gate openly, deterministic tests, CI when the host can't build, and a no-self-review check.

- `references/capabilities.md` — capability catalog (C-* / B-*), decision rules DR1–DR18, baseline
- `references/profiles.md` — 14 archetypes (static site, SaaS, offline mobile, CLI, AI app, analytics, …) each with starting capabilities and build order
- `templates/{product,plan,adr,verify}.md` — per-gate artifacts
- `scripts/check_factory.py <project>` — checks artifacts are filled, statuses valid, DR conflicts flagged; `--claim-done` also requires every gate PASS with evidence, and the full-mode audit answered

Self-check: `python3 software-development/software-factory/scripts/selftest.py` (stdlib only). It pairs with `android-app-quality` on Android projects — that skill owns the Android rules, `software-factory` owns the gates.

## What this repo is not

It owns *process* and *checks*, not Android documentation. For platform detail defer to https://github.com/android/skills and developer.android.com.

## References used to build it

- https://github.com/android/skills — official Google skills (performance, testing setup, R8, security, play policy)
- https://github.com/skydoves/android-testing-skills — 54 testing skills (Compose test, JVM, instrumentation)
- https://github.com/skydoves/compose-performance-skills — Compose stability and measurement
- https://github.com/almasumdev/awesome-mobile-agent-skills — cross-platform mobile QA process
- Hermes skill docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
