"""Artifact writers for context graph outputs."""

from __future__ import annotations

import html
import json
from pathlib import Path

from dataroom_context_graph.models import ContextGraph, EntityEvidence


def write_outputs(graph: ContextGraph, evidence: list[EntityEvidence], output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "graph.json").write_text(
        json.dumps(graph.model_dump(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output / "evidence_index.json").write_text(
        json.dumps([item.model_dump() for item in evidence], indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "report.md").write_text(render_markdown(graph, evidence), encoding="utf-8")
    (output / "graph.html").write_text(render_html(graph, evidence), encoding="utf-8")


def render_markdown(graph: ContextGraph, evidence: list[EntityEvidence]) -> str:
    lines = [
        "# Dataroom Context Graph Report",
        "",
        "## Summary",
        "",
        f"- Nodes: {graph.summary.node_count}",
        f"- Edges: {graph.summary.edge_count}",
        f"- Documents: {graph.summary.document_count}",
        f"- Entities with evidence: {graph.summary.evidence_entity_count}",
        "",
        "## Node Types",
        "",
    ]
    counts: dict[str, int] = {}
    for node in graph.nodes:
        counts[node.type] = counts.get(node.type, 0) + 1
    for type_, count in sorted(counts.items()):
        lines.append(f"- {type_}: {count}")
    lines.extend(["", "## Evidence Highlights", ""])
    for item in evidence[:15]:
        docs = ", ".join(sorted({mention.document for mention in item.mentions}))
        lines.append(f"- **{item.entity_label}**: {docs}")
    return "\n".join(lines).strip() + "\n"


def render_html(graph: ContextGraph, evidence: list[EntityEvidence]) -> str:
    node_rows = "\n".join(
        f"<tr><td><code>{html.escape(node.id)}</code></td><td>{html.escape(node.type)}</td><td>{html.escape(node.label)}</td></tr>"
        for node in graph.nodes
    )
    evidence_rows = "\n".join(
        f"<tr><td>{html.escape(item.entity_label)}</td><td>{html.escape(', '.join(sorted({m.document for m in item.mentions})))}</td></tr>"
        for item in evidence
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Dataroom Context Graph</title>
  <style>body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:2rem;color:#111827}}table{{border-collapse:collapse;width:100%;margin:1rem 0}}td,th{{border:1px solid #d1d5db;padding:.5rem;text-align:left}}th{{background:#111827;color:white}}code{{background:#f3f4f6;padding:.1rem .25rem;border-radius:4px}}.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem}}.card{{background:#f9fafb;border:1px solid #d1d5db;border-radius:8px;padding:1rem}}</style>
</head>
<body>
<h1>Dataroom Context Graph</h1>
<div class="cards"><div class="card"><b>Nodes</b><br>{graph.summary.node_count}</div><div class="card"><b>Edges</b><br>{graph.summary.edge_count}</div><div class="card"><b>Documents</b><br>{graph.summary.document_count}</div><div class="card"><b>Evidence entities</b><br>{graph.summary.evidence_entity_count}</div></div>
<h2>Nodes</h2><table><thead><tr><th>ID</th><th>Type</th><th>Label</th></tr></thead><tbody>{node_rows}</tbody></table>
<h2>Evidence</h2><table><thead><tr><th>Entity</th><th>Documents</th></tr></thead><tbody>{evidence_rows}</tbody></table>
</body></html>
"""
