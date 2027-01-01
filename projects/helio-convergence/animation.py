import json
import math
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_PATH = BASE_DIR / "project.json"
OUTPUT_PATH = BASE_DIR / "animation.svg"

DURATION = "10s"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def map_telemetry_to_point(entry: dict, bounds: dict) -> tuple[float, float]:
    az_norm = max(0.0, min(1.0, (entry["solar_azimuth"] - 85.0) / 190.0))
    el_norm = max(0.0, min(1.0, entry["solar_elevation"] / 85.0))
    x = bounds["x0"] + az_norm * bounds["w"]
    y = bounds["y1"] - el_norm * bounds["h"]
    return x, y


def displace_node_single(
    gx: float,
    gy: float,
    ax: float,
    ay: float,
    load: float,
    max_pull: float = 42.0,
) -> tuple[float, float, float]:
    vx = ax - gx
    vy = ay - gy
    dist = math.hypot(vx, vy)
    if dist < 1.0:
        return gx, gy, 1.0

    radius = 150.0 + load * 130.0
    if dist >= radius:
        return gx, gy, 0.0

    falloff = (1.0 - dist / radius) ** 1.5
    weight = falloff * (0.4 + 0.6 * load)
    pull = weight * max_pull
    return gx + (vx / dist) * pull, gy + (vy / dist) * pull, min(1.0, weight)


