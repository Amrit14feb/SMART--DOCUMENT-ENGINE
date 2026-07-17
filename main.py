"""Command-line entry point for the Document Intelligence Engine.

Usage:
    python main.py path/to/document.pdf

Runs the full pipeline (extraction -> normalization -> chunking ->
embedding -> classification -> knowledge extraction -> report generation
with visual planning) and writes a Word doc, a PDF, and an interactive
knowledge-graph HTML view to outputs/.
"""

import sys

from app.intelligence.document_intelligence_engine import run_document_pipeline


def main():
    if len(sys.argv) < 2:
        print("\nDOCUMENT INTELLIGENCE ENGINE\n")
        print("Usage: python main.py path/to/document.pdf")
        sys.exit(1)

    pdf_path = sys.argv[1]
    run_document_pipeline(pdf_path)


if __name__ == "__main__":
    main()
