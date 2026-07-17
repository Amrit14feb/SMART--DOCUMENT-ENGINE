import json
import re


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\n+", "\n", text)
    text = text.strip()
    return text


def normalize_document(
    input_path="data/extracted/extracted_document.json",
    output_path="data/normalized/normalized_document.json",
):
    """Clean whitespace/newlines in every extracted page.

    Returns the normalized document dict (also saved to output_path).
    """

    with open(input_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    normalized_pages = []
    for page in document["pages"]:
        cleaned = clean_text(page["raw_text"])
        normalized_pages.append({
            "page_number": page["page_number"],
            "clean_text": cleaned,
            "char_count": len(cleaned),
        })

    normalized_document = {
        "doc_id": document["doc_id"],
        "title": document["title"],
        "pages": normalized_pages,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(normalized_document, f, indent=4, ensure_ascii=False)

    print("\nNORMALIZATION COMPLETE\n")
    print(f"Pages normalized: {len(normalized_pages)}")

    return normalized_document


if __name__ == "__main__":
    normalize_document()
