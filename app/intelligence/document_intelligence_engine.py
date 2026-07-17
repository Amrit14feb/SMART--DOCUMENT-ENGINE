"""End-to-end orchestrator: PDF in, finished Word/PDF deliverable out.

This ties together every pipeline stage that used to only run as separate,
manually-invoked scripts. Each stage function it calls still works fine on
its own (via `python -m app.<stage>.<module>`), but this is the one place
that runs them all in order, so a single call turns a PDF into a
polished, visually-differentiated report.
"""

import os

from app.extraction.pdf_parser import extract_pdf
from app.normalization.text_normalizer import normalize_document
from app.normalization.chunk_engine import build_chunks
from app.embeddings.embedder import generate_embeddings

from app.classification.classification_engine import classify_document
from app.knowledge_extraction.entity_extractor import extract_entities
from app.knowledge_extraction.concept_extractor import extract_concepts
from app.knowledge_extraction.relationship_extractor import extract_relationships
from app.knowledge_extraction.knowledge_builder import build_knowledge_graph

from app.intelligence.structured_report_generator import generate_structured_report_with_evidence
from app.deliverable.visual_planner import plan_visuals_for_report
from app.deliverable.graph_diagram import (
    build_knowledge_graph_diagram_data,
    build_concept_table_data,
)

from app.exporters.docx_exporter import export_report
from app.exporters.pdf_exporter import export_pdf
from app.visualization.graph_visualizer import build_interactive_graph


PIPELINE_STAGES = [
    "Extracting PDF",
    "Normalizing text",
    "Chunking document",
    "Generating embeddings",
    "Classifying document",
    "Extracting entities",
    "Extracting concepts",
    "Extracting relationships",
    "Building knowledge graph",
    "Generating deliverable",
]


def _append_knowledge_graph_sections(report):
    """Append two deterministic, LLM-free sections built straight from the
    extracted knowledge graph, so every report ships with at least one
    diagram and one table even if the per-section visual planner (which
    does need the LLM) is unavailable or conservative.
    """

    diagram_data = build_knowledge_graph_diagram_data()
    if diagram_data.get("nodes"):
        report["sections"].append({
            "heading": "Knowledge Graph Overview",
            "content": (
                "The diagram below shows the most connected entities and "
                "relationships extracted directly from the source document."
            ),
            "visual": {"visual_type": "diagram", "diagram": diagram_data},
        })

    table_data = build_concept_table_data()
    if table_data.get("rows"):
        report["sections"].append({
            "heading": "Key Entities & Concepts",
            "content": (
                "A structured overview of the organizations, people, "
                "technologies, locations, and core concepts identified in "
                "the document."
            ),
            "visual": {"visual_type": "table", "table": table_data},
        })

    return report


def run_document_pipeline(pdf_path, output_basename="report", on_stage=None):
    """Run the full pipeline: PDF -> extracted -> normalized -> chunked ->
    embedded -> classified -> knowledge graph -> visually-differentiated
    Word + PDF + interactive HTML deliverables.

    Args:
        pdf_path: path to the input PDF.
        output_basename: filename (without extension) used for the
            generated docx/pdf/html, so callers processing multiple
            documents (e.g. a web server) can keep outputs separate.
        on_stage: optional callback `(stage_index, total_stages, stage_name)`,
            called before each stage starts. Used by the web API to report
            live progress; safe to leave as None for CLI use.

    Returns a dict with paths to every generated output file.
    """

    total = len(PIPELINE_STAGES)

    def _report_stage(i):
        name = PIPELINE_STAGES[i - 1]
        print(f"[{i}/{total}] {name}...")
        if on_stage:
            on_stage(i, total, name)

    print("\n========== DOCUMENT INTELLIGENCE ENGINE ==========\n")

    _report_stage(1)
    extract_pdf(pdf_path=pdf_path)

    _report_stage(2)
    normalize_document()

    _report_stage(3)
    build_chunks()

    _report_stage(4)
    generate_embeddings()

    _report_stage(5)
    classify_document()

    _report_stage(6)
    extract_entities()

    _report_stage(7)
    extract_concepts()

    _report_stage(8)
    extract_relationships()

    _report_stage(9)
    build_knowledge_graph()

    _report_stage(10)
    report = generate_structured_report_with_evidence()
    report = plan_visuals_for_report(report)
    report = _append_knowledge_graph_sections(report)

    os.makedirs("outputs", exist_ok=True)

    docx_path = export_report(report, f"outputs/{output_basename}.docx")
    pdf_out_path = export_pdf(report, f"outputs/{output_basename}.pdf")
    html_path = build_interactive_graph(
        output_path=f"outputs/{output_basename}_knowledge_graph.html"
    )

    print("\n========== PIPELINE COMPLETE ==========")
    print(f"Word deliverable:      {docx_path}")
    print(f"PDF deliverable:       {pdf_out_path}")
    print(f"Interactive graph:     {html_path}")
    print("========================================\n")

    return {
        "docx": docx_path,
        "pdf": pdf_out_path,
        "interactive_graph": html_path,
        "report": report,
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python -m app.intelligence.document_intelligence_engine <path-to-pdf>")
        sys.exit(1)

    run_document_pipeline(sys.argv[1])