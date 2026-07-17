"""Direct substring entity detection.

Note: this used to also carry a hardcoded, document-specific ALIASES dict
(e.g. "satoc" -> "Satellite-on-a-Chip"), which meant this module only
worked correctly for one particular sample document. Alias resolution is
now handled generically downstream by app.knowledge_extraction.entity_resolver,
which loads aliases from data/knowledge/entity_aliases.json instead of
hardcoding them in Python -- so this module stays document-agnostic.
"""

import json


_entities = None


def _get_all_entities(path="data/knowledge/entities.json"):
    global _entities
    if _entities is None:
        with open(path, "r", encoding="utf-8") as f:
            entities = json.load(f)

        all_entities = []
        for category in entities:
            all_entities.extend(entities[category])

        _entities = all_entities

    return _entities


def detect_entities(question, path="data/knowledge/entities.json"):

    question_lower = question.lower()
    found = []

    for entity in _get_all_entities(path):
        if entity.lower() in question_lower:
            found.append(entity)

    return list(set(found))
