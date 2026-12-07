---
inclusion: always
---

# HuntFlow — Product Overview

Job seekers lose deadlines, forget follow-ups and apply twice to the same role because their applications are scattered across spreadsheets, notes and job sites. HuntFlow is a web application where each job seeker has a personal account and tracks every application in one place. It can fetch postings from one permitted job source and explain why each one fits the user's profile. A HuntFlow MCP server lets the user's own AI assistant ask about applications and matches and add new applications.

## How AI fits in

HuntFlow has no built-in chat and calls no language model. AI features run only when the user asks their own MCP-connected assistant (Kiro for the demo). The tracker and job retrieval work without any AI. Email is read by the assistant through an existing Gmail MCP server, only when the user asks; HuntFlow itself never connects to Gmail.

## Scope

| Wave | Scope |
| --- | --- |
| 1 — Committed | Accounts: sign up, log in, log out, delete account. Create, view, edit and delete applications, including an optional portal link. Validated status transitions, duplicate prevention, deadlines, follow-up reminders, stalled flags and a dashboard grouped by status. Personal MCP access token and the Wave 1 MCP tools (see `tech.md`). |
| 2 — Stretch | Profile (skills, locations, seniority, excluded companies). Postings from one permitted source, rule-based scores with plain-language reasons, one-click tracking, MCP match search and tracking. If time allows: scheduled retrieval and in-app alerts above the user's threshold, never repeated for the same posting. |
| 3 — Stretch, after Waves 1–2 | With consent, the assistant passes details of recent emails it read through a Gmail MCP server to HuntFlow, which suggests a status change for the user to confirm or dismiss. |

Wave 1 deliberately extends the proposal, which committed one read-only MCP tool, with accounts and the further MCP tools listed in `tech.md` (team decision, 7 Dec 2026; rationale in `docs/ai-log/2026-12-07-steering-decisions.md`).

Accounts keep each user's data separate. They are not multi-user collaboration: there is no sharing between users.

## Out of scope

Submitting applications or sending email on the user's behalf; changing status from an email without confirmation; storing full emails; storing third-party portal credentials or logging in to job portals automatically; scraping sites that forbid it; more than one job source; ML-based matching; mobile apps; payments; recruiter features; sharing between users; OAuth/social login, email verification, password reset and admin roles; public hosting and web-hosted assistant connectors (e.g. claude.ai, ChatGPT).
