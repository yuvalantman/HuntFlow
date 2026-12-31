# HuntFlow Design Overview

**Milestone** · Design, 21 December 2026
**Baseline** · Requirements 1.0 (14 December 2026) and the steering documents in `.kiro/steering/`
**Scope** · Wave 1 is designed to implementation level. Waves 2 and 3 are designed at interface and data-model level and are confirmed before they are built (DEC-15).

This document holds everything cross-cutting: architecture, data model, shared mechanisms, diagrams, decisions, alternatives and risks. Feature-specific design is in `.kiro/specs/<feature>/design.md`. The task plan is in [task-plan.md](task-plan.md). Steering is not repeated here; it is referenced.

## 1. Design goals and constraints

| Goal | Source | Design consequence |
| --- | --- | --- |
| One set of business rules for web and MCP | `conventions.md`, TRK-03, MCP-06 | Rules live only in `app/services/`; routers and MCP tools are thin adapters (§3). |
| Strict per-user isolation | ACC-04, MCP-NFR-01.3 | Every service function takes `user_id`; every query filters by it; "not found" for foreign records (§6). |
| Works with no AI, no network | TRK-NFR-01.2 | No outbound call in any Wave 1 path. |
| Atomic writes, no partial state | TRK-01.6, TRK-02.2, ACC-03.6 | One DB transaction per service call; constraints enforced by the database as well as code (§4). |
| Reviewer can run it in minutes | Rubric A | One process, one SQLite file, `uv sync` then `uv run` (§8). |
| Auditable, permissive-licensed dependencies | `tech.md` | Small dependency set, recorded in `docs/third-party.md`. |

## 2. Architecture

HuntFlow is a modular monolith: one FastAPI process serves the server-rendered HTML UI (with HTMX fragments) and the MCP endpoint, all backed by one SQLite file.

```mermaid
flowchart LR
  subgraph Clients
    B[Web browser<br/>HTML + HTMX]
    K[Kiro<br/>MCP client]
  end
  subgraph HuntFlow process
    direction TB
    MW[Web middleware<br/>host check, session, CSRF, error mapping]
    G[MCP guard<br/>host + Origin check, Bearer token verifier]
    R[routers/<br/>HTTP adapters]
    T[mcp_server/<br/>tool adapters]
    S[services/<br/>business rules]
    A[auth/<br/>passwords, sessions, tokens]
    M[models/ + schemas/]
    J[jobs/ Wave 2]
    I[integrations/ Wave 3]
  end
  DB[(SQLite<br/>huntflow.db)]
  B -- "HTTP + session cookie" --> MW
  K -- "MCP Streamable HTTP + Bearer" --> G
  MW --> R
  G --> T
  R --> S
  T --> S
  R --> A
  G --> A
  S --> M
  A --> M
  M --> DB
  S -.-> J
  S -.-> I
  J -. "HTTPS, Wave 2" .-> Src[Job source API]
```

### 2.1 Components and responsibilities

| Component | Responsibility | May depend on | Must not |
| --- | --- | --- | --- |
| `app/main.py` | Create app (passing the MCP lifespan, §8), register middleware, routers, mount `/mcp` | everything | contain rules |
| `app/routers/` | Parse form/query input into schemas, call a service, render a template, map domain errors to 404/409/422 | `services`, `auth`, `schemas` | import models or run queries; hold rules |
| `mcp_server/` | FastMCP server: token verifier (§6.1), tool definitions that validate arguments with the same schemas, call a service and map errors to short tool errors | `services`, `auth`, `schemas` | contain rules; expose edit/delete/status tools |
| `app/services/` | Every business rule: duplicates, transitions, dates, stalled, dashboard grouping, deletion, suggestions, scoring | `models`, `schemas`, `clock` | import FastAPI, FastMCP or templates |
| `app/auth/` | argon2 hashing, session issue/validate/destroy, CSRF token, MCP token issue/verify/revoke, `current_user` dependency | `models` | know about applications |
| `app/models/` | SQLAlchemy 2.x mapped classes and constraints | none | contain rules |
| `app/schemas/` | Pydantic types shared by routers and tools; field validators for formats (dates, URL, limits) | none | touch the database |
| `app/clock.py` | `Clock` protocol: `now_utc()`, `today_local()`; tests inject a fixed clock | none | — |
| `app/jobs/` (W2) | Job-source client, mapping, rate limiting, scheduler | `services` | run from an MCP call (DSC-06.6) |
| `app/integrations/` (W3) | Email matching and phrase classification | `services` | open any Gmail connection (EML-01.3) |

Dependency direction is one-way: adapters → services → models. A test (`tests/unit/test_architecture.py`) fails if `app/services` imports `fastapi`, `fastmcp` or `jinja2`, which protects the layering rule in `conventions.md`.

### 2.2 Package diagram

```mermaid
flowchart TB
  main[app.main] --> routers & mcp_server
  routers --> services & auth & schemas
  mcp_server --> services & auth & schemas
  services --> models & schemas & clock
  auth --> models
  jobs[app.jobs W2] --> services
  integrations[app.integrations W3] --> services
  models --> db[(SQLite)]
```

