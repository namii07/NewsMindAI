"""
Knowledge Graph Visualization using matplotlib/networkx-style rendering.
Parses knowledge graph JSON and renders a visual node-edge diagram.
"""
import json
import re
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from io import BytesIO
from PIL import Image

plt.style.use('dark_background')

NODE_COLORS = {
    "Person": "#7f00ff",
    "Organization": "#00f2fe",
    "Location": "#10b981",
    "Event": "#f59e0b",
    "Concept": "#ef4444",
    "Default": "#4facfe"
}


def parse_graph_data(knowledge_graph_str: str) -> dict:
    """Extract nodes/edges from LLM output (handles JSON or text)."""
    try:
        # Try direct JSON parse
        data = json.loads(knowledge_graph_str)
        if "nodes" in data and "edges" in data:
            return data
    except Exception:
        pass

    # Fallback: extract from text patterns
    nodes = []
    edges = []
    lines = knowledge_graph_str.split('\n')
    for line in lines:
        # Match patterns like: Entity (Type)
        node_match = re.findall(r'\*\*([^*]+)\*\*\s*\((\w+)\)', line)
        for name, ntype in node_match:
            nodes.append({"id": name.strip(), "type": ntype, "label": name.strip()})
        # Match patterns like: A → B or A -> B
        edge_match = re.findall(r'([A-Z][^→\-]+)\s*[→\-]+\s*([A-Z][^\n]+)', line)
        for src, tgt in edge_match:
            edges.append({"from": src.strip()[:30], "to": tgt.strip()[:30], "relation": "RELATES_TO"})

    if not nodes:
        nodes = [
            {"id": "Topic", "type": "Concept", "label": "Main Topic"},
            {"id": "Media", "type": "Organization", "label": "Media Sources"},
            {"id": "Policy", "type": "Event", "label": "Policy Events"},
        ]
        edges = [
            {"from": "Topic", "to": "Media", "relation": "COVERED_BY"},
            {"from": "Topic", "to": "Policy", "relation": "INFLUENCES"},
        ]
    return {"nodes": nodes[:20], "edges": edges[:30]}


def render_knowledge_graph(knowledge_graph_str: str) -> Image.Image:
    """Render knowledge graph as a PIL Image using matplotlib."""
    data = parse_graph_data(knowledge_graph_str)
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])

    if not nodes:
        fig, ax = plt.subplots(figsize=(8, 6))
        fig.patch.set_facecolor('#0d1017')
        ax.text(0.5, 0.5, 'No Knowledge Graph Data', ha='center', va='center',
                color='#94a3b8', fontsize=14)
        ax.axis('off')
    else:
        # Compute positions using circular layout
        n = len(nodes)
        angles = [2 * np.pi * i / n for i in range(n)]
        pos = {node["id"]: (np.cos(a) * 3, np.sin(a) * 3) for node, a in zip(nodes, angles)}

        fig, ax = plt.subplots(figsize=(14, 10))
        fig.patch.set_facecolor('#0d1017')
        ax.set_facecolor('#08090c')

        # Draw edges
        drawn_edges = set()
        for edge in edges:
            src, tgt = edge.get("from", ""), edge.get("to", "")
            if src in pos and tgt in pos and (src, tgt) not in drawn_edges:
                x_vals = [pos[src][0], pos[tgt][0]]
                y_vals = [pos[src][1], pos[tgt][1]]
                ax.plot(x_vals, y_vals, '-', color='#cbd5e1',
                        alpha=0.3, linewidth=1, zorder=1)
                # Edge label at midpoint
                mx, my = (pos[src][0] + pos[tgt][0]) / 2, (pos[src][1] + pos[tgt][1]) / 2
                ax.text(mx, my, edge.get("relation", ""), fontsize=6,
                        color='#94a3b8', ha='center', va='center',
                        bbox=dict(boxstyle='round,pad=0.1', facecolor='#0d1017', alpha=0.7))
                drawn_edges.add((src, tgt))

        # Draw nodes
        for node in nodes:
            nid = node["id"]
            if nid not in pos:
                continue
            x, y = pos[nid]
            ntype = node.get("type", "Default")
            color = NODE_COLORS.get(ntype, NODE_COLORS["Default"])
            ax.scatter(x, y, s=800, c=color, zorder=3, alpha=0.9,
                       edgecolors='white', linewidths=0.5)
            ax.text(x, y - 0.5, node.get("label", nid)[:20],
                    ha='center', va='top', fontsize=8, color='#f8fafc',
                    fontweight='bold')

        # Legend
        legend_patches = [mpatches.Patch(color=c, label=t) for t, c in NODE_COLORS.items() if t != "Default"]
        ax.legend(handles=legend_patches, loc='lower right', fontsize=8,
                  facecolor='#0d1017', edgecolor='#334155', labelcolor='white')

        ax.set_title('Knowledge Graph — Entity Relationship Map', fontsize=14,
                     fontweight='bold', color='#00f2fe', pad=20)
        ax.set_xlim(-4.4, 4.4)
        ax.set_ylim(-4.4, 4.4)
        ax.set_aspect('equal', adjustable='box')
        ax.axis('off')

    try:
        plt.tight_layout()
    except Exception:
        pass
    buf = BytesIO()
    fig.savefig(buf, format='png', facecolor=fig.get_facecolor(), dpi=120)
    buf.seek(0)
    img = Image.open(buf).copy()
    plt.close(fig)
    return img
