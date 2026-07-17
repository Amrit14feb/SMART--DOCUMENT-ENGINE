"""Renders flowchart/diagram data to PNG images that can be embedded in a
Word or PDF document.

Uses Graphviz because it does automatic layout: give it a list of steps or
a list of nodes/edges and it figures out box placement and arrow routing.
That's a good match for content whose structure comes from an LLM or from
extracted relationships, since we don't know in advance how many boxes
there will be or how they connect.

Requires the Graphviz system binary in addition to the `graphviz` pip
package (e.g. `apt install graphviz` / `brew install graphviz`). If it's
missing, these functions raise RuntimeError with a clear message instead of
a cryptic traceback.
"""

import os

import graphviz


# A muted, professional palette so generated figures look consistent
# with each other inside the final report.
_NODE_FILL = "#EAF1FB"
_NODE_BORDER = "#2C4A7C"
_EDGE_COLOR = "#5B6B85"
_FONT = "Helvetica"


def _check_graphviz_available():
    try:
        graphviz.Digraph().pipe(format="png")
    except graphviz.backend.execute.ExecutableNotFound as e:
        raise RuntimeError(
            "Graphviz system binary not found. Install it with "
            "'apt install graphviz' (Linux) or 'brew install graphviz' (macOS), "
            "in addition to 'pip install graphviz'."
        ) from e


def render_flowchart(steps, output_path, title=None):
    """Render a top-to-bottom flowchart from a list of step strings.

    Args:
        steps: list of short strings, in order.
        output_path: path to write the PNG to (without extension; Graphviz
            appends .png itself).
        title: optional figure title shown above the flowchart.

    Returns:
        The actual path of the written PNG file.
    """

    if not steps:
        raise ValueError("render_flowchart requires at least one step")

    _check_graphviz_available()

    dot = graphviz.Digraph(format="png")
    dot.attr(rankdir="TB", bgcolor="white", fontname=_FONT)
    if title:
        dot.attr(label=title, labelloc="t", fontsize="16", fontname=_FONT)

    dot.attr(
        "node",
        shape="box",
        style="rounded,filled",
        fillcolor=_NODE_FILL,
        color=_NODE_BORDER,
        fontname=_FONT,
        fontsize="12",
        margin="0.25,0.15",
    )
    dot.attr("edge", color=_EDGE_COLOR, arrowsize="0.8")

    for i, step in enumerate(steps):
        dot.node(f"step{i}", step)

    for i in range(len(steps) - 1):
        dot.edge(f"step{i}", f"step{i + 1}")

    rendered_path = dot.render(filename=output_path, cleanup=True)
    return rendered_path


def render_diagram(nodes, edges, output_path, title=None):
    """Render a relationship diagram from nodes and labeled edges.

    Args:
        nodes: list of node label strings.
        edges: list of {"from": str, "to": str, "label": str} dicts.
        output_path: path to write the PNG to (without extension).
        title: optional figure title shown above the diagram.

    Returns:
        The actual path of the written PNG file.
    """

    if not nodes:
        raise ValueError("render_diagram requires at least one node")

    _check_graphviz_available()

    dot = graphviz.Digraph(format="png")
    dot.attr(rankdir="LR", bgcolor="white", fontname=_FONT, overlap="false")
    if title:
        dot.attr(label=title, labelloc="t", fontsize="16", fontname=_FONT)

    dot.attr(
        "node",
        shape="ellipse",
        style="filled",
        fillcolor=_NODE_FILL,
        color=_NODE_BORDER,
        fontname=_FONT,
        fontsize="11",
    )
    dot.attr("edge", color=_EDGE_COLOR, fontname=_FONT, fontsize="9", arrowsize="0.7")

    for node in nodes:
        dot.node(node, node)

    for edge in edges:
        src, dst = edge.get("from"), edge.get("to")
        if src in nodes and dst in nodes:
            dot.edge(src, dst, label=edge.get("label", ""))

    rendered_path = dot.render(filename=output_path, cleanup=True)
    return rendered_path
