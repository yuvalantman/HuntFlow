---
inclusion: always
---

# HuntFlow — Domain Context

## Ownership

A **User** owns their applications, reminders, profile, posting matches, alerts, suggestions and MCP tokens. Every record belongs to exactly one user, and every rule below applies within that user's data only.

## Application tracker

An **Application** is a tracked opportunity: company, role, status, optional deadline, optional notes and optional `portal_url` (the employer's candidate-portal page, `http` or `https` only). Never store portal usernames or passwords.

- **Statuses** — use exactly these names in the UI, API, MCP and tests: Saved, Applied, Interviewing, Offer, Rejected, Withdrawn. Status changes are validated in the service layer; the exact transition matrix is defined and tested in the tracker spec.
- **Duplicates** — reject a second application with the same company and role for the same user. Every entry point uses the same check: the web form, `add_application` and `track_posting`. Normalization (case, whitespace) is decided in the tracker spec.
- **Deadlines, reminders and stalled flags** are distinct. A deadline is set by the user; a follow-up reminder is a user-scheduled nudge; an application is stalled when it has had no qualifying update for the user's configured number of days. Defaults and qualifying updates are defined in the tracker spec.
- The **dashboard** groups applications by status and shows stalled flags and upcoming deadlines and reminders.

## Discovery (Wave 2)

A **Posting** comes from the single approved job source. Score it deterministically against the profile's skills, locations and seniority; filter out excluded companies before scoring. Every score shows a plain-language reason, such as "Matched three skills and a preferred location." Weights and scale are defined in the discovery spec. Tracking a posting creates a Saved application through the normal duplicate check. Alerts, if built, fire only above the user's threshold and at most once per user and posting.

## Email suggestions (Wave 3)

An **email update** is the sender address, subject, a short snippet and the received time, passed by the assistant. HuntFlow matches it to one of the user's applications by company name and sender domain, and classifies it with rules as interview invitation, rejection, offer or unrelated. A relevant match creates a **Suggestion**. The user confirms or dismisses it; a confirmed suggestion goes through normal status validation. Data rules: `constraints.md` and `integrations.md`.
