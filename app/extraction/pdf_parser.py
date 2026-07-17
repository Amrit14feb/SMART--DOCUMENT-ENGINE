import fitz
import json
import os

from schemas.document_schemas import DOCUMENT


def extract_pdf(
    pdf_path="data/pdfs/sample.pdf",
    output_path="data/extracted/extracted_document.json",
    doc_id="DOC001",
):
    """Extract raw text + metadata from a PDF into the project's document schema.

    Returns the extracted document dict (also saved to output_path).
    """

    doc = fitz.open(pdf_path)

    document = DOCUMENT.copy()
    document["doc_id"] = doc_id
    document["source_file"] = os.path.basename(pdf_path)

    metadata = doc.metadata
    document["title"] = metadata.get("title", "Unknown Title")
    document["metadata"] = {
        "author": metadata.get("author", "Unknown"),
        "producer": metadata.get("producer", "Unknown"),
        "creation_date": metadata.get("creationDate", "Unknown"),
    }

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")

        document["pages"].append({
            "page_number": page_num + 1,
            "raw_text": text,
            "char_count": len(text),
        })

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(document, f, indent=4, ensure_ascii=False)

    print("\nEXTRACTION COMPLETE\n")
    print(f"Pages extracted: {len(document['pages'])}")
    print(f"Title: {document['title']}")
    print("\nSaved to:")
    print(output_path)

    return document


if __name__ == "__main__":
    extract_pdf()
