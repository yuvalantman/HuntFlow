---
inclusion: fileMatch
fileMatchPattern: ["app/**", "mcp_server/**", "tests/**", "migrations/**", ".kiro/specs/**"]
---

# HuntFlow — Design Context

Kiro does not add other documents to a spec's context on its own. This file brings in the cross-cutting design (architecture, data model, shared mechanisms, decisions D-01…D-18 and risks) whenever code, tests, migrations or specs are being worked on. Feature-specific design stays in `.kiro/specs/<feature>/design.md`; this file adds no rules of its own.

#[[file:docs/design/design-overview.md]]
