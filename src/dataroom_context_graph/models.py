"""Graph and evidence data models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Node(BaseModel):
    id: str
    type: str
    label: str
    properties: dict[str, Any] = Field(default_factory=dict)


class Edge(BaseModel):
    source: str
    target: str
    type: str
    properties: dict[str, Any] = Field(default_factory=dict)


class EvidenceMention(BaseModel):
    document: str
    snippet: str
    location: str | None = None


class EntityEvidence(BaseModel):
    entity_id: str
    entity_label: str
    mentions: list[EvidenceMention] = Field(default_factory=list)


class GraphSummary(BaseModel):
    node_count: int
    edge_count: int
    evidence_entity_count: int
    document_count: int


class ContextGraph(BaseModel):
    summary: GraphSummary
    nodes: list[Node]
    edges: list[Edge]
