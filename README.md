# open-dataroom-context-graph

Build an evidence-backed context graph from a business dataroom. v0.1 is designed to work directly with [`synthetic-dataroom-generator`](../synthetic-dataroom-generator), turning generated documents and metadata into graph artifacts that downstream RAG systems, analysts, and eval harnesses can query.

## Install

```bash
pip install -e ".[dev]"
```

## Quick start

```bash
dataroom-context-graph build \
  --input ../synthetic-dataroom-generator/tmp/generated-northstar \
  --output ./tmp/northstar-graph
```

Outputs:

```text
tmp/northstar-graph/
  graph.json
  evidence_index.json
  report.md
  graph.html
```

## What the graph contains

- Company, customer, vendor, employee, risk, revenue-metric, and document nodes
- Edges such as `HAS_CUSTOMER`, `USES_VENDOR`, `HAS_RISK`, `SUPPORTED_BY`, and `MENTIONED_IN`
- Evidence spans showing where entities are mentioned in markdown, YAML/JSON, and Excel documents

## Public-roadmap

- v0.1: deterministic graph builder over synthetic dataroom metadata and documents
- v0.2: SQLite export and richer evidence spans
- v0.3: MCP server for `search_graph`, `get_entity`, and `trace_claim`

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check .
```

## License

MIT
