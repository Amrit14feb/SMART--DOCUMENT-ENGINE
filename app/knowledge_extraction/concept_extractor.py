import json
import os

from app.reasoning.llm import llm


CONCEPT_PROMPT = """You are an expert research analyst.

Analyze the document and identify the major concepts,
themes and research areas discussed.

Return ONLY valid JSON.

Format:

{{
    "core_concepts": []
}}

Rules:

1. Extract concepts, not entities.
2. Extract research themes.
3. Remove duplicates.
4. Keep concepts concise.
5. Return JSON only.

Example:

{{
    "core_concepts": [
        "Artificial Intelligence",
        "Machine Learning",
        "Computer Vision"
    ]
}}

DOCUMENT:

{sample_text}
"""


def _strip_markdown_fences(raw_output):
    if raw_output.startswith("```json"):
        raw_output = raw_output.replace("```json", "")
    if raw_output.startswith("```"):
        raw_output = raw_output.replace("```", "")
    if raw_output.endswith("```"):
        raw_output = raw_output[:-3]
    return raw_output.strip()


def extract_concepts(
    chunks_path="data/normalized/chunked_document.json",
    output_path="data/knowledge/concepts.json",
    num_sample_chunks=20,
):
    """Extract core concepts/themes from a document.

    Returns the concepts dict (also saved to output_path).
    """

    with open(chunks_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    sample_text = ""
    for chunk in document["chunks"][:num_sample_chunks]:
        sample_text += chunk["text"]
        sample_text += "\n\n"

    prompt = CONCEPT_PROMPT.format(sample_text=sample_text)

    print("\nExtracting concepts...\n")
    response = llm.invoke(prompt)
    raw_output = _strip_markdown_fences(response.content.strip())

    concepts = json.loads(raw_output)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(concepts, f, indent=4, ensure_ascii=False)

    print("\n===================================")
    print("CONCEPT EXTRACTION COMPLETE")
    print("Saved:")
    print(output_path)
    print("===================================")

    return concepts


if __name__ == "__main__":
    extract_concepts()
