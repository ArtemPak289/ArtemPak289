#!/usr/bin/env python3
"""Generate monochrome pixel dark-fantasy Most Used Languages SVG cards (stdlib only)."""

import json
import os
from xml.sax.saxutils import escape
import urllib.request

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER") or "ArtemPak289"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EXCLUDE_REPOS = {"Horror-game", "Shooter", "Tower-Defense"}
EXCLUDE_LANGS = {"ShaderLab", "HTML", "CSS", "HLSL"}

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets")


def gh_get_json(url: str):
    headers = {"User-Agent": "ArtemPak289-profile-updater"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_top_langs():
    """Return shares within the six largest languages of public, original repositories."""
    totals = {}
    page = 1
    while True:
        repos = gh_get_json(
            f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}"
        )
        for repo in repos:
            if repo.get("fork") or repo.get("name") in EXCLUDE_REPOS:
                continue
            if repo.get("private") or repo["owner"]["login"].casefold() != USERNAME.casefold():
                continue
            url = f"https://api.github.com/repos/{USERNAME}/{repo['name']}/languages"
            for lang, count in gh_get_json(url).items():
                if lang not in EXCLUDE_LANGS and count > 0:
                    totals[lang] = totals.get(lang, 0) + count
        if len(repos) < 100:
            break
        page += 1

    ranked = sorted(totals.items(), key=lambda item: (-item[1], item[0]))[:6]
    total_bytes = sum(count for _, count in ranked)
    return [(lang, round(count * 100 / total_bytes, 2)) for lang, count in ranked]


def chamfer_poly(x0: int, y0: int, x1: int, y1: int, c: int) -> str:
    pts = [
        (x0 + c, y0), (x1 - c, y0),
        (x1, y0 + c), (x1, y1 - c),
        (x1 - c, y1), (x0 + c, y1),
        (x0, y1 - c), (x0, y0 + c),
    ]
    return " ".join(f"{x},{y}" for x, y in pts)


