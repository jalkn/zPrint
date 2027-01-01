import json
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "project.json"
OUTPUT_PATH = BASE_DIR / "diagram.svg"

NODE_W = 128
NODE_H = 54


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def compute_node_positions(cfg: dict) -> dict[str, dict]:
    w = cfg["canvas"]["width"]
    h = cfg["canvas"]["height"]
    pad = cfg["canvas"]["padding"]

    cols = max(n["col"] for n in cfg["nodes"]) + 1
    rows = max(n["row"] for n in cfg["nodes"]) + 1

    usable_w = w - 2 * pad - NODE_W
    usable_h = h - 2 * pad - 110 - NODE_H
    col_step = usable_w / (cols - 1) if cols > 1 else 0
    row_step = usable_h / (rows - 1) if rows > 1 else 0

    positioned = {}
    for n in cfg["nodes"]:
        x = pad + n["col"] * col_step
        y = pad + 62 + n["row"] * row_step
        positioned[n["id"]] = {
            **n,
            "x": x,
            "y": y,
            "cx": x + NODE_W / 2,
            "cy": y + NODE_H / 2,
        }
    return positioned


def bezier_path(src: dict, dst: dict) -> tuple[str, float, float]:
    x1 = src["x"] + NODE_W
    y1 = src["cy"]
    x2 = dst["x"]
    y2 = dst["cy"]
    mid_x = (x1 + x2) / 2
    d = f"M{x1:.1f},{y1:.1f} C{mid_x:.1f},{y1:.1f} {mid_x:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
    return d, mid_x, (y1 + y2) / 2


def build_svg(cfg: dict) -> str:
    w = cfg["canvas"]["width"]
    h = cfg["canvas"]["height"]
    pad = cfg["canvas"]["padding"]
    theme = cfg["theme"]
    nodes = compute_node_positions(cfg)
    edges = cfg["edges"]

    # Unique stage labels by column
    stages = {}
    for n in nodes.values():
        stages[n["col"]] = (n["stage"], n["cx"])

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        "<defs>",
        '  <radialGradient id="bgGlow" cx="50%" cy="40%" r="70%">',
        '    <stop offset="0%" stop-color="#0C1929"/>',
        f'    <stop offset="100%" stop-color="{theme["background"]}"/>',
        "  </radialGradient>",
        '  <filter id="cyanGlow" x="-40%" y="-40%" width="180%" height="180%">',
        '    <feGaussianBlur stdDeviation="3" result="blur"/>',
        '    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>',
        "  </filter>",
        '  <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        f'    <path d="M 0 1 L 10 5 L 0 9 z" fill="{theme["accent_cyan"]}" fill-opacity="0.8"/>',
        "  </marker>",
        "</defs>",
        f'<rect width="{w}" height="{h}" fill="url(#bgGlow)"/>',
        f'<rect x="{pad - 20}" y="{pad + 18}" width="{w - 2 * pad + 40}" height="{h - 2 * pad - 38}" '
        f'fill="{theme["surface"]}" fill-opacity="0.55" stroke="{theme["grid_line"]}" stroke-width="1"/>',
    ]

    # Column guide lines and stage headers
    parts.append('<g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">')
    for col_idx in sorted(stages):
        label, cx = stages[col_idx]
        parts.append(
            f'  <line x1="{cx:.1f}" y1="{pad + 36}" x2="{cx:.1f}" y2="{h - pad - 32}" '
            f'stroke="{theme["grid_line"]}" stroke-width="0.8" stroke-dasharray="3 6" opacity="0.5"/>'
        )
        parts.append(
            f'  <text x="{cx:.1f}" y="{pad + 44}" text-anchor="middle" fill="{theme["accent_blue"]}" '
            f'font-size="9.5" letter-spacing="1.4">{label}</text>'
        )
    parts.append("</g>")

    # Edges (Bezier splines)
    parts.append('<g id="edges" fill="none" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">')
    for e in edges:
        src = nodes[e["from"]]
        dst = nodes[e["to"]]
        d, mx, my = bezier_path(src, dst)
        parts.append(
            f'  <path d="{d}" stroke="{theme["accent_blue"]}" stroke-opacity="0.55" '
            f'stroke-width="1.4" marker-end="url(#arrow)"/>'
        )
        parts.append(
            f'  <text x="{mx:.1f}" y="{my - 6:.1f}" text-anchor="middle" '
            f'fill="{theme["text_muted"]}" font-size="8">{e["label"]}</text>'
        )
    parts.append("</g>")

    # Nodes
    parts.append('<g id="nodes" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">')
    for n in nodes.values():
        x, y = n["x"], n["y"]
        parts.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{NODE_W}" height="{NODE_H}" rx="2" '
            f'fill="{theme["node_fill"]}" stroke="{theme["accent_cyan"]}" stroke-opacity="0.7" stroke-width="1.2"/>'
        )
        parts.append(
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="3" height="{NODE_H}" fill="{theme["accent_cyan"]}"/>'
        )
        parts.append(
            f'  <circle cx="{x + NODE_W:.1f}" cy="{n["cy"]:.1f}" r="2.6" fill="{theme["accent_cyan"]}" filter="url(#cyanGlow)"/>'
        )
        parts.append(
            f'  <text x="{x + 12:.1f}" y="{y + 23:.1f}" fill="{theme["text_primary"]}" '
            f'font-size="10" font-weight="600" letter-spacing="0.4">{n["label"]}</text>'
        )
        parts.append(
            f'  <text x="{x + 12:.1f}" y="{y + 40:.1f}" fill="{theme["text_muted"]}" '
            f'font-size="8.5" letter-spacing="0.6">{n["latency_ms"]} ms · {n["stage"]}</text>'
        )
    parts.append("</g>")

    # Header & Footer
    total_latency = sum(n["latency_ms"] for n in nodes.values())
    parts.append(
        f'<g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">'
        f'  <text x="{pad}" y="42" fill="{theme["accent_cyan"]}" font-size="12" font-weight="600" letter-spacing="2">JAKO // PIPELINE-TO-MOTION BLUEPRINT</text>'
        f'  <text x="{w - pad}" y="42" text-anchor="end" fill="{theme["text_muted"]}" font-size="10" letter-spacing="1">{len(nodes)} NODES · {len(edges)} EDGES · {total_latency} ms TOTAL</text>'
        f'  <text x="{pad}" y="{h - 24}" fill="{theme["text_muted"]}" font-size="9" letter-spacing="0.8">INPUT: project.json  →  ENGINE: generate.py  →  ARTIFACT: diagram.svg</text>'
        f'  <text x="{w - pad}" y="{h - 24}" text-anchor="end" fill="{theme["accent_blue"]}" font-size="9" letter-spacing="0.8">STATIC ARCHITECTURE</text>'
        f'</g>'
    )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    cfg = load_config()
    svg = build_svg(cfg)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
