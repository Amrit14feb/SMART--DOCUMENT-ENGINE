import json
import os
import time

from app.reasoning.llm import llm


RELATIONSHIP_PROMPT = """You are an expert knowledge graph extraction system.

Extract relationships from this chunk.

Known entities:

{entities}

Return ONLY valid JSON.

Format:

[
    {{
        "source": "",
        "relationship": "",
        "target": ""
    }}
]

Rules:

1. Extract factual relationships only.
2. Use concise relationship names.
3. No explanations.
4. No markdown.
5. Return JSON only.
6. If no relationship exists return []

CHUNK:

{chunk_text}
"""


def extract_relationships(
    chunks_path="data/normalized/chunked_document.json",
    entities_path="data/knowledge/entities.json",
    output_path="data/knowledge/relationships.json",
    sleep_seconds=1,
):
    """Extract entity relationships chunk-by-chunk via the LLM, deduplicated.

    Returns the list of relationships (also saved to output_path).
    """

    with open(chunks_path, "r", encoding="utf-8") as f:
        document = json.load(f)

    with open(entities_path, "r", encoding="utf-8") as f:
        entities = json.load(f)

    all_relationships = []
    chunks = document["chunks"]

    print(f"\nTotal chunks: {len(chunks)}\n")

    for idx, chunk in enumerate(chunks):
        print(f"\nProcessing Chunk {idx + 1}/{len(chunks)}")

        prompt = RELATIONSHIP_PROMPT.format(
            entities=json.dumps(entities, indent=2),
            chunk_text=chunk["text"],
        )

        try:
            response = llm.invoke(prompt)
            raw_output = response.content.strip()
            relationships = json.loads(raw_output)
            all_relationships.extend(relationships)
            print(f"Relationships found: {len(relationships)}")

        except Exception as e:
            print(f"Error in chunk {idx + 1}: {e}")

        time.sleep(sleep_seconds)

    unique = {}
    for rel in all_relationships:
        key = (
            rel.get("source", "").strip().lower(),
            rel.get("relationship", "").strip().lower(),
            rel.get("target", "").strip().lower(),
        )
        unique[key] = rel

    final_relationships = list(unique.values())

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_relationships, f, indent=4, ensure_ascii=False)

    print("\n===================================")
    print(f"TOTAL RELATIONSHIPS: {len(final_relationships)}")
    print("Saved:")
    print(output_path)
    print("===================================")

    return final_relationships


if __name__ == "__main__":
    extract_relationships()
