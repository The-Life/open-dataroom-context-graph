# Product Spec: open-dataroom-context-graph

## Goal

Convert a business dataroom into a portable, evidence-backed context graph that AI analysts and RAG systems can inspect.

## v0.1 scope

- Read metadata from `metadata/entities.json` when present.
- Scan markdown, JSON, YAML, text, and Excel files for entity mentions.
- Generate graph nodes and edges with source-document support.
- Write JSON, Markdown, and HTML artifacts.

## Non-goals

- No LLM extraction in v0.1.
- No private-data cloud service.
- No graph database dependency.
