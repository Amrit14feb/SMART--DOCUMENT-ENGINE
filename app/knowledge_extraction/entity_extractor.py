import json
import os

from app.reasoning.llm import llm


ENTITY_PROMPT = """You are an expert document intelligence system.

Analyze the document and extract all important entities.

Return ONLY valid JSON.

Format:

{{
    "organizations": [],
    "people": [],
    "technologies": [],
    "locations": []
}}

Rules:
1. Do not explain anything.
2. Return JSON only.
3. Remove duplicates.
4. Extract only important entities.

DOCUMENT:

{sample_text}
"""


def extract_entities(
    chunks_path="data/normalized/chunked_document.json",
    output_path="data/knowledge/entities.json",
    num_sample_chunks=10,
):
    """Extract organizations/people/technologies/locations from a document.

    Returns the entities dict (also saved to output_path).
    """

    with open(chunks_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    sample_text = ""
    for chunk in document["chunks"][:num_sample_chunks]:
        sample_text += chunk["text"]
        sample_text += "\n\n"

    prompt = ENTITY_PROMPT.format(sample_text=sample_text)

    print("\nExtracting entities...\n")
    response = llm.invoke(prompt)
    raw_output = response.content.strip()

    entities = json.loads(raw_output)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(entities, f, indent=4, ensure_ascii=False)

    print("\n=====================================")
    print("ENTITY EXTRACTION COMPLETE")
    print("Saved:")
    print(output_path)
    print("=====================================\n")

    return entities


if __name__ == "__main__":
    extract_entities()
