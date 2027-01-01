import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "project.json"
OUTPUT_PATH = BASE_DIR / "diagram.svg"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def map_telemetry_to_point(entry: dict, bounds: dict) -> tuple[float, float]:
    # Map solar azimuth (90..270 deg) to X and solar elevation (0..90 deg) to Y
    az_norm = max(0.0, min(1.0, (entry["solar_azimuth"] - 85.0) / 190.0))
    el_norm = max(0.0, min(1.0, entry["solar_elevation"] / 85.0))
    x = bounds["x0"] + az_norm * bounds["w"]
    y = bounds["y1"] - el_norm * bounds["h"]
    return x, y


def displace_node(
    gx: float,
    gy: float,
    attractors: list[dict],
    max_pull: float = 34.0,
) -> tuple[float, float, float]:
    dx_total = 0.0
    dy_total = 0.0
    influence = 0.0

    for a in attractors:
        vx = a["x"] - gx
        vy = a["y"] - gy
        dist = math.hypot(vx, vy)
        if dist < 1.0:
            continue
        # Strength scaled by normalized kinetic_load and BPM
        radius = 120.0 + a["kinetic_load"] * 120.0
        if dist < radius:
            falloff = (1.0 - dist / radius) ** 1.6
            weight = falloff * (0.45 + 0.55 * a["kinetic_load"])
            pull = weight * max_pull
            dx_total += (vx / dist) * pull
            dy_total += (vy / dist) * pull
            influence = max(influence, weight)

    return gx + dx_total, gy + dy_total, min(1.0, influence)


