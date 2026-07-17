import json


# ==========================
# LAZY-LOADED RELATIONSHIPS
# ==========================
# Loaded on first use rather than at import time, so importing this module
# doesn't require data/knowledge/relationships.json to already exist, and a
# freshly-rebuilt knowledge graph is picked up by a new process instead of
# a stale copy cached at import time.

_relationships = None


def _get_relationships(path="data/knowledge/relationships.json"):
    global _relationships
    if _relationships is None:
        with open(path, "r", encoding="utf-8") as f:
            _relationships = json.load(f)
    return _relationships


# ==========================
# GRAPH SEARCH
# ==========================

def get_entity_context(entity, path="data/knowledge/relationships.json"):

    relationships = _get_relationships(path)
    results = []

    for rel in relationships:

        source_match = (
            entity.lower()
            in rel["source"].lower()
        )

        target_match = (
            entity.lower()
            in rel["target"].lower()
        )

        if source_match or target_match:

            results.append(
                f"{rel['source']} "
                f"{rel['relationship']} "
                f"{rel['target']}"
            )
    return "\n".join(results)