def build_animated_svg(cfg: dict) -> str:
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

    # Build closed loop of keyframes: DAWN -> ... -> DUSK -> DAWN
    base_attractors = []
    for entry in cfg["telemetry"]:
        ax, ay = map_telemetry_to_point(entry, bounds)
        base_attractors.append({**entry, "x": ax, "y": ay})
    keyframes = base_attractors + [base_attractors[0]]
    n_kf = len(keyframes)
    key_times = ";".join(f"{i / (n_kf - 1):.3f}" for i in range(n_kf))

    # Precompute base grid
    base_grid = []
    for r in range(rows):
        ty = r / (rows - 1) if rows > 1 else 0.0
        row = []
        for c in range(cols):
            tx = c / (cols - 1) if cols > 1 else 0.0
            row.append((bounds["x0"] + tx * bounds["w"], bounds["y0"] + ty * bounds["h"]))
        base_grid.append(row)

    # Precompute displaced grid for every keyframe
    grids_per_kf = []
    for a in keyframes:
        kf_grid = []
        for r in range(rows):
            kf_row = []
            for c in range(cols):
                gx, gy = base_grid[r][c]
                kf_row.append(displace_node_single(gx, gy, a["x"], a["y"], a["kinetic_load"]))
            kf_grid.append(kf_row)
        grids_per_kf.append(kf_grid)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        "<defs>",
        '  <radialGradient id="bgGlow" cx="50%" cy="35%" r="70%">',
        '    <stop offset="0%" stop-color="#0C1929"/>',
        f'    <stop offset="100%" stop-color="{theme["background"]}"/>',
        "  </radialGradient>",
        '  <filter id="cyanGlow" x="-50%" y="-50%" width="200%" height="200%">',
        '    <feGaussianBlur stdDeviation="4" result="blur"/>',
        '    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>',
        "  </filter>",
        "</defs>",
        f'<rect width="{w}" height="{h}" fill="url(#bgGlow)"/>',
        f'<rect x="{bounds["x0"] - 18}" y="{bounds["y0"] - 18}" '
        f'width="{bounds["w"] + 36}" height="{bounds["h"] + 36}" '
        f'fill="{theme["surface"]}" fill-opacity="0.55" stroke="{theme["grid_line"]}" stroke-width="1"/>',
    ]

    # Subtle static trajectory guide
    traj_d = " ".join(
        f'{"M" if i == 0 else "L"}{a["x"]:.1f},{a["y"]:.1f}'
        for i, a in enumerate(base_attractors)
    )
    parts.append(
        f'<path d="{traj_d}" fill="none" stroke="{theme["grid_line"]}" '
        f'stroke-width="1.2" stroke-dasharray="4 6"/>'
    )

    # Animated horizontal mesh paths
    parts.append('<g id="anim-mesh-h" fill="none">')
    for r in range(rows):
        d_values = []
        for k in range(n_kf):
            d = " ".join(
                f'{"M" if c == 0 else "L"}{grids_per_kf[k][r][c][0]:.1f},{grids_per_kf[k][r][c][1]:.1f}'
                for c in range(cols)
            )
            d_values.append(d)
        parts.append(
            f'  <path d="{d_values[0]}" stroke="{theme["accent_blue"]}" stroke-opacity="0.42" stroke-width="1">'
            f'<animate attributeName="d" values="{";".join(d_values)}" '
            f'keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/></path>'
        )
    parts.append("</g>")

    # Animated vertical mesh paths
    parts.append('<g id="anim-mesh-v" fill="none">')
    for c in range(cols):
        d_values = []
        for k in range(n_kf):
            d = " ".join(
                f'{"M" if r == 0 else "L"}{grids_per_kf[k][r][c][0]:.1f},{grids_per_kf[k][r][c][1]:.1f}'
                for r in range(rows)
            )
            d_values.append(d)
        parts.append(
            f'  <path d="{d_values[0]}" stroke="{theme["accent_cyan"]}" stroke-opacity="0.30" stroke-width="1">'
            f'<animate attributeName="d" values="{";".join(d_values)}" '
            f'keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/></path>'
        )
    parts.append("</g>")

    # Animated grid nodes
    parts.append('<g id="anim-nodes">')
    for r in range(rows):
        for c in range(cols):
            cx_vals = ";".join(f"{grids_per_kf[k][r][c][0]:.1f}" for k in range(n_kf))
            cy_vals = ";".join(f"{grids_per_kf[k][r][c][1]:.1f}" for k in range(n_kf))
            r_vals = ";".join(f"{1.3 + grids_per_kf[k][r][c][2] * 2.8:.2f}" for k in range(n_kf))
            op_vals = ";".join(f"{0.35 + grids_per_kf[k][r][c][2] * 0.65:.2f}" for k in range(n_kf))
            fill_vals = ";".join(
                theme["accent_cyan"] if grids_per_kf[k][r][c][2] > 0.2 else theme["grid_node"]
                for k in range(n_kf)
            )
            parts.append(
                f'  <circle cx="{grids_per_kf[0][r][c][0]:.1f}" cy="{grids_per_kf[0][r][c][1]:.1f}" '
                f'r="1.5" fill="{theme["grid_node"]}">'
                f'<animate attributeName="cx" values="{cx_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
                f'<animate attributeName="cy" values="{cy_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="{r_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
                f'<animate attributeName="fill-opacity" values="{op_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
                f'<animate attributeName="fill" values="{fill_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
                f'</circle>'
            )
    parts.append("</g>")

    # Moving attractor ring & core
    ax_vals = ";".join(f"{a['x']:.1f}" for a in keyframes)
    ay_vals = ";".join(f"{a['y']:.1f}" for a in keyframes)
    bpm_r_vals = ";".join(f"{12.0 + (a['bpm'] - 50) * 0.26:.1f}" for a in keyframes)
    outer_r_vals = ";".join(f"{28.0 + a['kinetic_load'] * 34.0:.1f}" for a in keyframes)

    parts.append('<g id="active-attractor">')
    parts.append(
        f'  <circle cx="{keyframes[0]["x"]:.1f}" cy="{keyframes[0]["y"]:.1f}" r="36" '
        f'fill="none" stroke="{theme["accent_blue"]}" stroke-opacity="0.45" stroke-width="1.2" stroke-dasharray="5 5">'
        f'<animate attributeName="cx" values="{ax_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ay_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'<animate attributeName="r" values="{outer_r_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'</circle>'
    )
    parts.append(
        f'  <circle cx="{keyframes[0]["x"]:.1f}" cy="{keyframes[0]["y"]:.1f}" r="18" '
        f'fill="{theme["accent_cyan"]}" fill-opacity="0.16" stroke="{theme["accent_cyan"]}" stroke-width="1.8" filter="url(#cyanGlow)">'
        f'<animate attributeName="cx" values="{ax_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ay_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'<animate attributeName="r" values="{bpm_r_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'</circle>'
    )
    parts.append(
        f'  <circle cx="{keyframes[0]["x"]:.1f}" cy="{keyframes[0]["y"]:.1f}" r="4" fill="{theme["text_primary"]}">'
        f'<animate attributeName="cx" values="{ax_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'<animate attributeName="cy" values="{ay_vals}" keyTimes="{key_times}" dur="{DURATION}" repeatCount="indefinite"/>'
        f'</circle>'
    )
    parts.append("</g>")

    # Phase markers
    parts.append('<g font-family="ui-monospace, SFMono-Regular, Menlo, monospace">')
    for a in base_attractors:
        parts.append(
            f'  <circle cx="{a["x"]:.1f}" cy="{a["y"]:.1f}" r="2.2" fill="{theme["text_muted"]}" opacity="0.7"/>'
            f'  <text x="{a["x"]:.1f}" y="{a["y"] - 10:.1f}" text-anchor="middle" '
            f'fill="{theme["text_muted"]}" font-size="8.5" letter-spacing="1">{a["phase"]}</text>'
        )

    # Header & Footer
    parts.append(
        f'  <text x="{pad}" y="38" fill="{theme["accent_cyan"]}" font-size="12" font-weight="600" letter-spacing="2">JAKO // HELIO-BIOKINETIC MOTION LOOP</text>'
        f'  <text x="{w - pad}" y="38" text-anchor="end" fill="{theme["text_muted"]}" font-size="10" letter-spacing="1">CYCLE {DURATION} · NODES {cols * rows} · SMIL NATIVE</text>'
        f'  <text x="{pad}" y="{h - 24}" fill="{theme["text_muted"]}" font-size="9" letter-spacing="0.8">INPUT: project.json  →  ENGINE: animation.py  →  ARTIFACT: animation.svg</text>'
        f'  <text x="{w - pad}" y="{h - 24}" text-anchor="end" fill="{theme["accent_blue"]}" font-size="9" letter-spacing="0.8">SUN · BODY · HEART</text>'
        f'</g>'
    )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    cfg = load_config()
    svg = build_animated_svg(cfg)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} ({len(svg)} bytes)")


if __name__ == "__main__":
    main()
