# Changelog

Format: `Added/Changed/Removed/Fixed <ID or file> — reason`. Rule changes bump
the version: adding/clarifying = minor, removing/reversing a rule = major
(governance.md §1).

## 0.3.0

- New `software-development/software-factory` skill: 7-gate SDLC (intent, plan, spike?, build, verify, review, audit), capability catalog C-*/B-* with decision rules DR1-DR18, 14 archetype profiles, four gate templates, and a read-only stdlib checker (`scripts/check_factory.py`, `--claim-done`) with its own self-test.
- Hand-off rule: on Android, `software-factory` owns the gates and `android-app-quality` owns the Android rules; no duplication.
- README: `software-development/` is no longer "empty until first skill"; tap entry and install command added.

## 0.2.0

- Repo renamed `hermes-skills`; layout one folder per category; private project notes moved out of the repo; `skills.sh.json` groupings + tap entry for `mobile-development/`.

## Unreleased

- Repo history rewritten to drop one project's private notes; `android-app-delivery` stays generic.

- Renamed repo `hermes-android-skills` to `hermes-skills`; it holds every category, not only Android.

- Changed layout `skills/<slug>/` to one folder per category: `mobile-development/android-app-quality/`, `mobile-development/android-app-delivery/`. README install commands use `--category mobile-development`; `hermes skills tap add` cannot point at a nested path, so a tap needs one `taps.json` entry per category.
- Added `skills.sh.json` groupings so the tap surfaces the `mobile-development` pill.
- Added `mobile-development/android-app-delivery` (was profile-only): stack choice, VPS feasibility probes, delivery path, reviewing other AI plans.

- Added QA-8, G-1..G-5 — rules for waivers, enforcement map, staleness review,
  defect feedback loop, conflict with official docs.
- Added `references/governance.md`, `references/adoption.md`.
- Added `scripts/selftest.py` — proves detectors and ratchet; audits that every
  rule ID has an enforcement row and every file named in SKILL.md exists.
- Added ratchet `.quality-baseline.json` (`--init-baseline` / `--update-baseline`)
  so existing debt is allowed but new debt is blocked.
- Added `android_in_core` detector (TE-1).
- Added ID scheme (`QA-`, `TE-`, `QC-`, `G-`) so rules can be cited in contracts
  and ledgers.
- Removed the claim in the CI template that the quality check is advisory
  (`|| true`) — TE-5 now blocks.
- Added `references/android-risk-checklist.md` — top Android risks and test doubles.
- Added "Fit per project" section — rules are not forced onto non-Compose or
  non-native projects without a recorded waiver.
- First public version: 0.1.0.
