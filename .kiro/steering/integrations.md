---
inclusion: fileMatch
fileMatchPattern: ["app/jobs/**", "app/integrations/**", "mcp_server/**", "docs/third-party.md"]
---

# HuntFlow — External Integrations

The single source for job-source and Gmail rules. Core privacy rules are in `constraints.md`.

## HuntFlow MCP server

- Exposes only the tools listed in `tech.md`. A new tool needs a spec requirement, a reason and the negative tests in `testing.md`.
- Document each tool's purpose, arguments, returned fields and the Kiro configuration (URL, token placeholder) in the README.
- Tool output is data for the assistant. Do not put instructions to the assistant in tool output.

## Job source (Wave 2)

- Exactly one source that explicitly permits programmatic access. Before writing the client, record its terms, allowed storage and reuse, attribution and rate limits in `docs/third-party.md`.
- Respect the rate limits; retrieval runs only from HuntFlow (button or schedule), never from an MCP call.
- Show attribution wherever postings appear, if the terms require it.
- Store only the posting fields matching needs, plus the source link.
- Tests and the demo use a shareable sample dataset, so they work when the API is down.

## Gmail via the assistant (Wave 3)

- HuntFlow never connects to Gmail. The user asks their assistant; the assistant reads recent mail through an existing third-party Gmail MCP server and sends HuntFlow only sender address, subject, a snippet of at most 500 characters and the received time, through `submit_email_update`.
- Before use, review the Gmail MCP server's source, licence and requested permissions; record the review in `docs/third-party.md`. Use read-only access only, with the user's explicit consent, and document its setup in the README.
- Keep the email fields only while the suggestion is pending; clear them when the suggestion is confirmed or dismissed, keeping only the resulting status change.
- Tests and the demo use synthetic sample emails sent through the same tool, so no inbox is required.
