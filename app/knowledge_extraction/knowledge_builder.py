import json
import os


def build_knowledge_graph(
    entities_path="data/knowledge/entities.json",
    relationships_path="data/knowledge/relationships.json",
    concepts_path="data/knowledge/concepts.json",
    output_path="data/knowledge/knowledge_graph.json",
):
    """Combine entities + relationships + concepts into one knowledge graph file.

    Returns the knowledge graph dict (also saved to output_path).
    """

    with open(entities_path, "r", encoding="utf-8") as f:
        entities = json.load(f)

    with open(relationships_path, "r", encoding="utf-8") as f:
        relationships = json.load(f)

    with open(concepts_path, "r", encoding="utf-8") as f:
        concepts = json.load(f)

    knowledge_graph = {
        "entities": entities,
        "relationships": relationships,
        "concepts": concepts,
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(knowledge_graph, f, indent=4, ensure_ascii=False)

    print("\n===================================")
    print("KNOWLEDGE GRAPH CREATED")
    print("Saved:")
    print(output_path)
    print("===================================\n")

    return knowledge_graph


if __name__ == "__main__":
    build_knowledge_graph()
