"""Unit tests for app.deliverable (visual_planner, graph_diagram, renderers).

Fully self-contained: no ChromaDB, no live LLM call, no prebuilt project
data required. Run with either pytest or plain python:

    python -m pytest tests/test_deliverable.py
    python -m tests.test_deliverable
"""

import json
import os
import tempfile

from app.deliverable.visual_planner import _extract_json, plan_visual_for_section
from app.deliverable.graph_diagram import (
    build_knowledge_graph_diagram_data,
    build_concept_table_data,
)
from app.deliverable.renderers import render_flowchart, render_diagram


# ------------------------------------------------------------------
# visual_planner._extract_json
# ------------------------------------------------------------------

def test_extract_json_parses_plain_json():
    assert _extract_json('{"visual_type": "none"}') == {"visual_type": "none"}


def test_extract_json_strips_markdown_fences():
    text = '```json\n{"visual_type": "table"}\n```'
    assert _extract_json(text) == {"visual_type": "table"}


def test_extract_json_recovers_surrounding_text():
    text = 'Sure, here you go:\n{"visual_type": "diagram"}\nHope that helps!'
    assert _extract_json(text) == {"visual_type": "diagram"}


# ------------------------------------------------------------------
# visual_planner.plan_visual_for_section short-circuit (no LLM call)
# ------------------------------------------------------------------

def test_plan_visual_short_content_returns_none_without_llm_call():
    section = {"heading": "Aside", "content": "Just a short note."}
    result = plan_visual_for_section(section)
    assert result == {"visual_type": "none"}


# ------------------------------------------------------------------
# graph_diagram.build_knowledge_graph_diagram_data
# ------------------------------------------------------------------

def test_build_knowledge_graph_diagram_data_from_fixture():
    with tempfile.TemporaryDirectory() as tmp_dir:
        kg_path = os.path.join(tmp_dir, "kg.json")
        with open(kg_path, "w") as f:
            json.dump({
                "relationships": [
                    {"source": "A", "target": "B", "relationship": "connects_to"},
                    {"source": "B", "target": "C", "relationship": "feeds"},
                ]
            }, f)

        data = build_knowledge_graph_diagram_data(knowledge_graph_path=kg_path)

        assert set(data["nodes"]) == {"A", "B", "C"}
        assert len(data["edges"]) == 2


def test_build_knowledge_graph_diagram_data_missing_file_returns_empty():
    data = build_knowledge_graph_diagram_data(
        knowledge_graph_path="/nonexistent/path/kg.json"
    )
    assert data == {"nodes": [], "edges": []}


def test_build_knowledge_graph_diagram_data_caps_to_max_nodes():
    relationships = [
        {"source": f"N{i}", "target": f"N{i+1}", "relationship": "next"}
        for i in range(20)
    ]
    with tempfile.TemporaryDirectory() as tmp_dir:
        kg_path = os.path.join(tmp_dir, "kg.json")
        with open(kg_path, "w") as f:
            json.dump({"relationships": relationships}, f)

        data = build_knowledge_graph_diagram_data(knowledge_graph_path=kg_path, max_nodes=5)
        assert len(data["nodes"]) <= 5


# ------------------------------------------------------------------
# graph_diagram.build_concept_table_data
# ------------------------------------------------------------------

def test_build_concept_table_data_from_fixtures():
    with tempfile.TemporaryDirectory() as tmp_dir:
        entities_path = os.path.join(tmp_dir, "entities.json")
        concepts_path = os.path.join(tmp_dir, "concepts.json")

        with open(entities_path, "w") as f:
            json.dump({"organizations": ["UFSC"], "people": ["Eduardo"]}, f)

        with open(concepts_path, "w") as f:
            json.dump({"core_concepts": ["Reliability", "FPGA"]}, f)

        data = build_concept_table_data(entities_path=entities_path, concepts_path=concepts_path)

        assert data["columns"] == ["Category", "Items"]
        categories = [row[0] for row in data["rows"]]
        assert "Organizations" in categories
        assert "Core Concepts" in categories


def test_build_concept_table_data_empty_when_no_data():
    data = build_concept_table_data(
        entities_path="/nonexistent/entities.json",
        concepts_path="/nonexistent/concepts.json",
    )
    assert data == {"columns": [], "rows": []}


# ------------------------------------------------------------------
# renderers.render_flowchart / render_diagram
# ------------------------------------------------------------------

def test_render_flowchart_creates_png():
    with tempfile.TemporaryDirectory() as tmp_dir:
        out_path = os.path.join(tmp_dir, "flow")
        result_path = render_flowchart(["Step 1", "Step 2", "Step 3"], out_path)
        assert os.path.exists(result_path)
        assert result_path.endswith(".png")


def test_render_diagram_creates_png():
    with tempfile.TemporaryDirectory() as tmp_dir:
        out_path = os.path.join(tmp_dir, "diagram")
        result_path = render_diagram(
            ["A", "B"],
            [{"from": "A", "to": "B", "label": "relates_to"}],
            out_path,
        )
        assert os.path.exists(result_path)
        assert result_path.endswith(".png")


def test_render_flowchart_requires_steps():
    try:
        render_flowchart([], "/tmp/should_not_be_created")
        assert False, "expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    import sys
    import pytest as _pytest
    sys.exit(_pytest.main([__file__, "-v"]))