def render_card(langs, out_path: str, dark: bool):
    w, h = 374, 168
    if dark:
        bg_top, bg_bot = "#13171f", "#0b0e13"
        hdr_bg = "#0d1117"
        outer_border = "#38404d"
        inner_border = "#1d222b"
        bracket = "#6e7681"
        title_col = "#e6edf3"
        meta_col = "#8b949e"
        label_col = "#c9d1d9"
        pct_col = "#8b949e"
        track_bg = "#161b22"
        shimmer = "#e6edf3"
        shades = ["#e6edf3", "#c2cbd4", "#98a3ae", "#6e7681", "#484f58", "#30363d"]
    else:
        bg_top, bg_bot = "#f8f9fb", "#ffffff"
        hdr_bg = "#f0f2f5"
        outer_border = "#8c959f"
        inner_border = "#d0d7de"
        bracket = "#57606a"
        title_col = "#1f2328"
        meta_col = "#57606a"
        label_col = "#24292f"
        pct_col = "#57606a"
        track_bg = "#eaeef2"
        shimmer = "#1f2328"
        shades = ["#1f2328", "#424a53", "#656d76", "#8c959f", "#afb8c1", "#d0d7de"]

    # Segmented pixel progress bar
    bx, by, bw, bh = 20, 48, 334, 12
    total_pct = sum(p for _, p in langs) or 100.0
    cur_x = float(bx)
    bar_rects = []
    for i, (_, pct) in enumerate(langs):
        seg_w = (pct / total_pct) * bw
        if i == len(langs) - 1:
            seg_w = (bx + bw) - cur_x
        w_draw = max(2.0, seg_w - 1.5)
        bar_rects.append(
            f'<rect x="{cur_x:.1f}" y="{by}" width="{w_draw:.1f}" height="{bh}" fill="{shades[i % len(shades)]}"/>'
        )
        cur_x += seg_w

    # 2 columns × 3 rows legend
    legend = []
    for i, (lang, pct) in enumerate(langs):
        col = i % 2
        row = i // 2
        lx = 22 + col * 172
        ly = 84 + row * 24
        legend.append(
            f'<rect x="{lx}" y="{ly - 7}" width="7" height="7" fill="{shades[i % len(shades)]}"/>'
            f'<text x="{lx + 14}" y="{ly}" fill="{label_col}" font-family="\'SF Mono\', \'JetBrains Mono\', ui-monospace, Menlo, Consolas, monospace" font-size="11.2" font-weight="600">{escape(lang)}</text>'
            f'<text x="{lx + 150}" y="{ly}" text-anchor="end" fill="{pct_col}" font-family="\'SF Mono\', \'JetBrains Mono\', ui-monospace, Menlo, Consolas, monospace" font-size="10.8">{pct:.1f}%</text>'
        )

    uid = "d" if dark else "l"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Most Used Languages">
  <defs>
    <linearGradient id="lbg_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{bg_top}"/>
      <stop offset="100%" stop-color="{bg_bot}"/>
    </linearGradient>
    <style>
      @keyframes lsh_{uid} {{
        0%, 60%, 100% {{ opacity: 0.14; }}
        80% {{ opacity: 0.72; }}
      }}
      .sh_{uid} {{ animation: lsh_{uid} 6.2s ease-in-out 0.8s infinite; }}
    </style>
  </defs>

  <!-- Chamfered obsidian iron plate -->
  <polygon points="{chamfer_poly(1, 1, w - 1, h - 1, 5)}" fill="url(#lbg_{uid})" stroke="{outer_border}" stroke-width="1.2" shape-rendering="crispEdges"/>
  <polygon points="{chamfer_poly(4, 4, w - 4, h - 4, 3)}" fill="none" stroke="{inner_border}" stroke-width="1" shape-rendering="crispEdges"/>

  <!-- Retro 1-bit header bar -->
  <rect x="5" y="5" width="{w - 10}" height="26" fill="{hdr_bg}" shape-rendering="crispEdges"/>
  <line x1="4" y1="31" x2="{w - 4}" y2="31" stroke="{outer_border}" stroke-width="1" shape-rendering="crispEdges"/>

  <!-- Subtle moonlight top-edge glint -->
  <line class="sh_{uid}" x1="22" y1="2" x2="{w - 22}" y2="2" stroke="{shimmer}" stroke-width="1.2"/>

  <!-- Crisp 2px pixel corner brackets -->
  <g fill="{bracket}" shape-rendering="crispEdges">
    <rect x="7" y="7" width="6" height="2"/><rect x="7" y="7" width="2" height="6"/>
    <rect x="{w - 13}" y="7" width="6" height="2"/><rect x="{w - 9}" y="7" width="2" height="6"/>
    <rect x="7" y="{h - 9}" width="6" height="2"/><rect x="7" y="{h - 13}" width="2" height="6"/>
    <rect x="{w - 13}" y="{h - 9}" width="6" height="2"/><rect x="{w - 9}" y="{h - 13}" width="2" height="6"/>
  </g>

  <!-- Header text -->
  <text x="20" y="22" fill="{title_col}" font-family="'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace" font-size="11" font-weight="700" letter-spacing="1.2">&#x2726; LANGUAGES</text>
  <text x="{w - 20}" y="22" text-anchor="end" fill="{meta_col}" font-family="'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, Consolas, monospace" font-size="9.5" letter-spacing="0.8">[ TOP SIX ]</text>

  <!-- Crisp segmented pixel bar -->
  <rect x="{bx - 1}" y="{by - 1}" width="{bw + 2}" height="{bh + 2}" fill="{track_bg}" stroke="{inner_border}" stroke-width="1" shape-rendering="crispEdges"/>
  <g shape-rendering="crispEdges">
    {"".join(bar_rects)}
  </g>

  <!-- 2x3 monochrome legend -->
  <g shape-rendering="crispEdges">
    {"".join(legend)}
  </g>

  <!-- Subtle bottom rune line -->
  <line x1="20" y1="{h - 16}" x2="{w - 20}" y2="{h - 16}" stroke="{inner_border}" stroke-width="1" shape-rendering="crispEdges"/>
</svg>
'''
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Saved {out_path} ({len(svg)/1024:.1f} KB)")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    try:
        langs = fetch_top_langs()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"GitHub statistics unavailable. Keeping existing cards ({exc})")
        return
    if not langs:
        print("No language data. Keeping existing cards.")
        return
    print("Top languages:", langs)
    render_card(langs, os.path.join(OUT_DIR, "langs-dark.svg"), dark=True)
    render_card(langs, os.path.join(OUT_DIR, "langs-light.svg"), dark=False)


if __name__ == "__main__":
    main()
