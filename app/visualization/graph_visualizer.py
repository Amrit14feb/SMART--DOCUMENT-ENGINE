import json
import os

from pyvis.network import Network


def build_interactive_graph(
    knowledge_graph_path="data/knowledge/knowledge_graph.json",
    output_path="outputs/knowledge_graph.html",
):
    """Render the knowledge graph as an interactive HTML network view.

    Returns the output_path (also saved there).
    """

    with open(knowledge_graph_path, "r", encoding="utf-8") as f:
        kg = json.load(f)

    net = Network(height="800px", width="100%", directed=True)

    relationships = kg["relationships"]

    for rel in relationships:
        source = rel["source"]
        target = rel["target"]
        relation = rel["relationship"]

        net.add_node(source, label=source)
        net.add_node(target, label=target)
        net.add_edge(source, target, label=relation)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    net.write_html(output_path, notebook=False)

    print("\n=================================")
    print("GRAPH CREATED")
    print(output_path)
    print("=================================\n")

    return output_path


if __name__ == "__main__":
    build_interactive_graph()
