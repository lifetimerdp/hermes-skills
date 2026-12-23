# Capability catalog + decision rules

Only the capabilities this product needs. Every line in `docs/product.md` gets a status:
`required` (must exist at G6), `recommended` (dropped only with a DR reason), `not_needed` (reason required), `optional` (no requirement, may be added later).

Do not add a capability without a requirement sentence. There is no "for the future".

## Non-negotiable baseline (every product)

- `B-SECURITY` — no secrets in code; input validated at every trust boundary; least privilege on device/accounts.
- `B-TESTING` — a re-runnable check for the core logic; test level per `T1/T2/T3`.
- `B-DOCS` — README: what it is, how to run, how to verify, known gaps.
- `B-RELEASE` — a labeled version and a way back (tag, rollback, or delete).
- `B-OBSERVABILITY` — minimum: a top-level error handler that logs to a local file the user can send. No third-party service required.

## Catalog

**Experience**
`C-UI-WEB`, `C-UI-MOBILE`, `C-UI-DESKTOP`, `C-UI-CLI`, `C-UI-VOICE`, `C-UI-EMBEDDED` (firmware/sensor device), `C-UX` (flows, empty/loading/error states), `C-A11Y` (accessibility), `C-I18N` (translation), `C-PERF` (perf budget + measurement), `C-UI-CONTRACT` (design tokens/theme; one source of colour, type, spacing).

**Logic / backend (a "backend" may be local pure logic, not a server)**
`C-API` (public programmatic interface; HTTP or in-process), `C-API-CONTRACT` (typed schema/version for that interface), `C-BFF`, `C-EDGE-FN`, `C-WORKER` (background jobs), `C-QUEUE`, `C-SCHEDULER` (timers/cron), `C-REALTIME` (push channel), `C-AUTOMATION`, `C-PLUGIN`.

**Data**
`C-DATA-LOCAL` (files/JSON/CSV on device), `C-DATA-SQL` (SQLite/Room/Postgres — embedded counts), `C-DATA-NOSQL`, `C-DATA-TS` (time series), `C-DATA-GRAPH`, `C-DATA-VECTOR`, `C-CACHE`, `C-STORAGE-FILE` (blobs/uploads; depends: `C-UPLOAD` if user-supplied), `C-UPLOAD`, `C-SEARCH`, `C-SYNC` (multi-device or client/server reconciliation), `C-DATA-SCHEMA` (migrations), `C-BACKUP-DR` (export + tested restore).

**Identity & access**
`C-AUTH`, `C-AUTHZ` (roles/permissions), `C-SSO`, `C-ACCOUNT-DELETE` (account/data deletion path).

**Integration**
`C-INT-THIRD`, `C-WEBHOOK`, `C-NOTIF-PUSH`, `C-NOTIF-LOCAL`, `C-NOTIF-EMAIL`, `C-PAYMENT`, `C-MAPS`, `C-AI`, `C-AI-EVAL` (AI output checked against a fixed set), `C-SCRAPE-IMPORT` (third-party data ingestion; needs a staleness/failure policy).

**Cross-cutting**
`B-SECRETS` (storage + rotation of keys), `B-PRIVACY` (what is collected, consent, retention, deletion), `B-AUDIT-LOG`, `B-RATE-LIMIT`, `B-BACKUP-DR`, `B-COST` (budget + what happens when exceeded), `C-ANALYTICS`, `C-SEO`, `C-COMPLIANCE`, `C-FLAG` (remote kill switch / feature flag).

**Delivery**
`C-CICD`, `C-INFRA-CODE`, `C-ENV`, `C-RELEASE`, `C-DIST-STORE` (Play/App Store), `C-DIST-OFFSTORE` (sideload/APK/direct download), `C-ADMIN`, `C-REPORT`.

## Decision rules (DR)

A rule applies only when its condition is true. Cite the DR id in `docs/product.md`.

- **DR1 Any UI** (`C-UI-*`) requires `C-UX`. `C-A11Y` is required for `C-UI-WEB`, `C-UI-MOBILE`, `C-UI-DESKTOP`; recommended for `C-UI-CLI`.
- **DR2 Any product with saved state** requires one `C-DATA-*` (local files, SQL, TS, NoSQL — pick one primary). Keeping state is not optional: a product that remembers nothing across restarts needs a written reason or it is a defect.
- **DR3 `C-DATA-SQL`** requires `C-DATA-SCHEMA` (migrations) once data must survive a version upgrade.
- **DR4 Any public `C-API`** requires `C-API-CONTRACT`; `C-AUTH` is required only when the interface is reachable by untrusted callers (public network), recommended for internal.
- **DR5 `C-AUTH`** requires `C-ACCOUNT-DELETE` if the product is publicly distributed, and `B-PRIVACY` always.
- **DR6 `C-AUTHZ`** requires a written identity model (who the roles are) in `docs/product.md`.
- **DR7 `C-SYNC`** requires `C-DATA-LOCAL` + a conflict resolution stated in `docs/decisions.md`.
- **DR8 `C-STORAGE-FILE`** with user-supplied content requires `C-UPLOAD` and a size/type limit.
- **DR9 Public distribution anywhere** requires `C-RELEASE`; `C-DIST-STORE` only when publishing to an app store or package registry; `C-DIST-OFFSTORE` only when distributing outside one (sideload, direct download). Neither is implied by the other.
- **DR10 Any host-bound build/test** (weak machine, CI-only toolchain) requires `C-CICD` and verify type `ci`.
- **DR11 `C-INT-THIRD`** requires a failure policy: timeout, retry limit, what the user sees when it is down.
- **DR12 `C-WEBHOOK`** requires `C-AUTH` (signature/secret verification).
- **DR13 `C-PAYMENT`** requires `C-AUTH`, `C-COMPLIANCE` (store/tax rules), and `B-AUDIT-LOG`.
- **DR14 `C-AI`** requires `C-AI-EVAL` (fixed set of inputs with expected judgement) and `B-COST`.
- **DR15 `C-NOTIF-PUSH` / `C-NOTIF-EMAIL`** requires `C-AUTH` (a known recipient) and `B-PRIVACY`; `C-NOTIF-LOCAL` does not.
- **DR16 `C-SCRAPE-IMPORT`** requires a staleness/failure policy and `C-DATA-SCHEMA`.
- **DR17 `B-BACKUP-DR`** is required when the product holds data the user cannot regenerate; the restore must be tested, not only written.
- **DR18 Anything with running cost > 0** requires `B-COST` (what it costs, cap, and what happens at the cap). Free-only owners: state the $0 path or mark the capability `not_needed`.

## Rule conflicts

DR beats a profile's "recommended"; a profile beats nothing. If a profile and a DR disagree, the DR wins and the profile is a bug — fix it (G-2 in android-app-quality governance).
