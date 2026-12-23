---
name: android-app-delivery
description: Use when planning/building an Android app for a non-coder.
---

# Android App Delivery (non-coder owner, weak VPS)

Use when the user wants to design, review, or build an Android app, does not code, and the work happens on the Hermes VPS (1 vCPU, 2 GB RAM, no Android Studio). The user's only hands-on step is installing an APK on their phone.

## Always-on rules

- Reply in the user's language (Indonesian for this user), plain words, short. Number every decision question (A, B, C…) so the user can answer with letters; put your recommended option first and say why in one line.
- Every factual claim in a reply must come from a command actually run this session (package availability, disk space, reachable URL). Never present an unverified number as fact — mark plan numbers as "klaim belum dicek".
- Treat any plan, benchmark, or "test passed" coming from another AI tool as unverified until re-probed. Fabricated throughput and RAM numbers are common; never reuse them.
- State non-free items early: Play Store is $25 one-time; sideload APK is free. "Gratis" requirements must be checked against every tool proposed (CI minutes, emulator, backend, crash reporting).
- Do not attempt a local Gradle build on 1 vCPU / 2 GB: Gradle + Kotlin daemon wants 2.5–4 GB and the build takes 10–20 min. Code is written on the VPS and built in GitHub Actions.

## Choosing the stack

Default recommendation: **Kotlin + Jetpack Compose (Material 3)**, native Android.

| Option | Why pick / avoid |
|---|---|
| Kotlin + Compose | Fastest startup, smallest APK (~3–8 MB), no runtime bridge, full free tooling |
| Flutter | Fine but ships an engine (~10 MB+) and needs a second toolchain |
| Expo / React Native | Good for CRUD over APIs; heavier, EAS free tier queues |
| PWA + TWA / Capacitor | Only when the app is content/webview; native features are limited |

Do not lock the stack in the abstract: re-check the user's constraints (free, fast, light, good-looking) and say which requirement each choice satisfies.

## Feasibility probes (run before promising anything)

Batch these in one turn; they are cheap and save re-planning:

```bash
nproc; free -h; df -h /home
ls -l /dev/kvm && test -r /dev/kvm && echo KVM_OK || echo KVM_NO_ACCESS
command -v java gradle adb; node -v
apt-cache policy openjdk-21-jdk-headless android-sdk
apt-get --print-uris -y install <pkg> | grep -E '^Need|^After'   # size before install
curl -sI -m 10 <sdk-or-data-url> | head -3                        # reachability
```

Notes:
- Android SDK from Debian apt (android-sdk 28.x, build-tools 29.x) is too old for current AGP — do not build on it.
- Check reachability of both the SDK host and any data host the app needs before designing server-side downloads; if a host is blocked from the VPS, design the download to run inside the app on the phone and say so.
- Sudo here is restricted to `sudo -n hermes-root <cleanup|update|upgrade|install <pkg>|restart-9router>`; JDK via `sudo -n hermes-root install openjdk-21-jdk-headless` works without a password.

## Delivery path

1. Write code and tests on the VPS; repo on GitHub; `templates/android-ci.yml` is the starter workflow (unit test + lint + debug APK artifact).
2. Public repo → GitHub Actions minutes are free; private repos get 2,000 min/month.
3. Instrumented/UI tests run in CI with `reactivecircus/android-emulator-runner` (CI runners have KVM; the VPS does not).
4. User installs the APK from the Actions artifact (sideload) and reports what they see.

## Reviewing a plan written by another AI

Split the document into three visible lists before discussing anything:
1. **Product principles worth keeping** — invariants like "no look-ahead", "unmeasured cost is written 'not computed', not guessed", "same input → identical output", "data/cache/temp separated". Explain each in one sentence; these survive a rewrite.
2. **Unverified technical claims** — benchmark numbers, "X never installs on Y", architecture locked by a prior tool. Mark them for re-selection, not for reuse.
3. **Process artifacts** — roles, report formats, gates that only existed for that other tool.

Then ask at most ~6 lettered decision questions covering: architecture/direction, data scale, who builds, scope of first milestone, UI direction. Recommend one option per question. Do not start building until the user has answered.

Also check data-volume arithmetic before agreeing to "N years of tick data on phone": 15 years × 2 symbols of FX/metal tick data is roughly 1–2 billion ticks → tens of GB even compressed. Ask for the phone's free space and offer tick-for-recent + bars-for-history if it does not fit.

## Pitfalls

- Don't confirm a plan just because it is detailed and well structured: 99 features and 10 stages is a red flag for a first-time builder, not proof of quality. Recommend a small provable first milestone.
- When the user says the plan is "asal-asalan", check what they actually distrust (usually unverifiable claims); keep the good principles and explicitly say which numbers are discarded.
- Block-based visual rule builders (Blockly) are heavy for a phone screen; for laypeople prefer phrase/sentence-style rule composition (e.g. "if price rose from the previous bar and volume is above its average, alert me") — type errors disappear and it fits a phone.
- A rolling window that includes future data collection (history N years + auto-download going forward) must be confirmed with the user: auto-download happens in-app daily/weekly as new ticks arrive, not from pre-existing data.

## Supporting files
- `templates/android-ci.yml` — GitHub Actions starter: JDK 21, unit tests, lint, debug APK artifact.
- Private project notes are kept OUT of this repo: one project's decisions, broker names, symbols, and budgets belong in a private file (e.g. `~/.hermes/private/<project>/`), never in a public skill. This skill stays generic.
