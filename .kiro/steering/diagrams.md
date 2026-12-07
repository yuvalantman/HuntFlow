---
inclusion: auto
name: diagrams
description: HuntFlow UML use case and deployment diagrams. Use when discussing actors, use cases, architecture, deployment, MCP placement or how components connect.
---

# HuntFlow — Architecture Diagrams

Update a diagram in the same change as the code or steering it describes. Render from the workspace root: `plantuml -tsvg diagrams/*.puml`.

## Use case

Actors, all Wave 1–3 use cases, and which ones the AI assistant reaches through MCP.

#[[file:diagrams/use-case.puml]]

## Deployment

The local beta: one computer runs the browser, Kiro, the optional Gmail MCP server and the HuntFlow process with its SQLite file.

#[[file:diagrams/deployment.puml]]
