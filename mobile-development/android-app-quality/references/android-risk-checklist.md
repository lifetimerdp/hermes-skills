# Android risk checklist — what to check, ranked by damage

Use during QC when the touched screen or layer involves the topic. Mark each
item *checked in code*, *tested*, or *only phonable*. Full-depth rules live in
`android/skills` (Google) and `skydoves/android-testing-skills`; this file is the
floor, not a replacement.

1. **Process death / state restore** — `remember` alone dies with the process;
   screen state that must survive goes to `rememberSaveable` / `SavedStateHandle` / store.
   Rotate + "Don't keep activities" is the check.
2. **Security manifest** — `android:exported` explicit on every component;
   `allowBackup` decided; cleartext HTTP off (`networkSecurityConfig`); secrets
   not in source or APK; `FileProvider` paths narrow.
3. **Permissions flow** — explain before asking (rationale), handle "don't ask again"
   (send to Settings), handle revoked in the middle of a session, never loop a request.
4. **Database (Room)** — migration test per version; `fallbackToDestructiveMigration`
   forbidden in release; writes in transaction; indices for queried columns.
5. **Background work (WorkManager)** — constraints set, worker idempotent, no
   unbounded retry, result observed; test with `WorkManagerTestInitHelper`.
6. **Compose performance** — stable params / immutability, `key` and
   `contentType` on `LazyColumn` items, no work in composition, `derivedStateOf`
   for derived values, measure before/after rather than guessing.
7. **State & events** — state hoisted, one source of truth (ViewModel/StateFlow),
   `collectAsStateWithLifecycle`, one-shot events through a channel not a state flag.
8. **Strings & a11y** — user-visible text in `strings.xml` with format args;
   `contentDescription` on icons; tap targets ≥ 48dp; readable at 200% font;
   RTL layout doesn't break.
9. **Release build (R8)** — test the *release* artifact, archive `mapping.txt`
   per release, keep rules for reflection/serialization, check APK size diff.
10. **Edge-to-edge / insets / back** — insets applied, predictive back works,
    dialogs and sheets not hidden behind the keyboard or system bars.
11. **Gradle & dependencies** — `debugImplementation` for debug-only libs; no new
    dependency without a reason (size, licence, maintenance); versions pinned.
12. **Crash visibility** — uncaught exception path or crash reporter wired;
    `StrictMode` in debug; a failed background job leaves a trace the user or
    developer can see.
13. **Play policy** — targetSdk current, data-safety form matches what the app
    actually collects, permission declarations justified.

## Test doubles

Prefer **fakes** (real small implementation over a temp dir/in-memory map) over
mock libraries; use a fake clock (`Clock` injected) and `MainDispatcherRule` so
time-based tests are deterministic.
