from dataroom_context_graph.builder import build_context_graph


def test_build_context_graph_creates_core_entity_nodes_and_edges(mini_dataroom):
    graph, evidence = build_context_graph(mini_dataroom)

    node_ids = {node.id for node in graph.nodes}
    edge_types = {edge.type for edge in graph.edges}

    assert "company:northstar-dental-group" in node_ids
    assert "customer:buckeye-family-health-plan" in node_ids
    assert "vendor:clouddent-practice-systems" in node_ids
    assert "risk:R-001" in node_ids
    assert "revenue:2025_total_millions" in node_ids
    assert "HAS_CUSTOMER" in edge_types
    assert "USES_VENDOR" in edge_types
    assert "HAS_RISK" in edge_types
    assert "SUPPORTED_BY" in edge_types
    assert evidence


def test_evidence_index_finds_mentions_in_markdown_and_excel(mini_dataroom):
    _, evidence = build_context_graph(mini_dataroom)

    by_entity = {item.entity_id: item for item in evidence}

    assert "company:northstar-dental-group" in by_entity
    docs = {mention.document for mention in by_entity["company:northstar-dental-group"].mentions}
    assert "cim.md" in docs
    assert "revenue_summary.xlsx" in docs