def build_svg(cfg: dict) -> str:
    w = cfg["canvas"]["width"]
    h = cfg["canvas"]["height"]
    pad = cfg["canvas"]["padding"]
    theme = cfg["theme"]
    cols = cfg["grid"]["cols"]
    rows = cfg["grid"]["rows"]

    bounds = {
        "x0": pad,
        "y0": pad + 36,
        "x1": w - pad,
        "y1": h - pad - 24,
    }
    bounds["w"] = bounds["x1"] - bounds["x0"]
    bounds["h"] = bounds["y1"] - bounds["y0"]

    # Prepare telemetry attractors
    attractors = []
    for entry in cfg["telemetry"]:
        ax, ay = map_telemetry_to_point(entry, bounds)
        attractors.append({**entry, "x": ax, "y": ay})

    # Compute base and displaced grid
    base_grid = []
    disp_grid = []
    for r in range(rows):
        row_base = []
        row_disp = []
        ty = r / (rows - 1) if rows > 1 else 0.0
        for c in range(cols):
            tx = c / (cols - 1) if cols > 1 else 0.0
            gx = bounds["x0"] + tx * bounds["w"]
            gy = bounds["y0"] + ty * bounds["h"]
            dx, dy, inf = displace_node(gx, gy, attractors)
            row_base.append((gx, gy))
            row_disp.append((dx, dy, inf))
        base_grid.append(row_base)
        disp_grid.append(row_disp)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        "<defs>",
        f'  <radialGradient id="bgGlow" cx="50%" cy="35%" r="70%">',
        f'    <stop offset="0%" stop-color="#0C1929"/>',
        f'    <stop offset="100%" stop-color="{theme["background"]}"/>',
        "  </radialGradient>",
        '  <filter id="cyanGlow" x="-40%" y="-40%" width="180%" height="180%">',
        '    <feGaussianBlur stdDeviation="3.5" result="blur"/>',
        '    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>',
        "  </filter>",
        "</defs>",
        f'<rect width="{w}" height="{h}" fill="url(#bgGlow)"/>',
        # Frame
        f'<rect x="{bounds["x0"] - 18}" y="{bounds["y0"] - 18}" '
        f'width="{bounds["w"] + 36}" height="{bounds["h"] + 36}" '
        f'fill="{theme["surface"]}" fill-opacity="0.55" stroke="{theme["grid_line"]}" stroke-width="1"/>',
    ]

    # Reference base grid (subtle)
    parts.append('<g id="base-grid" opacity="0.28">')
    for r in range(rows):
        y = base_grid[r][0][1]
        parts.append(
            f'  <line x1="{bounds["x0"]:.1f}" y1="{y:.1f}" x2="{bounds["x1"]:.1f}" y2="{y:.1f}" '
            f'stroke="{theme["grid_line"]}" stroke-width="0.7" stroke-dasharray="3 5"/>'
        )
    for c in range(cols):
        x = base_grid[0][c][0]
        parts.append(
            f'  <line x1="{x:.1f}" y1="{bounds["y0"]:.1f}" x2="{x:.1f}" y2="{bounds["y1"]:.1f}" '
            f'stroke="{theme["grid_line"]}" stroke-width="0.7" stroke-dasharray="3 5"/>'
        )
    parts.append("</g>")

    # Displaced procedural grid lines
    parts.append('<g id="converged-mesh" fill="none">')
    for r in range(rows):
        d = " ".join(
            f'{"M" if c == 0 else "L"}{disp_grid[r][c][0]:.1f},{disp_grid[r][c][1]:.1f}'
            for c in range(cols)
        )
        parts.append(f'  <path d="{d}" stroke="{theme["accent_blue"]}" stroke-opacity="0.38" stroke-width="1"/>')
    for c in range(cols):
        d = " ".join(
            f'{"M" if r == 0 else "L"}{disp_grid[r][c][0]:.1f},{disp_grid[r][c][1]:.1f}'
            for r in range(rows)
        )
        parts.append(f'  <path d="{d}" stroke="{theme["accent_cyan"]}" stroke-opacity="0.28" stroke-width="1"/>')
    parts.append("</g>")

    # Displaced nodes
    parts.append('<g id="grid-nodes">')
    for r in range(rows):
        for c in range(cols):
            dx, dy, inf = disp_grid[r][c]
            gx, gy = base_grid[r][c]
            if inf > 0.12:
                parts.append(
                    f'  <line x1="{gx:.1f}" y1="{gy:.1f}" x2="{dx:.1f}" y2="{dy:.1f}" '
                    f'stroke="{theme["accent_cyan"]}" stroke-opacity="{0.15 + inf * 0.45:.2f}" stroke-width="0.8"/>'
                )
            radius = 1.4 + inf * 2.4
            color = theme["accent_cyan"] if inf > 0.25 else theme["grid_node"]
            opacity = 0.45 + inf * 0.55
            parts.append(
                f'  <circle cx="{dx:.1f}" cy="{dy:.1f}" r="{radius:.2f}" fill="{color}" fill-opacity="{opacity:.2f}"/>'
            )
    parts.append("</g>")

    # Trajectory path connecting telemetry attractors
    traj_d = " ".join(
        f'{"M" if i == 0 else "L"}{a["x"]:.1f},{a["y"]:.1f}'
        for i, a in enumerate(attractors)
    )
    parts.append(
        f'<path d="{traj_d}" fill="none" stroke="{theme["accent_cyan"]}" stroke-width="1.8" '
        f'stroke-opacity="0.85" filter="url(#cyanGlow)"/>'
    )

    # Telemetry attractors
    parts.append('<g id="attractors" font-family="ui-monospace, SFMono-Regular, Menlo, monospace">')
    for a in attractors:
        bpm_r = 10.0 + (a["bpm"] - 50) * 0.22
        outer_r = bpm_r + 14.0 + a["kinetic_load"] * 12.0
        parts.append(
            f'  <circle cx="{a["x"]:.1f}" cy="{a["y"]:.1f}" r="{outer_r:.1f}" '
            f'fill="none" stroke="{theme["accent_blue"]}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        parts.append(
            f'  <circle cx="{a["x"]:.1f}" cy="{a["y"]:.1f}" r="{bpm_r:.1f}" '
            f'fill="{theme["accent_cyan"]}" fill-opacity="0.12" stroke="{theme["accent_cyan"]}" stroke-width="1.4"/>'
        )
        parts.append(
            f'  <circle cx="{a["x"]:.1f}" cy="{a["y"]:.1f}" r="3.2" fill="{theme["text_primary"]}" filter="url(#cyanGlow)"/>'
        )
        parts.append(
            f'  <text x="{a["x"]:.1f}" y="{a["y"] - outer_r - 8:.1f}" text-anchor="middle" '
            f'fill="{theme["text_primary"]}" font-size="10" letter-spacing="1.2">{a["phase"]}</text>'
        )
        parts.append(
            f'  <text x="{a["x"]:.1f}" y="{a["y"] + outer_r + 14:.1f}" text-anchor="middle" '
            f'fill="{theme["text_muted"]}" font-size="9">'
            f'AZ {a["solar_azimuth"]:.0f}° · {a["bpm"]} BPM · L {a["kinetic_load"]:.2f}</text>'
        )
    parts.append("</g>")

    # Header & Footer
    parts.append(
        f'<g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">'
        f'  <text x="{pad}" y="38" fill="{theme["accent_cyan"]}" font-size="12" font-weight="600" letter-spacing="2">JAKO // HELIO-BIOKINETIC CONVERGENCE</text>'
        f'  <text x="{w - pad}" y="38" text-anchor="end" fill="{theme["text_muted"]}" font-size="10" letter-spacing="1">GRID {cols}x{rows} · NODES {cols * rows} · PHASES {len(attractors)}</text>'
        f'  <text x="{pad}" y="{h - 24}" fill="{theme["text_muted"]}" font-size="9" letter-spacing="0.8">INPUT: project.json  →  ENGINE: generate.py  →  ARTIFACT: diagram.svg</text>'
        f'  <text x="{w - pad}" y="{h - 24}" text-anchor="end" fill="{theme["accent_blue"]}" font-size="9" letter-spacing="0.8">SUN · BODY · HEART</text>'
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
