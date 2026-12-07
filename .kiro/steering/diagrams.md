---
inclusion: manual
---

# HuntFlow — Architecture Diagrams

- [UML Use Case](../../diagrams/use-case.puml) shows the committed tracker and read-only MCP tool, optional job discovery, and optional Gmail suggestions. The job seeker confirms or dismisses suggestions.
- [UML Deployment](../../diagrams/deployment.puml) shows a proposed beta deployment with the app and HuntFlow MCP endpoint in one runtime. The hosting provider, frontend framework, and final deployment topology are open. Optional job-source and Gmail connections are identified separately.

Render from the workspace root with `plantuml -tsvg diagrams/use-case.puml diagrams/deployment.puml`.
