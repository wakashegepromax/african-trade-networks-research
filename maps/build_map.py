#!/usr/bin/env python3
"""Generate a self-contained interactive HTML map from data/starter_hubs.csv.

Zero external dependencies required to run or view in a browser.
Usage:
    python3 maps/build_map.py
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "starter_hubs.csv"
OUT_PATH = ROOT / "maps" / "trade_hubs_map.html"

# Map projection bounds (WGS84 lon/lat -> SVG viewBox)
LON_MIN, LON_MAX = -22.0, 56.0
LAT_MIN, LAT_MAX = -38.0, 39.0
WIDTH, HEIGHT = 680, 660


def project(lon: float, lat: float) -> tuple[float, float]:
    x = (lon - LON_MIN) / (LON_MAX - LON_MIN) * WIDTH
    y = (LAT_MAX - lat) / (LAT_MAX - LAT_MIN) * HEIGHT
    return round(x, 1), round(y, 1)


# Simplified recognizable Africa mainland & Madagascar coastlines (lon, lat)
AFRICA_OUTLINE = [
    (-17.5, 14.7), (-16.6, 13.4), (-16.2, 11.8), (-13.7, 9.5), (-11.5, 7.0),
    (-7.5, 4.4), (-4.0, 5.2), (0.2, 5.6), (3.4, 6.4), (5.5, 4.5), (9.3, 4.0),
    (9.5, 1.0), (9.0, -1.0), (11.8, -4.5), (13.3, -8.8), (12.0, -12.5),
    (11.8, -17.3), (14.5, -22.9), (16.5, -28.6), (18.4, -34.3), (20.0, -34.8),
    (25.6, -33.9), (28.0, -33.0), (31.0, -29.9), (32.9, -26.0), (35.4, -23.9),
    (34.8, -19.8), (40.5, -15.0), (40.4, -10.5), (39.3, -6.8), (39.7, -4.0),
    (41.6, -1.6), (45.3, 2.0), (49.0, 5.5), (51.4, 10.5), (51.0, 11.8),
    (43.4, 11.6), (41.0, 15.6), (37.2, 19.6), (35.5, 24.0), (32.6, 29.9),
    (31.2, 31.3), (25.2, 31.6), (20.1, 32.1), (15.1, 32.4), (10.2, 36.8),
    (8.6, 36.9), (3.1, 36.8), (-1.6, 35.2), (-5.8, 35.8), (-6.8, 34.0),
    (-9.8, 31.5), (-13.2, 27.2), (-17.1, 20.8), (-16.1, 18.1),
]

MADAGASCAR_OUTLINE = [
    (49.3, -12.0), (50.4, -15.2), (49.4, -18.1), (47.8, -21.8),
    (47.0, -25.0), (44.0, -24.5), (43.4, -20.3), (44.5, -16.1),
    (47.5, -13.6),
]

NETWORK_ARCS = [
    # Trans-Saharan links
    ((-3.0094, 16.7758), (-0.0450, 16.2758), "Trans-Saharan"),
    ((-0.0450, 16.2758), (8.5167, 12.0000), "Trans-Saharan"),
    # Swahili Coast & Southern Africa link
    ((39.6500, -4.0500), (39.5128, -8.9600), "Swahili Coast"),
    ((39.5128, -8.9600), (30.9333, -20.2667), "Southern Africa"),
]


def poly_points(coords: list[tuple[float, float]]) -> str:
    return " ".join(f"{x},{y}" for x, y in (project(lon, lat) for lon, lat in coords))


def build() -> None:
    hubs = []
    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            x, y = project(float(row["longitude"]), float(row["latitude"]))
            row["x"] = x
            row["y"] = y
            hubs.append(row)

    arcs_data = []
    for (lon1, lat1), (lon2, lat2), net in NETWORK_ARCS:
        x1, y1 = project(lon1, lat1)
        x2, y2 = project(lon2, lat2)
        arcs_data.append({"x1": x1, "y1": y1, "x2": x2, "y2": y2, "network": net})

    africa_pts = poly_points(AFRICA_OUTLINE)
    madagascar_pts = poly_points(MADAGASCAR_OUTLINE)
    hubs_json = json.dumps(hubs, indent=2)
    arcs_json = json.dumps(arcs_data, indent=2)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Pre-Colonial African Trade Hubs — Interactive Map (v0.2)</title>
  <style>
    :root {{
      --bg: #f6f3ee;
      --card: #ffffff;
      --ink: #1f2428;
      --muted: #5c6670;
      --border: #e1dcd3;
      --land: #e8e0d2;
      --land-stroke: #c4b7a3;
      --persistence: #1b7f5a;
      --partial_shift: #c87d1a;
      --reversal: #a93b3b;
      --accent: #2c4a63;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }}
    header {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 24px 20px 10px;
    }}
    h1 {{
      margin: 0 0 6px;
      font-size: 1.55rem;
      letter-spacing: -0.02em;
    }}
    .subtitle {{
      margin: 0;
      color: var(--muted);
      font-size: 0.95rem;
    }}
    .toolbar {{
      max-width: 1120px;
      margin: 12px auto 0;
      padding: 0 20px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      justify-content: space-between;
    }}
    .filters {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    button.filter-btn {{
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--ink);
      padding: 6px 12px;
      border-radius: 999px;
      cursor: pointer;
      font-size: 0.85rem;
      transition: all 0.15s ease;
    }}
    button.filter-btn.active {{
      background: var(--accent);
      color: #fff;
      border-color: var(--accent);
    }}
    .legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      font-size: 0.82rem;
      color: var(--muted);
    }}
    .legend span {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      display: inline-block;
    }}
    main {{
      max-width: 1120px;
      margin: 16px auto 32px;
      padding: 0 20px;
      display: grid;
      grid-template-columns: minmax(320px, 1.45fr) minmax(280px, 1fr);
      gap: 18px;
      align-items: start;
    }}
    @media (max-width: 860px) {{
      main {{ grid-template-columns: 1fr; }}
    }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.04);
      overflow: hidden;
    }}
    .map-wrap {{
      background: #dce8ee;
      padding: 8px;
    }}
    svg {{
      width: 100%;
      height: auto;
      display: block;
    }}
    .hub-node {{
      cursor: pointer;
      transition: transform 0.15s ease;
    }}
    .hub-label {{
      font-size: 13px;
      font-weight: 600;
      fill: #1c242b;
      paint-order: stroke;
      stroke: #f8f5ef;
      stroke-width: 3.5px;
      stroke-linejoin: round;
      pointer-events: none;
    }}
    .detail {{
      padding: 20px;
    }}
    .badge {{
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 600;
      padding: 3px 9px;
      border-radius: 999px;
      color: #fff;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      margin-bottom: 10px;
    }}
    .detail h2 {{
      margin: 0 0 4px;
      font-size: 1.35rem;
    }}
    .meta {{
      color: var(--muted);
      font-size: 0.88rem;
      margin: 0 0 14px;
    }}
    .field {{
      border-top: 1px solid var(--border);
      padding: 10px 0;
      font-size: 0.9rem;
    }}
    .field strong {{
      display: block;
      font-size: 0.74rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin-bottom: 3px;
    }}
    footer {{
      max-width: 1120px;
      margin: 0 auto 28px;
      padding: 0 20px;
      font-size: 0.8rem;
      color: var(--muted);
    }}
  </style>
</head>
<body>
  <header>
    <h1>Pre-Colonial African Trade Hubs &amp; Modern Outcomes</h1>
    <p class="subtitle">Starter dataset map (6 landmark sites) — click any hub to inspect peak centuries, commodities, archaeological evidence, and modern corridor links.</p>
  </header>

  <div class="toolbar">
    <div class="filters" id="filters">
      <button class="filter-btn active" data-network="All">All Networks</button>
      <button class="filter-btn" data-network="Trans-Saharan">Trans-Saharan</button>
      <button class="filter-btn" data-network="Swahili Coast">Swahili Coast</button>
      <button class="filter-btn" data-network="Southern Africa">Southern Africa</button>
    </div>
    <div class="legend">
      <span><i class="dot" style="background: var(--persistence)"></i> Persistence</span>
      <span><i class="dot" style="background: var(--partial_shift)"></i> Partial shift</span>
      <span><i class="dot" style="background: var(--reversal)"></i> Reversal</span>
    </div>
  </div>

  <main>
    <div class="panel map-wrap">
      <svg id="map" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Interactive map of pre-colonial African trade hubs">
        <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="#dce8ee" />
        <polygon points="{africa_pts}" fill="var(--land)" stroke="var(--land-stroke)" stroke-width="1.5" />
        <polygon points="{madagascar_pts}" fill="var(--land)" stroke="var(--land-stroke)" stroke-width="1.5" />
        <g id="arcs-layer"></g>
        <g id="nodes-layer"></g>
      </svg>
    </div>

    <div class="panel detail" id="detail-panel"></div>
  </main>

  <footer>
    Generated reproducibly from <code>data/starter_hubs.csv</code> via <code>python3 maps/build_map.py</code>. Simplified coastline for visual orientation; outcome tags represent working hypotheses (v0.2).
  </footer>

  <script>
    const HUBS = {hubs_json};
    const ARCS = {arcs_json};
    const COLORS = {{
      persistence: "#1b7f5a",
      partial_shift: "#c87d1a",
      reversal: "#a93b3b"
    }};
    const LABELS = {{
      persistence: "Continuous persistence",
      partial_shift: "Partial / regional shift",
      reversal: "Disruption & reversal"
    }};
    const LABEL_OFFSETS = {{
      "Timbuktu": [-74, -12],
      "Gao": [12, 4],
      "Kano": [12, 16],
      "Kilwa Kisiwani": [12, 16],
      "Mombasa": [12, -8],
      "Great Zimbabwe": [-116, 18]
    }};

    let activeNetwork = "All";
    let selectedHub = HUBS[0].hub_name;

    function el(tag, attrs = {{}}) {{
      const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
      return node;
    }}

    function renderDetail(hub) {{
      const color = COLORS[hub.preliminary_outcome] || "#2c4a63";
      const label = LABELS[hub.preliminary_outcome] || hub.preliminary_outcome;
      document.getElementById("detail-panel").innerHTML = `
        <span class="badge" style="background:${{color}}">${{label}}</span>
        <h2>${{hub.hub_name}}</h2>
        <p class="meta">${{hub.modern_country}} &middot; ${{hub.network_region}} Network &middot; (${{hub.latitude}}, ${{hub.longitude}})</p>
        <div class="field"><strong>Peak Centuries</strong>${{hub.peak_centuries}}</div>
        <div class="field"><strong>UNESCO Status</strong>${{hub.unesco_status}}</div>
        <div class="field"><strong>Key Commodities</strong>${{hub.key_commodities.replaceAll(";", ",")}}</div>
        <div class="field"><strong>Archaeological Evidence</strong>${{hub.archaeological_evidence}}</div>
        <div class="field"><strong>Modern Corridor Note</strong>${{hub.modern_corridor_note}}</div>
        <div class="field"><strong>Source Key / Verification</strong><code>${{hub.primary_source_key}}</code> &middot; <em>${{hub.verification_status}}</em></div>
      `;
    }}

    function renderMap() {{
      const arcsLayer = document.getElementById("arcs-layer");
      const nodesLayer = document.getElementById("nodes-layer");
      arcsLayer.innerHTML = "";
      nodesLayer.innerHTML = "";

      for (const arc of ARCS) {{
        const show = activeNetwork === "All" || arc.network === activeNetwork;
        if (!show) continue;
        const mx = (arc.x1 + arc.x2) / 2;
        const my = (arc.y1 + arc.y2) / 2 - 14;
        arcsLayer.appendChild(el("path", {{
          d: `M ${{arc.x1}} ${{arc.y1}} Q ${{mx}} ${{my}} ${{arc.x2}} ${{arc.y2}}`,
          fill: "none",
          stroke: "#48657e",
          "stroke-width": "2",
          "stroke-dasharray": "5 5",
          opacity: "0.65"
        }}));
      }}

      const visible = HUBS.filter(h => activeNetwork === "All" || h.network_region === activeNetwork);
      for (const hub of visible) {{
        const isSel = hub.hub_name === selectedHub;
        const color = COLORS[hub.preliminary_outcome] || "#2c4a63";
        const g = el("g", {{ class: "hub-node" }});
        if (isSel) {{
          g.appendChild(el("circle", {{
            cx: hub.x, cy: hub.y, r: 13,
            fill: "none", stroke: color, "stroke-width": 2.5, opacity: 0.45
          }}));
        }}
        g.appendChild(el("circle", {{
          cx: hub.x, cy: hub.y, r: isSel ? 8.5 : 6.5,
          fill: color, stroke: "#ffffff", "stroke-width": 2
        }}));
        const [dx, dy] = LABEL_OFFSETS[hub.hub_name] || [10, 4];
        const t = el("text", {{
          x: hub.x + dx, y: hub.y + dy,
          class: "hub-label"
        }});
        t.textContent = hub.hub_name;
        g.appendChild(t);
        g.addEventListener("click", () => {{
          selectedHub = hub.hub_name;
          renderMap();
          renderDetail(hub);
        }});
        nodesLayer.appendChild(g);
      }}

      const activeHub = visible.find(h => h.hub_name === selectedHub) || visible[0];
      if (activeHub) {{
        selectedHub = activeHub.hub_name;
        renderDetail(activeHub);
      }}
    }}

    document.querySelectorAll(".filter-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeNetwork = btn.dataset.network;
        renderMap();
      }});
    }});

    renderMap();
  </script>
</body>
</html>
"""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_PATH} ({len(hubs)} hubs)")


if __name__ == "__main__":
    build()
