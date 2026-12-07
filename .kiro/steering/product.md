---
inclusion: always
---

# HuntFlow — Product Overview

HuntFlow gives job seekers one place to track applications, deadlines, and follow-ups. Today those records are often scattered across spreadsheets, notes, and job sites, leading to missed deadlines and duplicate applications. Optional job discovery helps users understand why a posting fits their profile.

| Wave | Scope |
| --- | --- |
| 1 — Committed tracker and MCP | Create, view, edit, and delete applications. Validate status transitions, prevent duplicates, flag stalled applications, manage deadlines and follow-up reminders, and group applications by status. The HuntFlow MCP server exposes one validated, read-only tool that lists stalled applications. The assistant can use those results to draft follow-ups for user review. |
| 2 — Optional job discovery | Add a profile with skills, locations, seniority, and excluded companies. Retrieve postings from one permitted source, explain rule-based matches, let users track a posting in one action, and offer match search through MCP. If time allows, schedule retrieval and send in-app alerts above the user's threshold without repeat alerts. |
| 3 — Optional email detection | After Waves 1 and 2, and with user consent, an assistant may read recent messages through an approved third-party Gmail MCP server. HuntFlow suggests a status change for the user to confirm or dismiss. |

Users decide where to apply and personally submit every application and send every email. Automatic submission or sending, additional job sources, mobile apps, payments, recruiter features, multi-user collaboration, and ML-based matching are out of scope.

See [architecture diagrams](diagrams.md) and [privacy and source constraints](constraints.md).
