"""Decides how each report section should be presented.

For every {heading, content} section produced by the structured report
generator, this module asks: does this content need a flowchart, a
relationship diagram, a table, or is plain text the clearest option?

Design note: the decision is made by the LLM (so it generalizes to any
document), but every failure mode (no API key, network unreachable, bad
JSON, model refusal) falls back to visual_type="none" rather than raising.
A missing visual is a minor quality loss; a crashed pipeline is not
acceptable. This also means the rest of the deliverable pipeline can be
developed and tested without a live LLM connection.
"""

import json

from app.reasoning.llm import llm


VISUAL_PLANNER_PROMPT = """You are deciding how to best present ONE section of a technical report.

Read the section below and decide whether it should be shown as:

- "flowchart"  -> the content describes a sequence of steps, a process, a procedure,
                   or a lifecycle (things that happen one after another)
- "diagram"    -> the content describes components, entities, or systems that relate
                   to or connect with each other (architecture, relationships, hierarchy)
- "table"      -> the content lists comparable structured facts: multiple items that
                   share the same attributes (specs, parameters, risks, pros/cons)
- "none"       -> the content is narrative explanation and reads best as plain text.
                   Prefer "none" unless a visual genuinely adds clarity.

Return ONLY valid JSON, no markdown fences, no explanation. Use exactly one of these shapes,
matching the visual_type you chose:

For "flowchart":
{{"visual_type": "flowchart", "flowchart": {{"steps": ["First step", "Second step", "..."]}}}}

For "diagram":
{{"visual_type": "diagram", "diagram": {{"nodes": ["Node A", "Node B"], "edges": [{{"from": "Node A", "to": "Node B", "label": "relationship"}}]}}}}

For "table":
{{"visual_type": "table", "table": {{"columns": ["Column 1", "Column 2"], "rows": [["value", "value"]]}}}}

For "none":
{{"visual_type": "none"}}

Rules:
1. Use ONLY information present in the section text. Never invent steps, nodes, or rows.
2. Keep flowchart steps to 3-8 short phrases.
3. Keep diagrams to 3-10 nodes; label edges concisely.
4. Keep tables to 2-4 columns and only as many rows as the text actually supports.
5. Return JSON only.

SECTION HEADING: {heading}

SECTION CONTENT:
{content}
"""


def _extract_json(text):
    """Parse JSON from an LLM response, tolerating markdown code fences."""

    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.rstrip().endswith("```"):
            cleaned = cleaned.rstrip()[:-3]
        cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(cleaned[start:end + 1])
        raise


def plan_visual_for_section(section):
    """Decide the best visual treatment for one report section.

    Args:
        section: dict with "heading" and "content" keys.

    Returns:
        dict, always containing "visual_type" ("flowchart" | "diagram" | "table" | "none"),
        plus a type-specific key ("flowchart" / "diagram" / "table") when applicable.
        Never raises: any failure degrades to {"visual_type": "none"}.
    """

    heading = section.get("heading", "")
    content = section.get("content", "")

    # Very short sections are never worth turning into a visual.
    if len(content.split()) < 40:
        return {"visual_type": "none"}

    prompt = VISUAL_PLANNER_PROMPT.format(heading=heading, content=content)

    try:
        response = llm.invoke(prompt)
        plan = _extract_json(response.content)

        visual_type = plan.get("visual_type", "none")
        if visual_type not in ("flowchart", "diagram", "table", "none"):
            return {"visual_type": "none"}

        return plan

    except Exception as e:
        print(f"[visual_planner] Falling back to text for '{heading}': {e}")
        return {"visual_type": "none"}


def plan_visuals_for_report(report):
    """Run plan_visual_for_section over every section of a structured report.

    Mutates and returns the report dict, adding a "visual" key to each section.
    """

    for section in report.get("sections", []):
        section["visual"] = plan_visual_for_section(section)

    return report
