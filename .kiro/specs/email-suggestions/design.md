# Design Document — Email Suggestions (Wave 3, stretch)

Interface-level design, built only after Waves 1 and 2 (DEC-15) and after the Gmail MCP server review (DEC-14). Architecture and sequence: [design-overview](../../../docs/design/design-overview.md) §7.3. Kiro loads the overview with this spec through the `design-context` steering file.

## Overview

HuntFlow never connects to Gmail. The user's assistant reads recent mail through a third-party Gmail MCP server and, after the user approves, calls `submit_email_update`. HuntFlow matches and classifies the metadata with fixed rules and creates a pending suggestion. Only an explicit confirmation in the web UI changes a status.

## Components

| Component | Role |
| --- | --- |
| `schemas/email.py: EmailUpdate` | `sender_email` valid address, `subject` non-blank, `snippet` string of at most 500 code points, `received_at` ISO-8601 with offset; `extra="forbid"` rejects any other field (EML-02.1). |
| `integrations/matching.py: match(apps, update)` | Normalizes with `normalize_text` and treats punctuation as separators; requires the company phrase as a whole phrase in subject or snippet and `sender domain == portal host` (one leading `www.` ignored). Zero or more than one match → no-match/ambiguous (EML-02.3, 02.4). |
| `integrations/classify.py: classify(text)` | Phrase dictionary from EML-02; several phrases of one class → that class; phrases of several classes → unrelated. |
| `services/suggestions.py: submit` | Validate; owner's applications only; match; classify; check `TransitionRules.check(current, proposed)`; unrelated, same status or invalid transition → return outcome and store nothing (EML-02.6, 02.7); otherwise insert a `suggestions` row with `status_at_creation` and a `fingerprint` (SHA-256 of application id, normalized sender, subject, snippet and received instant in UTC). A repeat while pending hits `UNIQUE(application_id, fingerprint)` and returns the existing suggestion (EML-02.9, including concurrent submissions). Never changes the application (EML-02.10). |
| `services/suggestions.py: confirm / dismiss` | `confirm`: in one transaction check the suggestion is the user's and still exists, `applications.status == status_at_creation`, transition valid; call `applications.change_status`; delete the suggestion row. Otherwise "unavailable", no change (EML-03.3, 03.4, 03.7). `dismiss`: delete the row. A deleted id cannot be reapplied (EML-03.6). |
| `mcp_server/tools.py: submit_email_update` | Create tool; description tells the client to show the exact metadata and obtain approval (EML-01.4). |
| `routers/suggestions.py` | `GET /suggestions`, `POST /suggestions/{id}/confirm`, `POST /suggestions/{id}/dismiss`. Foreign or missing id → 404. |

## Data and retention

`suggestions` table (overview §4). Email fields exist only on pending rows. Resolution deletes the row, so no email text persists after confirm or dismiss (EML-NFR-01.3). Rejected, unmatched, ambiguous or unrelated submissions write nothing (EML-NFR-01.4). No Gmail credential or body field exists in the schema (EML-NFR-01.1).

## Design risks specific to this wave

- Precision over recall: applications without a portal host never match; this is intended (DEC-11) and documented in the UI empty state.
- A malicious email snippet may carry instructions to the assistant; HuntFlow treats the snippet as data and stores it escaped; the client's approval prompt shows the exact payload.

## Requirement mapping

| Requirement | Design element |
| --- | --- |
| EML-01 | single input channel `submit_email_update`, no Gmail code in the repo, create-tool metadata |
| EML-02 | schema, `match`, `classify`, `submit`, fingerprint constraint |
| EML-03 | suggestion view, `confirm`, `dismiss`, staleness check, ownership via ACC-04 |
| EML-NFR-01 | schema without credentials, delete-on-resolution, write-nothing paths |