Screens, navigation and the dashboard wireframe are in the [dashboard design](../../.kiro/specs/dashboard/design.md#screens-and-navigation).

## 3. Shared design mechanisms

### 3.1 Request flow and error mapping

All entry points use the same exceptions (from `conventions.md`). One mapping table is implemented once per adapter.

| Domain exception | Web (router) | MCP tool |
| --- | --- | --- |
| `ValidationError(field, message)` | 422, message beside the field | tool error naming the argument (MCP-02.3) |
| `DuplicateApplicationError` | 409, "You already track {role} at {company}." | duplicate tool error (MCP-06.3) |
| `InvalidTransitionError(current, requested)` | 409, names both statuses (TRK-04.6) | not reachable (no status tool) |
| `NotFoundError` | 404 page, identical for absent and foreign (ACC-04.3) | "not found" tool error |
| `AuthenticationError` | redirect to sign-in (ACC-02.4) | HTTP 401 from the token verifier before any tool runs, no private data (MCP-02.2) |
| any other exception | 500 page, plain-language, no trace (ACC-NFR-02.3) | "internal error", no detail |

Missing, invalid or revoked MCP tokens never reach a tool: the token verifier rejects them with HTTP 401 at the `/mcp` layer (§6.1), so no tool code or service runs (MCP-02.2, 02.4).

**Middleware order.** Starlette runs the middleware added last first, so `app/main.py` adds them in reverse of the order a request meets them. A request passes through:

1. `HostCheckMiddleware` — rejects a `Host` other than `localhost:<port>` or `127.0.0.1:<port>` with 400 (DNS rebinding, §6). It applies to every path, `/mcp` included. Tests configure `testserver` as an allowed host through settings, never by disabling the check.
2. `ErrorPageMiddleware` — turns any unhandled exception into the plain-language 500 page with no trace (ACC-NFR-02.3). It sits outside the session and CSRF layers so their failures are also caught.
3. `SessionMiddleware` (HuntFlow's own, not Starlette's signed-cookie one) — loads the server-side session from the cookie for web paths; skipped for `/mcp` (ACC-04.5).
4. `CsrfMiddleware` — non-GET/HEAD/OPTIONS web requests only; skipped for `/mcp` (D-03).

The `/mcp` mount adds its own `Origin` check inside FastMCP's ASGI app (§6.1).

### 3.2 Time

Two notions of time, both from `Clock`, so every entry point agrees (TRK-05.7, TRK-06.7).

- **Local date** (`today_local()`): system local date of the machine running HuntFlow. Used for deadlines, reminders and the upcoming window `[today, today+N-1]` (DEC-04).
- **UTC instant** (`now_utc()`): used for `created_at`, `status_changed_at` and stalled comparison: stalled when `now_utc - status_changed_at >= days * 24h` (DEC-05). Timestamps are stored as UTC ISO-8601 text via a custom `UtcDateTime` column type that rejects naive values, because SQLite has no native time zone support.

### 3.3 Validation and normalization

| Concern | Where | Rule |
| --- | --- | --- |
| Company/role normalization (DEC-03) | `services/normalize.py: normalize_text()` | `" ".join(s.split())` then `str.casefold()`. Shared by duplicate check, `list_applications(company)` filter, Wave 2 exclusion and Wave 3 matching. |
| Date format (DEC-04) | `schemas` validator | `datetime.date.fromisoformat` on a 10-character `YYYY-MM-DD` string only; error names the expected format. |
| Portal URL (TRK-07) | `schemas` validator | `urllib.parse.urlsplit`; scheme in `{http, https}`, non-empty hostname, no username/password, max 2048 characters. |
| Account input (DEC-01) | `schemas` validator | email trimmed, lower-cased, matched against a conservative regex plus `email-validator` syntax check without DNS lookups; password 12–128 characters, not trimmed. |
| Limits (DEC-06) | `schemas` | `limit` 1–100 required; `days` 1–365 default 7; `min_days` 1–365. |
| Notes length (design limit) | `schemas` | Notes are plain text up to 5000 characters. This is a design bound, not a requirement: it keeps pages and tool results small. Longer notes fail validation under TRK-01.3 / MCP-02.3 with the field named. |

### 3.4 Atomicity and duplicates

Each service call runs in one SQLAlchemy transaction, through the `transaction(db)` helper in `app/db.py`; on any exception nothing is committed (TRK-01.6, TRK-NFR-01.3). Duplicate prevention is enforced twice: a pre-check for a friendly message, and the database constraint `UNIQUE(user_id, company_norm, role_norm)` as the authority. A concurrent insert that passes the pre-check fails with `IntegrityError`, which the service converts to `DuplicateApplicationError`, so at most one record exists (TRK-03.5). Edits use the same constraint.

### 3.5 Cascading deletion

SQLite runs with `PRAGMA foreign_keys=ON` (set on every connection). All user-owned tables declare `ON DELETE CASCADE` towards `users.id`; reminders are columns of the application row; suggestions cascade from applications. `delete_account` is one transaction that deletes the `users` row; sessions, tokens, applications, settings and Wave 2/3 data follow by cascade (ACC-03.3, 03.4, 03.5, 03.6).

## 4. Data model

### 4.1 Entity-relationship diagram

```mermaid
erDiagram
  USERS ||--o{ WEB_SESSIONS : has
  USERS ||--o{ MCP_TOKENS : has
  USERS ||--o{ APPLICATIONS : owns
  USERS ||--|| USER_SETTINGS : has
  USERS ||--o| PROFILES : "has (W2)"
  USERS ||--o{ POSTINGS : "has (W2)"
  USERS ||--o{ ALERTS : "has (W2)"
  APPLICATIONS ||--o{ SUGGESTIONS : "has (W3)"
  POSTINGS ||--o{ ALERTS : "triggers (W2)"

  USERS {
    int id PK
    text email_norm UK
    text password_hash
    utc created_at
  }
  WEB_SESSIONS {
    text id_hash PK
    int user_id FK
    text csrf_token
    utc created_at
    utc expires_at
  }
  MCP_TOKENS {
    int id PK
    int user_id FK
    text token_hash UK
    text label
    utc created_at
    utc revoked_at "null = active"
  }
  USER_SETTINGS {
    int user_id PK,FK
    int stalled_days "default 14"
    int alert_threshold "W2, null = off"
  }
  APPLICATIONS {
    int id PK
    int user_id FK
    text company
    text role
    text company_norm
    text role_norm
    text status "enum of six"
    text notes
    text portal_url
    date deadline
    date reminder_date
    utc created_at
    utc status_changed_at
  }
  PROFILES {
    int user_id PK,FK
    json skills
    json locations
    json seniorities
    json excluded_companies
  }
  POSTINGS {
    int id PK
    int user_id FK
    text source_id
    text company
    text role
    json skills
    text location
    text seniority
    text source_url
    utc retrieved_at
  }
  ALERTS {
    int id PK
    int user_id FK
    int posting_id FK
    int score
    utc created_at
  }
  SUGGESTIONS {
    int id PK
    int user_id FK
    int application_id FK
    text proposed_status
    text status_at_creation
    text sender
    text subject
    text snippet
    utc received_at
    text fingerprint
    utc created_at
  }
```

### 4.2 Constraints and indexes

| Table | Constraint / index | Requirement |
| --- | --- | --- |
| `users` | `UNIQUE(email_norm)` | ACC-01.3 |
| `applications` | `UNIQUE(user_id, company_norm, role_norm)` | TRK-03.1, 03.4, 03.5 |
| `applications` | `CHECK(status IN ('Saved','Applied','Interviewing','Offer','Rejected','Withdrawn'))` | TRK-04.1 |
| `applications` | `CHECK(portal_url IS NULL OR portal_url LIKE 'http%')` (belt and braces; validator is the authority) | TRK-07.1 |
| `applications` | index `(user_id, status)`; index `(user_id, deadline)`; index `(user_id, reminder_date)` | DSH-NFR-02 |
| `web_sessions` | index `(user_id)`, for deleting a user's sessions | ACC-03.4 |
| `mcp_tokens` | `UNIQUE(token_hash)`; index `(user_id)` | MCP-01 |
| `user_settings` | `CHECK(stalled_days BETWEEN 1 AND 365)` | TRK-06.2 |
| `postings` (W2) | `UNIQUE(user_id, source_id)` | DSC-02.4 |
| `alerts` (W2) | `UNIQUE(user_id, posting_id)` | DSC-07.4 |
| `suggestions` (W3) | `UNIQUE(application_id, fingerprint)` where pending (every row is pending; resolved rows are deleted) | EML-02.9, EML-NFR-01.3 |
| all child tables | `FOREIGN KEY ... ON DELETE CASCADE` | ACC-03.3 |

`company_norm` and `role_norm` are written by the service from `normalize_text()` on every create/edit; they are never accepted from input. The inactivity clock is `status_changed_at`, set on creation and on an actual status change only (TRK-04.4, DEC-05). Wave 2 profile lists use JSON columns because they are read and written as a whole and never queried by element.

`mcp_tokens` deliberately has no `last_used_at`. Recording it would make every read tool call write a stored record, which MCP-02.6 forbids, and no requirement asks for it (ACC-NFR-02.1). Token verification is a pure lookup.

### 4.3 Schema management

Alembic owns the schema. The first migration creates Wave 1 tables; Wave 2 and 3 tables arrive in later migrations, so a Wave 1-only beta never carries unused tables. The application's own lifespan runs `alembic upgrade head` at startup, so a reviewer never runs migrations by hand (§8). That lifespan is combined with the MCP lifespan, not replaced by it.

## 5. Class design

Wave 1 classes. Services are Python modules of functions; they are drawn as classes with the `service` stereotype so their operations, parameters and dependencies are visible. `+` is public, `-` private to the module. `db` is a SQLAlchemy `Session` in every operation.

```mermaid
classDiagram
  direction LR

  class User {
    <<entity>>
    +int id
    +str email_norm
    -str password_hash
    +datetime created_at
  }
  class Application {
    <<entity>>
    +int id
    +int user_id
    +str company
    +str role
    -str company_norm
    -str role_norm
    +Status status
    +str notes [0..1]
    +str portal_url [0..1]
    +date deadline [0..1]
    +date reminder_date [0..1]
    +datetime created_at
    +datetime status_changed_at
  }
  class WebSession {
    <<entity>>
    -str id_hash
    +int user_id
    -str csrf_token
    +datetime created_at
    +datetime expires_at
  }
  class McpToken {
    <<entity>>
    +int id
    +int user_id
    -str token_hash
    +str label
    +datetime created_at
    +datetime revoked_at [0..1]
  }
  class UserSettings {
    <<entity>>
    +int user_id
    +int stalled_days = 14
  }
  class Status {
    <<enumeration>>
    Saved
    Applied
    Interviewing
    Offer
    Rejected
    Withdrawn
  }
  User "1" *-- "0..*" Application : owns
  User "1" *-- "0..*" WebSession : has
  User "1" *-- "0..*" McpToken : has
  User "1" *-- "1" UserSettings : has
  Application --> Status

  class ApplicationService {
    <<service>>
    +create(db, user_id: int, data: ApplicationCreate) Application
    +update(db, user_id: int, app_id: int, data: ApplicationUpdate) Application
    +change_status(db, user_id: int, app_id: int, new_status: Status) Application
    +delete(db, user_id: int, app_id: int) None
    +get(db, user_id: int, app_id: int) Application
    +list_applications(db, user_id: int, status: Status, company: str, limit: int) list~Application~
  }
  class TransitionRules {
    <<service>>
    +ALLOWED: dict~Status, frozenset~
    +check(current: Status, requested: Status) None
  }
  class DateViews {
    <<service>>
    +upcoming(db, user_id: int, days: int, clock: Clock) list~DueItem~
    +overdue(db, user_id: int, clock: Clock) list~DueItem~
    +classify(apps: list~Application~, today: date, days: int) DueSplit
    +clear_reminder(db, user_id: int, app_id: int) None
  }
  class StalledService {
    <<service>>
    +list_stalled(db, user_id: int, min_days: int, clock: Clock) list~StalledItem~
    +stalled_among(apps: list~Application~, min_days: int, now: datetime) set~int~
    +set_threshold(db, user_id: int, days: int) None
  }
  class DashboardService {
    <<service>>
    +build(db, user_id: int, clock: Clock) DashboardView
  }
  class AccountService {
    <<service>>
    +register(db, email: str, password: str) RegistrationResult
    +authenticate(db, email: str, password: str) User
    +delete_account(db, user_id: int) None
  }
  class SessionService {
    <<service>>
    +issue(db, user_id: int) tuple~str, str~
    +validate(db, raw_id: str) WebSession
    +destroy(db, raw_id: str) None
    +destroy_all(db, user_id: int) None
  }
  class TokenService {
    <<service>>
    +issue(db, user_id: int, label: str) str
    +verify(db, secret: str) int
    +revoke(db, user_id: int, token_id: int) None
    +list_tokens(db, user_id: int) list~McpToken~
  }
  class Clock {
    <<interface>>
    +now_utc() datetime
    +today_local() date
  }
  class SystemClock
  class FixedClock
  Clock <|.. SystemClock
  Clock <|.. FixedClock

  class DomainError {
    <<exception>>
  }
  class ValidationError {
    <<exception>>
    +str field
    +str message
  }
  class DuplicateApplicationError {
    <<exception>>
  }
  class InvalidTransitionError {
    <<exception>>
    +Status current
    +Status requested
  }
  class NotFoundError {
    <<exception>>
  }
  class AuthenticationError {
    <<exception>>
  }
  DomainError <|-- ValidationError
  DomainError <|-- DuplicateApplicationError
  DomainError <|-- InvalidTransitionError
  DomainError <|-- NotFoundError
  DomainError <|-- AuthenticationError

  ApplicationService ..> TransitionRules : uses
  ApplicationService ..> Clock : uses
  ApplicationService ..> Application : writes
  DashboardService ..> DateViews : uses
  DashboardService ..> StalledService : uses
  DateViews ..> Clock : uses
  StalledService ..> Clock : uses
  AccountService ..> SessionService : destroy_all
  ApplicationService ..> DomainError : raises
```

`DateViews.classify` and `StalledService.stalled_among` are pure functions over already-loaded rows. The single-application and MCP paths call `upcoming`, `overdue` and `list_stalled`, which load rows and then delegate to them; the dashboard loads rows once and calls the pure functions directly (D-13), so both paths share one rule (TRK-05.7, TRK-06.7).

`TransitionRules.ALLOWED` is the single encoding of the DEC-02 matrix:

| From | Allowed targets |
| --- | --- |
| Saved | Applied, Withdrawn |
| Applied | Interviewing, Offer, Rejected, Withdrawn |
| Interviewing | Offer, Rejected, Withdrawn |
| Offer | Rejected, Withdrawn |
| Rejected, Withdrawn | none |

A target equal to the current status returns success with no change and does not touch `status_changed_at` (TRK-04.4). A parametrized unit test enumerates all 36 cells of the matrix.

### 5.1 Application status state diagram

```mermaid
stateDiagram-v2
  [*] --> Saved: create (web default, MCP default, W2 track)
  [*] --> Applied: create (web option, MCP option)
  Saved --> Applied
  Saved --> Withdrawn
  Applied --> Interviewing
  Applied --> Offer
  Applied --> Rejected
  Applied --> Withdrawn
  Interviewing --> Offer
  Interviewing --> Rejected
  Interviewing --> Withdrawn
  Offer --> Rejected
  Offer --> Withdrawn
  Rejected --> [*]
  Withdrawn --> [*]
```

## 6. Security design

| Threat | Control | Requirement |
| --- | --- | --- |
| Password theft from DB | argon2id via `pwdlib`; no plaintext anywhere | ACC-NFR-01.1 |
| Session theft/fixation | 32-byte random id, only SHA-256 stored; cookie `HttpOnly`, `SameSite=Lax`, `Secure` when HTTPS; new id issued at login; deleted at logout and on account deletion; 14-day absolute expiry (D-16) | ACC-NFR-01.2–01.4, ACC-02.5 |
| Cross-site request forgery | **Decision D-03**: synchronizer token per session (hidden field / `hx-headers`) **plus** `Origin`/`Referer` check on every non-GET request against the allowed origins `http://localhost:<port>` and `http://127.0.0.1:<port>`; GET never changes state | ACC-NFR-01.5, 01.6, DEC-13 |
| Account enumeration | identical response for new and existing email at registration; identical error for unknown email and wrong password; password verify runs against a dummy hash (built once at startup with `PasswordHash.recommended()`) when the user is absent, to equalise timing | ACC-01.4, ACC-02.3 |
| Cross-user access (IDOR) | service signatures require `user_id`; all queries `WHERE user_id = :uid`; foreign id → `NotFoundError` | ACC-04 |
| Token leakage | `hf_` + 32 random bytes, shown once, SHA-256 stored (high-entropy secret, so a slow hash adds nothing); never logged; never committed (the Kiro config reads it from an environment variable, §8) | MCP-01.2, MCP-NFR-01.1 |
| Misled assistant (prompt injection through stored text) | no MCP edit/delete/status/retrieval tool; create tools only create; output is data only; client approval on creates | MCP-02.5–02.9 |
| XSS | Jinja2 autoescape, no `\|safe`; portal URLs restricted to http/https; `Content-Security-Policy: default-src 'self'`; HTMX served locally | TRK-NFR-02, TRK-07 |
| Browser reaches the local server from a hostile page (DNS rebinding) | bind `127.0.0.1`; middleware rejects requests whose `Host` is not `localhost`/`127.0.0.1`; `/mcp` also checks `Origin` when present | `tech.md` deployment |
| SQL injection | SQLAlchemy parameterized queries only; no string-built SQL | `tech.md` |
| PII in logs | structured logger with a redaction filter for `password`, `token`, `authorization`, `cookie`, `email`; error pages carry no internals | ACC-NFR-02.2 |
| Password guessing | argon2id makes each guess slow; the server listens on loopback only, so an attacker must already be on the machine. Login throttling was considered and **not adopted** for the local beta (no requirement asks for it, and it would add an untested 429 path next to ACC-02.3); it is listed for any hosted deployment (R-12) | ACC-NFR-01.1 |

`/mcp` never accepts the session cookie, and web routes never accept a Bearer token, so the two authentication channels cannot be confused (ACC-04.5). The CSRF check therefore does not apply to `/mcp`.

### 6.1 MCP authentication and request guard

- **Token verifier.** `mcp_server/auth.py` defines `HuntFlowTokenVerifier`, a subclass of FastMCP's `TokenVerifier`, passed as `FastMCP(auth=...)`. Its `verify_token(token)` calls `TokenService.verify` (SHA-256 lookup of an unrevoked row, no write) and returns an `AccessToken` carrying the owner's `user_id` in its claims, or `None`. FastMCP then answers 401 before any tool runs, which makes MCP-02.2 and 02.4 structural rather than a call each tool must remember. Tools read the owner with `get_access_token()`.
- **Fallback.** If the T-20 spike shows the verifier cannot carry `user_id`, tools call `authenticate()` first, which reads the header with `get_http_headers(include={"authorization"})`. FastMCP strips `authorization` from `get_http_headers()` unless asked by name, so the plain call would always see "no token".
- **Origin and Host.** The MCP specification requires Streamable HTTP servers to validate `Origin` against DNS rebinding. `HostCheckMiddleware` (§3.1) covers `Host`; the `/mcp` guard rejects any `Origin` header that is present and not one of the allowed local origins. A non-browser client is not expected to send a foreign `Origin`; the T-20 spike records what Kiro actually sends.
- **stdio fallback (D-08).** Over stdio there are no HTTP headers, so the stdio entry point reads the token from the `HUNTFLOW_TOKEN` environment variable and verifies it through the same `TokenService` on every call, so a revoked token stops working immediately (MCP-01.4).

## 7. Key interactions

### 7.1 Add application through MCP (approval, auth, duplicate)

```mermaid
sequenceDiagram
  actor U as Job Seeker
  participant K as Kiro (MCP client)
  participant G as /mcp guard (Origin check + token verifier)
  participant A as auth.TokenService
  participant T as mcp_server.add_application
  participant S as ApplicationService
  participant D as SQLite
  U->>K: "Track Backend Developer at Acme"
  K->>U: show exact arguments, ask approval (ask rule, §8)
  U-->>K: approve
  K->>G: POST /mcp tools/call add_application + Bearer token
  G->>A: verify(token)
  alt token missing / invalid / revoked
    A-->>G: None
    G-->>K: HTTP 401, no tool runs
  else valid
    A-->>G: user_id
    G->>T: add_application(company, role, status?) with user_id in the access token
    T->>T: validate arguments with ApplicationCreate (status limited to Saved or Applied)
    T->>S: create(user_id, ApplicationCreate)
    S->>S: normalize company and role
    S->>D: INSERT (unique user_id, company_norm, role_norm)
    alt duplicate
      D-->>S: IntegrityError
      S-->>T: DuplicateApplicationError
      T-->>K: duplicate tool error
    else created
      D-->>S: row
      S-->>T: Application
      T-->>K: id, company, role, status, optional fields
    end
  end
  K-->>U: result
```

### 7.2 Change status in the web UI (HTMX with fallback)

```mermaid
sequenceDiagram
  actor U as Job Seeker
  participant B as Browser
  participant M as Middleware
  participant R as Router
  participant S as ApplicationService
  U->>B: choose new status
  B->>M: POST /applications/{id}/status (cookie, CSRF token, Origin)
  M->>M: session valid? CSRF + Origin ok?
  M->>R: current_user
  R->>S: change_status(user_id, id, new)
  alt invalid transition
    S-->>R: InvalidTransitionError
    R-->>B: 409 partial with message (current and requested status)
  else ok
    S-->>R: Application
    R-->>B: HX-Request: dashboard group partial / otherwise 303 redirect
  end
```

### 7.3 Confirm an email suggestion (Wave 3)

```mermaid
sequenceDiagram
  participant K as Kiro + Gmail MCP
  participant T as submit_email_update
  participant E as SuggestionService
  actor U as Job Seeker
  participant R as Router
  K->>T: sender, subject, snippet<=500, received_at (after client approval)
  T->>E: submit(user_id, update)
  E->>E: validate, match (company phrase + sender domain == portal host), classify
  alt zero / many matches, unrelated, same or invalid status
    E-->>T: no-suggestion outcome (nothing stored)
  else exactly one
    E-->>T: pending suggestion id + proposed status
  end
  U->>R: confirm suggestion
  R->>E: confirm(user_id, id)
  E->>E: status unchanged since creation? transition valid?
  E->>E: ApplicationService.change_status, delete suggestion row (one transaction)
```

## 8. Operation and deployment

The deployment diagram `diagrams/deployment.puml` stays authoritative. Design additions:

- **Run**: `uv sync` then `uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`. Migrations run in the app lifespan at startup (§4.3). `README.md` lists these steps and the Kiro MCP configuration.
- **Configuration**: environment variables with defaults, in `app/config.py` (Pydantic Settings): `HUNTFLOW_DB_PATH`, `HUNTFLOW_BASE_URL` (gives the port for the allowed hosts and origins), `HUNTFLOW_ALLOWED_HOSTS` (tests add `testserver`). `.env.example` holds placeholders only. There is no signing secret: sessions are random server-side ids and CSRF tokens are random values stored with the session (D-04), so nothing is signed.
- **Mounting MCP in FastAPI** (FastMCP 2.x, the standalone `fastmcp` package):

  ```python
  mcp = FastMCP("HuntFlow", auth=HuntFlowTokenVerifier())
  mcp_app = mcp.http_app(path="/")            # mounted at /mcp, so the endpoint is /mcp
  app = FastAPI(lifespan=combine_lifespans(app_lifespan, mcp_app.lifespan))
  app.mount("/mcp", mcp_app)
  ```

  Without the MCP lifespan, FastMCP's session manager never starts. With `http_app()`'s default path, the endpoint would be `/mcp/mcp`. `app_lifespan` runs the migrations and builds the dummy password hash once (§6). No application-wide `CORSMiddleware` is added.
- **Kiro MCP client config** (`.kiro/settings/mcp.json`, committed; it holds no secret):

  ```json
  {
    "mcpServers": {
      "huntflow": {
        "url": "http://localhost:8000/mcp",
        "headers": { "Authorization": "Bearer ${HUNTFLOW_TOKEN}" },
        "autoApprove": ["list_applications", "list_stalled", "list_upcoming"]
      }
    }
  }
  ```

  Each user exports `HUNTFLOW_TOKEN` and adds it to Kiro's **Mcp Approved Env Vars** setting, because Kiro only expands approved variables. `autoApprove` never lists a create tool (later it adds `search_matches` only).
- **Approval for create tools.** `autoApprove` alone is not enough: Kiro's "Approve for me" mode and trust-all can run tools that are not auto-approved without prompting. The README therefore also prescribes a Kiro permission rule with effect `ask` for `huntflow/add_application` (and later `huntflow/track_posting`, `huntflow/submit_email_update`). In Kiro, ask takes precedence over allow and over the trust classifier, so the prompt appears in every mode. The demo uses Supervised mode. The DEC-14 check (T-23) records the Kiro version, the mode, the rule file, the prompt seen, and a declined call that never reached the server.
- **Backup**: the whole state is `huntflow.db`; `sqlite3 huntflow.db ".backup backup.db"` is documented. Project source is backed up through GitHub, as the course requires.
- **Fixture data**: `scripts/seed_demo.py` creates a synthetic user and applications for the demo and for the DEC-12 performance check (500 applications).

## 9. Design decisions

| ID | Decision | Alternatives | Rationale | Resolves |
| --- | --- | --- | --- | --- |
| D-01 | Modular monolith, one process serves UI, API and MCP | Separate API plus SPA; microservices | One deployable for reviewers; shared services guarantee one rule set for web and MCP | MCP-03…06, TRK-03 |
| D-02 | Server-rendered Jinja2 + HTMX | React/Vue SPA | No build chain; every action also works as a plain form (DSH-NFR-01.8); small attack surface | DSH-NFR-01 |
| D-03 | Synchronizer CSRF token plus `Origin` check | `SameSite=Lax` only; double-submit cookie; custom header only; `Sec-Fetch-Site` only | Browsers ignore the port when deciding what is "same-site", so a page served by any other local program (for example a dev server on `localhost:3000`) is same-site with HuntFlow on `localhost:8000`, and `SameSite=Lax` lets its POSTs carry our cookie. Lax alone therefore does not meet ACC-NFR-01.6. A synchronizer token is the standard defense and easy to test; the Origin check adds defense in depth. Approved by the team, 21 Dec 2026 | DEC-13 |
| D-04 | Server-side sessions, hashed id in DB | JWT in cookie | Immediate revocation on logout and account deletion (ACC-02.5, 03.4); no signing-key management | ACC-NFR-01 |
| D-05 | Unique constraint is the duplicate authority; service pre-check only for the message | Check-then-insert in code only; app-level lock | Race-free under concurrency without locks (TRK-03.5) | TRK-03.5 |
| D-06 | Reminder stored as a nullable date on the application | Separate `reminders` table | DEC-04 approves exactly one active reminder per application; completing it clears the column; fewer joins; revisit if multiple reminders are added. Approved by the team, 21 Dec 2026 | TRK-05 |
| D-07 | Normalized columns persisted next to display columns | Compute at query time; functional index | Simple unique constraint and fast filtering; display text is preserved for the user | DEC-03 |
| D-08 | Streamable HTTP MCP mounted in FastAPI at `/mcp` (`http_app(path="/")`, MCP lifespan combined with the app lifespan); stdio entry point as fallback | stdio only; separate MCP process | One set of services, one DB connection config, one token store; stdio fallback exists if Kiro cannot use HTTP | `tech.md` |
| D-09 | SHA-256 for tokens and session ids; argon2 only for passwords | argon2 for all | Tokens and ids are 256-bit random, so a fast hash is sufficient and keeps per-request cost low | MCP-NFR-01.1 |
| D-10 | Injected `Clock` | Call `datetime.now()` in services | Deterministic boundary tests for the 336-hour and window rules | TRK-05, TRK-06 |
| D-11 | One transaction per service call, rollback on any exception | Autocommit per statement | Meets "no partial write" criteria | TRK-01.6, ACC-03.6 |
| D-12 | Stalled computed at read time from `status_changed_at` | Persisted `is_stalled` flag with a job | Always consistent with threshold and clock; at 500 rows the query is trivial | TRK-06.6, 06.7 |
| D-13 | Dashboard loads all user applications in one query, then groups them and computes due and stalled items in Python with the shared pure functions (`DateViews.classify`, `StalledService.stalled_among`) | One query per status; separate queries for dates and stalled | One round trip meets the 500 ms target comfortably (DEC-12), and the pure functions keep one rule for web and MCP | DSH-NFR-02 |
| D-14 | Wave 2 retrieval runs in an in-process background task (`asyncio` scheduler), not an external queue | Celery/Redis; cron | No extra infrastructure for a local beta; only built if DEC-15 selects alerts | DSC-07 |
| D-15 | Rule-based scoring and classification, no model calls | LLM scoring | Deterministic, testable, matches product decision "HuntFlow calls no language model" | DSC-03, EML-02 |
| D-16 | Web sessions expire 14 days after sign-in (absolute), besides logout and account deletion | No expiry; sliding expiry; shorter lifetime | A session must end at some point, and no requirement sets a lifetime; 14 days suits a personal tool on the user's own computer. Expired rows are deleted on next use. Approved by the team, 21 Dec 2026 | ACC-NFR-01.2 |
| D-17 | MCP authentication as a FastMCP `TokenVerifier` (§6.1) | Per-tool `authenticate()` call; ASGI middleware in front of `/mcp` | Rejects bad tokens with 401 before any tool runs, so a new tool cannot forget authentication; uses FastMCP's supported hook instead of custom middleware | MCP-02.2, 02.4 |
| D-18 | Status badges use a dedicated six-token set with white text, plus the status name as text (dashboard design) | Text only; reuse the accent | `ui.md` requires a separate status set that never reuses the accent; every pair is checked for contrast | DSH-NFR-01.4–01.6 |

## 10. Technology alternatives considered

| Concern | Chosen | Considered | Why not the alternative |
| --- | --- | --- | --- |
| Web framework | FastAPI | Django, Flask | Django bundles an ORM and auth that would hide the design we must show; Flask lacks typed validation shared with MCP schemas |
| ORM / DB | SQLAlchemy 2 + SQLite | PostgreSQL, SQLModel | Postgres needs an installed server (violates one-step reproducibility); SQLModel adds a thin layer with little benefit |
| MCP library | FastMCP 2.x, the standalone `fastmcp` package (Apache-2.0) | official `mcp` SDK, including its bundled `mcp.server.fastmcp` | The standalone package provides `http_app()` for mounting, `TokenVerifier` auth and `get_http_headers()`, which the design relies on; same protocol |
| Password hashing | argon2 via `pwdlib` | bcrypt, scrypt | Matches steering; recommended current default |
| Package manager | uv | pip + requirements | Lock file gives reproducible installs |
| Diagrams | PlantUML (steering) + Mermaid (design) | one tool | PlantUML sources already approved in steering; Mermaid renders in GitHub and Kiro for design diagrams |

## 11. Risks

| ID | Risk | Likelihood | Impact | Mitigation | Owner stage |
| --- | --- | --- | --- | --- | --- |
| R-01 | Kiro cannot connect over Streamable HTTP, or runs a create tool without a prompt (for example in "Approve for me" or trust-all mode) | Medium | High (MCP rubric) | Spike in Wave 1 task T-20 before other tools; stdio fallback entry point; `ask` rule for every create tool plus Supervised mode for the demo; verify the approval prompt per DEC-14 | Beta |
| R-02 | Hostile web page calls the local server | Low | High | Host/Origin checks, CSRF token, bind to loopback, no CORS | Design |
| R-03 | Prompt injection through stored notes/company names reaches the assistant | Medium | Medium | Read-only plus create-only tools, data-only output, client approval, tests with injected text | Beta |
| R-04 | Time-dependent rules flake or are wrong at boundaries | Medium | Medium | Injected `Clock`; boundary tests at 335h59m / 336h and window edges | Beta |
| R-05 | Concurrent duplicate creation | Low | Medium | DB unique constraint plus a threaded integration test | Beta |
| R-06 | Schedule: Waves 2 and 3 do not fit before 4 Jan | High | Medium | Wave 1 independently demonstrable; stretch waves behind DEC-15; designs for W2/W3 stay interface-level | Planning |
| R-07 | Job source terms forbid our use or API changes | Medium | Medium | Provider choice with terms review first (DEC-08); fixtures keep tests and demo offline | Wave 2 |
| R-08 | SQLite file lock under HTMX parallel requests | Low | Low | WAL mode, short transactions, single process | Beta |
| R-09 | Requirement drift between spec, design and code | Medium | Medium | Requirement IDs in test docstrings, traceability hook, design updated in the same change as code | Continuous |
| R-10 | AI-generated code or tests mirror the implementation instead of the requirement | Medium | Medium | Review checklist in `testing.md`, mutation-style spot checks (break the rule, test must fail), log errors found in `docs/ai-log/` | Continuous |
| R-11 | Local beta cannot be reproduced on a reviewer's machine | Low | High | `uv.lock`, README steps tested on a clean checkout, seed script | Beta |
| R-12 | Password guessing if HuntFlow is ever hosted (no login throttling in the local beta) | Low (local) | Medium | Loopback-only binding and argon2 now; a throttling requirement is a precondition for any hosted deployment | Future |

## 12. Traceability

| Requirement area | Design element | Primary test level |
| --- | --- | --- |
| ACC-01–03, ACC-NFR | `AccountService`, `auth/`, middleware, cascade deletion (§3.5, §6) | integration (web), unit (hashing, session) |
| ACC-04, MCP-NFR-01.3 | `user_id` parameter and filters in every service (§3, §6) | integration negative tests for web and MCP |
| TRK-01, 02, 07 | `ApplicationService`, schemas (§3.3) | unit + integration |
| TRK-03 | `normalize_text`, unique constraint (§3.4, §4.2) | unit + threaded integration |
| TRK-04 | `TransitionRules` (§5) | unit, 36-cell matrix |
| TRK-05 | `DateViews`, `Clock` (§3.2) | unit with fixed clock |
| TRK-06 | `StalledService` (§3.2, D-12) | unit at 336 h boundary, integration |
| DSH-01, 02 | dashboard router and templates, `DateViews`, `StalledService` | integration, HTML structure |
| DSH-NFR-01 | templates, `ui.md` tokens and the status token set (D-18) | HTML assertions, contrast calculation of tokens |
| DSH-NFR-02 | D-13, indexes, `seed_demo.py` | timed script (DEC-12) |
| MCP-01, 02 | `TokenService`, `HuntFlowTokenVerifier` (§6.1, D-17), Kiro `autoApprove` and `ask` rule (§8) | MCP integration negative tests, recorded DEC-14 check |
| MCP-03–06 | four tools over shared services | MCP contract tests |
| DSC-*, EML-* | feature designs (Waves 2 and 3) | fixture-based |

Feature-level criterion mapping is in each `.kiro/specs/<feature>/design.md`.

## 13. Design questions

Resolved by the team on 21 December 2026:

1. Login throttling: not adopted for the local beta (§6, R-12).
2. Session lifetime: 14 days absolute (D-16).
3. CSRF mechanism (D-03) and reminder storage (D-06): confirmed as designed.

Still open: DEC-08 (job source) and DEC-14 (Gmail MCP server choice and the Kiro approval check) stay open until their waves start. The Kiro approval check is performed in T-23.
