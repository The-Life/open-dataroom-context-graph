"""Build context graphs from dataroom metadata and source documents."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from dataroom_context_graph.documents import extract_document_text, iter_supported_documents
from dataroom_context_graph.models import (
    ContextGraph,
    Edge,
    EntityEvidence,
    EvidenceMention,
    GraphSummary,
    Node,
)


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "unknown"


def load_metadata(dataroom: Path) -> dict[str, Any]:
    metadata_path = dataroom / "metadata" / "entities.json"
    if not metadata_path.exists():
        raise FileNotFoundError(f"Expected metadata file at {metadata_path}")
    return json.loads(metadata_path.read_text(encoding="utf-8"))


def build_context_graph(dataroom: Path) -> tuple[ContextGraph, list[EntityEvidence]]:
    dataroom = dataroom.resolve()
    metadata = load_metadata(dataroom)
    nodes: dict[str, Node] = {}
    edges: list[Edge] = []

    def add_node(node: Node) -> None:
        nodes[node.id] = node

    def add_edge(source: str, target: str, type_: str, **properties: Any) -> None:
        edges.append(Edge(source=source, target=target, type=type_, properties=properties))

    company = metadata.get("company", {})
    company_name = company.get("name", "Unknown Company")
    company_id = f"company:{slugify(company_name)}"
    add_node(Node(id=company_id, type="company", label=company_name, properties=company))

    for customer in metadata.get("customers", []):
        label = customer.get("name", "Unknown Customer")
        node_id = f"customer:{slugify(label)}"
        add_node(Node(id=node_id, type="customer", label=label, properties=customer))
        add_edge(company_id, node_id, "HAS_CUSTOMER")

    for vendor in metadata.get("vendors", []):
        label = vendor.get("name", "Unknown Vendor")
        node_id = f"vendor:{slugify(label)}"
        add_node(Node(id=node_id, type="vendor", label=label, properties=vendor))
        add_edge(company_id, node_id, "USES_VENDOR", risk_level=vendor.get("risk_level"))

    for employee in metadata.get("employees", []):
        label = employee.get("name", "Unknown Employee")
        node_id = f"employee:{slugify(label)}"
        add_node(Node(id=node_id, type="employee", label=label, properties=employee))
        add_edge(company_id, node_id, "EMPLOYS", role=employee.get("role"))

    for key, value in metadata.get("revenue", {}).items():
        node_id = f"revenue:{key}"
        add_node(
            Node(
                id=node_id,
                type="revenue_metric",
                label=key.replace("_", " ").title(),
                properties={"metric": key, "value": value},
            )
        )
        add_edge(company_id, node_id, "HAS_REVENUE_METRIC")

    document_nodes = add_document_nodes(dataroom, add_node)

    for risk in metadata.get("risks", []):
        risk_id = f"risk:{risk.get('id', slugify(risk.get('title', 'risk')))}"
        add_node(Node(id=risk_id, type="risk", label=risk.get("title", risk_id), properties=risk))
        add_edge(company_id, risk_id, "HAS_RISK", severity=risk.get("severity"))
        for doc in risk.get("source_documents", []):
            doc_id = document_nodes.get(doc)
            if doc_id:
                add_edge(risk_id, doc_id, "SUPPORTED_BY")

    evidence = build_evidence_index(dataroom, nodes.values())
    for item in evidence:
        for mention in item.mentions:
            doc_id = document_nodes.get(mention.document)
            if doc_id:
                add_edge(item.entity_id, doc_id, "MENTIONED_IN", location=mention.location)

    graph = ContextGraph(
        summary=GraphSummary(
            node_count=len(nodes),
            edge_count=len(edges),
            evidence_entity_count=len(evidence),
            document_count=len(document_nodes),
        ),
        nodes=list(nodes.values()),
        edges=edges,
    )
    return graph, evidence


def add_document_nodes(dataroom: Path, add_node) -> dict[str, str]:
    document_nodes: dict[str, str] = {}
    for path in iter_supported_documents(dataroom):
        relative = path.relative_to(dataroom).as_posix()
        if relative.startswith("metadata/"):
            continue
        node_id = f"document:{slugify(relative)}"
        document_nodes[relative] = node_id
        add_node(
            Node(
                id=node_id,
                type="document",
                label=relative,
                properties={"path": relative, "suffix": path.suffix.lower()},
            )
        )
    return document_nodes


def build_evidence_index(dataroom: Path, nodes: list[Node] | Any) -> list[EntityEvidence]:
    docs = []
    for path in iter_supported_documents(dataroom):
        relative = path.relative_to(dataroom).as_posix()
        if relative.startswith("metadata/"):
            continue
        docs.append((relative, extract_document_text(path)))

    evidence: list[EntityEvidence] = []
    for node in nodes:
        if node.type == "document":
            continue
        mentions: list[EvidenceMention] = []
        for relative, text in docs:
            snippet = first_snippet(text, node.label)
            if snippet is not None:
                mentions.append(EvidenceMention(document=relative, snippet=snippet, location="text"))
        if mentions:
            evidence.append(EntityEvidence(entity_id=node.id, entity_label=node.label, mentions=mentions))
    return evidence


def first_snippet(text: str, needle: str, radius: int = 90) -> str | None:
    if not needle:
        return None
    index = text.lower().find(needle.lower())
    if index < 0:
        return None
    start = max(0, index - radius)
    end = min(len(text), index + len(needle) + radius)
    snippet = re.sub(r"\s+", " ", text[start:end]).strip()
    return snippet
