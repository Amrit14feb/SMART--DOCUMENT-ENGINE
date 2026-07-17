"""Builds diagram-ready data straight from already-extracted knowledge.

Unlike visual_planner.py, this needs no LLM call: the knowledge extraction
stage has already turned the document into structured entities and
relationships (data/knowledge/*.json). This module just reshapes that data
into the {nodes, edges} format the diagram renderer expects, so every
generated deliverable can include a real relationship diagram even if the
LLM-based per-section planning is unavailable.
"""

import json


def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def build_knowledge_graph_diagram_data(
    knowledge_graph_path="data/knowledge/knowledge_graph.json",
    max_nodes=14,
):
    """Turn the extracted knowledge graph into {nodes, edges} diagram data.

    Keeps the most-connected entities if the graph is larger than max_nodes,
    so the rendered diagram stays readable instead of an unreadable hairball.
    """

    kg = _load_json(knowledge_graph_path, {"entities": {}, "relationships": []})
    relationships = kg.get("relationships", [])

    if not relationships:
        return {"nodes": [], "edges": []}

    # Count how connected each entity is, to keep the most central ones.
    degree = {}
    for rel in relationships:
        source = rel.get("source", "").strip()
        target = rel.get("target", "").strip()
        if not source or not target:
            continue
        degree[source] = degree.get(source, 0) + 1
        degree[target] = degree.get(target, 0) + 1

    kept_nodes = set(
        sorted(degree, key=degree.get, reverse=True)[:max_nodes]
    )

    edges = []
    for rel in relationships:
        source = rel.get("source", "").strip()
        target = rel.get("target", "").strip()
        relationship = rel.get("relationship", "").strip()

        if source in kept_nodes and target in kept_nodes:
            edges.append({"from": source, "to": target, "label": relationship})

    return {"nodes": sorted(kept_nodes), "edges": edges}


def build_concept_table_data(
    entities_path="data/knowledge/entities.json",
    concepts_path="data/knowledge/concepts.json",
):
    """Turn extracted entities + concepts into {columns, rows} table data.

    Produces a simple "Category | Items" overview table, again with no LLM
    call required.
    """

    entities = _load_json(entities_path, {})
    concepts = _load_json(concepts_path, {})

    rows = []

    label_map = {
        "organizations": "Organizations",
        "people": "People",
        "technologies": "Technologies",
        "locations": "Locations",
    }

    for key, label in label_map.items():
        items = entities.get(key) or []
        if items:
            rows.append([label, ", ".join(items)])

    core_concepts = concepts.get("core_concepts") or []
    if core_concepts:
        rows.append(["Core Concepts", ", ".join(core_concepts)])

    if not rows:
        return {"columns": [], "rows": []}

    return {"columns": ["Category", "Items"], "rows": rows}
