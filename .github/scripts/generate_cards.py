#!/usr/bin/env python3
"""Generate dynamic Avengers / J.A.R.V.I.S. Stark Biotech SVG HUDs, MARK-I..VIII cards & sync ORCID works."""

from __future__ import annotations

import html
import json
import os
import re
import textwrap
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = "Sbolivar16"
ORCID_ID = "0000-0002-3772-7604"
ROOT = Path(__file__).resolve().parents[2]

CURATED_TARGETS = [
    {
        "pdb_id": "5TI9",
        "name": "Human Tryptophan 2,3-Dioxygenase (TDO2)",
        "class": "IMMUNO-ONCOLOGY · HEME DIOXYGENASE",
        "ligand": "L-Tryptophan / Natural Product Inhibitors",
        "resolution": "2.20 Å",
        "note": "Featured target in our 2025 CNN-QSAR + Docking + MD study.",
    },
    {
        "pdb_id": "1M17",
        "name": "EGFR Tyrosine Kinase Domain + Erlotinib",
        "class": "ONCOLOGY · RECEPTOR TYROSINE KINASE",
        "ligand": "AQ4 (Erlotinib)",
        "resolution": "2.60 Å",
        "note": "Benchmark ATP-binding pocket for multi-engine docking validation.",
    },
    {
        "pdb_id": "2FOM",
        "name": "Dengue Virus NS2B-NS3 Serine Protease",
        "class": "ANTIVIRAL · FLAVIVIRUS PROTEASE",
        "ligand": "Catalytic Triad (His51-Asp75-Ser135)",
        "resolution": "1.50 Å",
        "note": "Key target for antiviral natural products against Dengue.",
    },
    {
        "pdb_id": "6LU7",
        "name": "SARS-CoV-2 Main Protease (Mpro / 3CLpro)",
        "class": "ANTIVIRAL · CYSTEINE PROTEASE",
        "ligand": "N3 Peptidomimetic Inhibitor",
        "resolution": "2.16 Å",
        "note": "Classic covalent & non-covalent virtual screening benchmark.",
    },
    {
        "pdb_id": "4MNF",
        "name": "BRAF V600E Oncogenic Kinase Complex",
        "class": "ONCOLOGY · MAPK SIGNALING",
        "ligand": "Vemurafenib / Type-I Inhibitor",
        "resolution": "2.50 Å",
        "note": "High-impact cancer target screened in OncoScout-AI pipelines.",
    },
    {
        "pdb_id": "1HCK",
        "name": "Human Cyclin-Dependent Kinase 2 (CDK2)",
        "class": "CELL CYCLE · SER/THR KINASE",
        "ligand": "ATP-Competitive Scaffolds",
        "resolution": "1.90 Å",
        "note": "Gold-standard benchmark for DUD-E ROC & BEDROC enrichment.",
    },
    {
        "pdb_id": "3ERK",
        "name": "MAP Kinase ERK2 Structural Complex",
        "class": "SIGNALING · CANCER THERAPEUTICS",
        "ligand": "Allosteric & ATP-Site Modulators",
        "resolution": "2.10 Å",
        "note": "Target for QSAR applicability domain & MM/PBSA free energy.",
    },
]

DAILY_FACTS = [
    "Chemical space contains ~10^60 drug-like molecules — more than atoms in the solar system.",
    "A ΔΔG shift of just -1.36 kcal/mol at 298 K improves ligand binding affinity by 10-fold.",
    "Over 50% of approved small-molecule drugs originate from or are inspired by natural products.",
    "Water molecules inside binding pockets can flip ligand entropy & enthalpy — never ignore H2O.",
    "SHAP values turn black-box QSAR models into interpretable medicinal chemistry SAR rules.",
    "Combining Vina + GNINA CNN rescoring consistently boosts early enrichment (BEDROC).",
    "Protonation state at physiological pH (PROPKA3) can completely invert a docking pose.",
]

FEATURED_REPOS = [
    {
        "repo": "ProtNexus-AI",
        "slug": "protnexus-ai",
        "tag": "MARK-I // PPI & 3D AI",
        "accent": "#00e5ff",
        "stripe": "#ef4444",
        "bg": "#06162d",
        "cta": "DEPLOY PROTOCOL ▸",
        "fallback_desc": "Cytoscape-style Protein-Protein Interaction & 3D Structural Docking Studio with a Real-Time AI Tutor.",
    },
    {
        "repo": "OncoScout-AI",
        "slug": "oncoscout-ai",
        "tag": "MARK-II // AUC 0.955",
        "accent": "#fbbf24",
        "stripe": "#ef4444",
        "bg": "#1a1106",
        "cta": "LAUNCH SCREEN ▸",
        "fallback_desc": "Bilingual QSAR screening across 45 cancer cell lines (12 tumor types) & 30 PDB docking targets.",
    },
    {
        "repo": "MolecularDocking",
        "slug": "moleculardocking",
        "tag": "MARK-III // FLAGSHIP",
        "accent": "#ef4444",
        "stripe": "#fbbf24",
        "bg": "#1c090e",
        "cta": "RUN WORKFLOW ▸",
        "fallback_desc": "Curated Colab & Python workflows for AutoDock Vina, GNINA CNN, PandaDock & UniGBSA rescoring.",
    },
    {
        "repo": "BioDock-Lab-3D",
        "slug": "biodock-lab-3d",
        "tag": "MARK-IV // 3D HOLOGRAM",
        "accent": "#38bdf8",
        "stripe": "#00e5ff",
        "bg": "#05192b",
        "cta": "ENTER 3D LAB ▸",
        "fallback_desc": "Interactive 3D Molecular Docking Virtual Laboratory powered by React, Three.js / WebGL & 3Dmol.js.",
    },
    {
        "repo": "Docking-Suite-Multimotor-Colab",
        "slug": "docking-suite",
        "tag": "MARK-V // MULTI-ENGINE",
        "accent": "#fbbf24",
        "stripe": "#00e5ff",
        "bg": "#181308",
        "cta": "OPEN COLAB ▸",
        "fallback_desc": "Trilingual multi-engine docking suite: pH prep, DUD-E/ROC/BEDROC validation & BindView 2D/3D reports.",
    },
    {
        "repo": "TargetScout-PDB-Colab",
        "slug": "targetscout-pdb",
        "tag": "MARK-VI // TARGET-ID",
        "accent": "#00e5ff",
        "stripe": "#fbbf24",
        "bg": "#06172a",
        "cta": "SCOUT TARGETS ▸",
        "fallback_desc": "Therapeutic target discovery (OpenTargets, UniProt, PDB), MolProbity validation & PROPKA3/Meeko prep.",
    },
    {
        "repo": "KhemSAR",
        "slug": "khemsar",
        "tag": "MARK-VII // DE NOVO AI",
        "accent": "#ef4444",
        "stripe": "#00e5ff",
        "bg": "#1a0a10",
        "cta": "EXPLORE SAR ▸",
        "fallback_desc": "Multilingual (ES/EN/PT) AI-assisted QSAR/SAR modeling, scientific tutoring & bioisosteric de novo design.",
    },
    {
        "repo": "MD-Prep-Studio",
        "slug": "md-prep-studio",
        "tag": "MARK-VIII // GROMACS",
        "accent": "#38bdf8",
        "stripe": "#fbbf24",
        "bg": "#061926",
        "cta": "SETUP MD ▸",
        "fallback_desc": "Automated protein-ligand GROMACS MD setup from docking poses: PDBFixer, PROPKA, ACPYPE & SLURM scripts.",
    },
]


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict | list:
    req_headers = {"User-Agent": "Sbolivar16-JARVIS-Updater/3.0"}
    if headers:
        req_headers.update(headers)
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req_headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def safe_fetch_json(url: str, headers: dict[str, str] | None = None):
    try:
        return fetch_json(url, headers=headers)
    except Exception as exc:
        print(f"Warning: failed to fetch {url}: {exc}")
        return None


def compute_activity_waveform(events: list | None, repos: list) -> list[int]:
    """Build a 12-bucket activity spectrum from recent public GitHub events & repo updates."""
    buckets = [2, 3, 2, 4, 3, 5, 4, 6, 5, 7, 6, 8]
    if not events:
        counts = [1] * 12
        now = datetime.now(timezone.utc)
        for r in repos:
            pushed = r.get("pushed_at")
            if pushed:
                dt = datetime.fromisoformat(pushed.replace("Z", "+00:00"))
                months_ago = max(0, min(11, int((now - dt).days // 30)))
                counts[11 - months_ago] += 2 + min(4, r.get("stargazers_count", 0) // 5)
        return counts

    counts = [0] * 12
    now = datetime.now(timezone.utc)
    max_days = 90
    for ev in events:
        created = ev.get("created_at")
        if not created:
            continue
        dt = datetime.fromisoformat(created.replace("Z", "+00:00"))
        age_days = max(0, (now - dt).days)
        if age_days <= max_days:
            idx = 11 - min(11, int((age_days / (max_days + 1)) * 12))
            weight = 2 if ev.get("type") == "PushEvent" else 1
            counts[idx] += weight

    if sum(counts) < 4:
        return buckets
    return [c + 1 for c in counts]


def generate_stats_hud(
    user: dict, repos: list, events: list | None, orcid_count: int
) -> None:
    public_repos = [r for r in repos if not r.get("private") and r.get("name") != USERNAME]
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    followers = user.get("followers", 0)

    lang_counts: dict[str, int] = {}
    for r in public_repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    total_lang_repos = sum(lang_counts.values()) or 1
    sorted_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:4]
    lang_colors = {
        "Jupyter Notebook": "#fbbf24",
        "Python": "#00e5ff",
        "JavaScript": "#ef4444",
        "HTML": "#38bdf8",
        "CSS": "#93c5fd",
        "Shell": "#e0faff",
    }

    bar_width = 500
    x_offset = 0
    bar_rects = []
    legend_items = []
    for idx, (lang, count) in enumerate(sorted_langs):
        pct = (count / total_lang_repos) * 100
        seg_w = max(10, round((count / total_lang_repos) * bar_width))
        if idx == len(sorted_langs) - 1:
            seg_w = max(10, bar_width - x_offset)
        color = lang_colors.get(lang, "#94a3b8")
        bar_rects.append(
            f'<rect x="{x_offset}" y="0" width="{seg_w}" height="10" fill="{color}"/>'
        )
        lx = (idx % 2) * 255
        ly = (idx // 2) * 21
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<rect x="0" y="2" width="8" height="8" rx="2" fill="{color}"/>'
            f'<text x="15" y="10" class="ltxt">{html.escape(lang)} · {pct:.0f}%</text>'
            f"</g>"
        )
        x_offset += seg_w

    waveform = compute_activity_waveform(events, public_repos)
    max_v = max(waveform) or 1
    pts = []
    wx_start, wx_end = 14, 514
    wy_top, wy_bottom = 18, 102
    step_x = (wx_end - wx_start) / (len(waveform) - 1)
    for i, val in enumerate(waveform):
        px = wx_start + i * step_x
        py = wy_bottom - ((val / max_v) * (wy_bottom - wy_top))
        pts.append((px, py))

    polyline_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_str = (
        f"{wx_start:.1f},{wy_bottom} "
        + polyline_str
        + f" {wx_end:.1f},{wy_bottom}"
    )
    dot_nodes = []
    for i, (px, py) in enumerate(pts):
        is_last = i == len(pts) - 1
        r_size = 4.6 if is_last else 3.0
        col = "#e0faff" if is_last else ("#fbbf24" if i % 2 == 0 else "#00e5ff")
        pulse = (
            '<animate attributeName="r" values="4.2;6.5;4.2" dur="1.8s" repeatCount="indefinite"/>'
            if is_last
            else ""
        )
        dot_nodes.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r_size}" fill="{col}" stroke="#030816" stroke-width="1.2">{pulse}</circle>'
        )

    # S.H.I.E.L.D. / Stark Initiative Clearance Medals
    star_rank = "L10" if total_stars >= 50 else "L8"
    repo_rank = "M85" if len(public_repos) >= 12 else "M50"
    foll_rank = "L9" if followers >= 25 else "L7"
    paper_rank = "L10" if orcid_count >= 5 else "L8"

    achievements = [
        (star_rank, "STARS", f"{total_stars} ★", "#00e5ff"),
        (repo_rank, "PROTOCOLS", f"{len(public_repos)} REPOS", "#fbbf24"),
        (foll_rank, "AGENTS", f"{followers} DEVS", "#38bdf8"),
        (paper_rank, "ORCID", f"{orcid_count} PAPERS", "#ef4444"),
        ("S+", "AI-CADD", "AUC 0.955", "#fbbf24"),
        ("3D", "HOLO-LAB", "WEBGL LIVE", "#00e5ff"),
    ]
    ach_svgs = []
    for i, (rank, title, sub, col) in enumerate(achievements):
        ax = i * 86
        ach_svgs.append(
            f'<g transform="translate({ax}, 0)">'
            f'<polygon points="6,0 74,0 80,6 80,68 74,74 6,74 0,68 0,6" fill="#051024" stroke="{col}" stroke-opacity="0.65" stroke-width="1.1"/>'
            f'<circle cx="40" cy="24" r="14" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-width="1.3"/>'
            f'<text x="40" y="28.5" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-weight="800" font-size="11.5" fill="{col}">{rank}</text>'
            f'<text x="40" y="52" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-weight="700" font-size="8.2" fill="#f8fafc" letter-spacing="0.5">{title}</text>'
            f'<text x="40" y="65" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-weight="600" font-size="8.2" fill="#93c5fd">{sub}</text>'
            f"</g>"
        )

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 365" width="100%" height="365" role="img" aria-label="J.A.R.V.I.S. Live Stark Diagnostics HUD for {USERNAME}">
  <defs>
    <linearGradient id="tbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#020714"/>
      <stop offset="50%" stop-color="#071730"/>
      <stop offset="100%" stop-color="#040d1d"/>
    </linearGradient>
    <linearGradient id="tborder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00e5ff"/>
      <stop offset="55%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#ef4444"/>
    </linearGradient>
    <linearGradient id="waveStroke" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00e5ff"/>
      <stop offset="55%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#ef4444"/>
    </linearGradient>
    <linearGradient id="waveArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#00e5ff" stop-opacity="0.02"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="0" y="0" width="{bar_width}" height="10" rx="5"/>
    </clipPath>
    <filter id="tglow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .kicker {{ font: 700 11px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #00e5ff; letter-spacing: 1.8px; }}
    .kicker-g {{ font: 700 10.5px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #fbbf24; letter-spacing: 1.5px; }}
    .val {{ font: 800 32px -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; fill: #f8fafc; }}
    .lbl {{ font: 700 10.5px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; letter-spacing: 1px; }}
    .ltxt {{ font: 600 11.5px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #dbeafe; }}
    .meta {{ font: 600 10.5px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #7dd3fc; }}
  </style>

  <polygon points="18,1 1182,1 1199,18 1199,347 1182,364 18,364 1,347 1,18" fill="url(#tbg)" stroke="url(#tborder)" stroke-width="1.5"/>

  <circle cx="32" cy="24" r="4" fill="#00e5ff" filter="url(#tglow)">
    <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="46" y="28" class="kicker">J.A.R.V.I.S. DIAGNOSTICS HUD · LIVE GITHUB &amp; ORCID TELEMETRY</text>
  <text x="1170" y="28" text-anchor="end" class="meta">SYNCED :: {updated_str}</text>
  <line x1="26" y1="40" x2="1174" y2="40" stroke="#00e5ff" stroke-opacity="0.3" stroke-width="1"/>

  <!-- Row 1: 5 Stark Metric Tiles -->
  <g transform="translate(28, 54)">
    <polygon points="10,0 206,0 216,10 216,80 206,90 10,90 0,80 0,10" fill="#06162d" stroke="#00e5ff" stroke-opacity="0.7" stroke-width="1.2"/>
    <rect x="0" y="12" width="3.5" height="32" fill="#00e5ff" filter="url(#tglow)"/>
    <text x="20" y="45" class="val">{total_stars}</text>
    <text x="20" y="71" class="lbl" fill="#00e5ff">★ TOTAL STARS</text>
  </g>
  <g transform="translate(260, 54)">
    <polygon points="10,0 206,0 216,10 216,80 206,90 10,90 0,80 0,10" fill="#1a1106" stroke="#fbbf24" stroke-opacity="0.7" stroke-width="1.2"/>
    <rect x="0" y="12" width="3.5" height="32" fill="#fbbf24" filter="url(#tglow)"/>
    <text x="20" y="45" class="val">{total_forks}</text>
    <text x="20" y="71" class="lbl" fill="#fbbf24">⑂ TOTAL FORKS</text>
  </g>
  <g transform="translate(492, 54)">
    <polygon points="10,0 206,0 216,10 216,80 206,90 10,90 0,80 0,10" fill="#1b090e" stroke="#ef4444" stroke-opacity="0.7" stroke-width="1.2"/>
    <rect x="0" y="12" width="3.5" height="32" fill="#ef4444" filter="url(#tglow)"/>
    <text x="20" y="45" class="val">{len(public_repos)}</text>
    <text x="20" y="71" class="lbl" fill="#fca5a5">◫ PROTOCOLS</text>
  </g>
  <g transform="translate(724, 54)">
    <polygon points="10,0 206,0 216,10 216,80 206,90 10,90 0,80 0,10" fill="#061a2c" stroke="#38bdf8" stroke-opacity="0.7" stroke-width="1.2"/>
    <rect x="0" y="12" width="3.5" height="32" fill="#38bdf8" filter="url(#tglow)"/>
    <text x="20" y="45" class="val">{followers}</text>
    <text x="20" y="71" class="lbl" fill="#7dd3fc">◉ AGENTS</text>
  </g>
  <g transform="translate(956, 54)">
    <polygon points="10,0 206,0 216,10 216,80 206,90 10,90 0,80 0,10" fill="#071929" stroke="#fbbf24" stroke-opacity="0.7" stroke-width="1.2"/>
    <rect x="0" y="12" width="3.5" height="32" fill="#00e5ff" filter="url(#tglow)"/>
    <text x="20" y="45" class="val">{orcid_count}</text>
    <text x="20" y="71" class="lbl" fill="#fde68a">◈ ORCID PAPERS</text>
  </g>

  <!-- Row 2 Left: Arc Reactor Output Waveform -->
  <g transform="translate(28, 162)">
    <polygon points="10,0 538,0 548,10 548,170 538,180 10,180 0,170 0,10" fill="#040d1e" stroke="#00e5ff" stroke-opacity="0.38" stroke-width="1.1"/>
    <text x="18" y="24" class="kicker">⚡ ARC REACTOR OUTPUT (90-DAY ACTIVITY WAVE)</text>
    <text x="530" y="24" text-anchor="end" class="kicker-g">POWER :: 100%</text>

    <g transform="translate(10, 40)">
      <line x1="14" y1="22" x2="514" y2="22" stroke="#00e5ff" stroke-opacity="0.14" stroke-dasharray="4 4"/>
      <line x1="14" y1="62" x2="514" y2="62" stroke="#fbbf24" stroke-opacity="0.14" stroke-dasharray="4 4"/>
      <line x1="14" y1="102" x2="514" y2="102" stroke="#00e5ff" stroke-opacity="0.35"/>

      <polygon points="{area_str}" fill="url(#waveArea)"/>
      <polyline points="{polyline_str}" fill="none" stroke="url(#waveStroke)" stroke-width="2.6" stroke-linejoin="round" filter="url(#tglow)"/>
      {''.join(dot_nodes)}

      <text x="14" y="122" class="meta">T-90d</text>
      <text x="264" y="122" text-anchor="middle" class="meta">COMMIT &amp; PROTOCOL PULSE</text>
      <text x="514" y="122" text-anchor="end" class="meta" fill="#fbbf24">ONLINE ●</text>
    </g>
  </g>

  <!-- Row 2 Right: Scientific Code Distribution + S.H.I.E.L.D. Clearance Badges -->
  <g transform="translate(596, 162)">
    <polygon points="10,0 566,0 576,10 576,170 566,180 10,180 0,170 0,10" fill="#040d1e" stroke="#fbbf24" stroke-opacity="0.38" stroke-width="1.1"/>

    <text x="18" y="24" class="kicker">🧬 SCIENTIFIC CODE DISTRIBUTION</text>
    <g transform="translate(18, 34)" clip-path="url(#barClip)">
      {''.join(bar_rects)}
    </g>
    <g transform="translate(18, 52)">
      {''.join(legend_items)}
    </g>

    <g transform="translate(32, 95)">
      {''.join(ach_svgs)}
    </g>
  </g>
</svg>
"""
    out_path = ROOT / "assets" / "stats-card.svg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} (stars={total_stars}, forks={total_forks}, repos={len(public_repos)})")


def generate_molecule_of_the_day(repos: list) -> None:
    """Generate the S.H.I.E.L.D. Bio-Intel Daily PDB Target & J.A.R.V.I.S. Radar HUD."""
    day_index = datetime.now(timezone.utc).date().toordinal()
    target = dict(CURATED_TARGETS[day_index % len(CURATED_TARGETS)])
    fact = DAILY_FACTS[day_index % len(DAILY_FACTS)]

    pdb_data = safe_fetch_json(
        f"https://data.rcsb.org/rest/v1/core/entry/{target['pdb_id']}"
    )
    if isinstance(pdb_data, dict):
        res_list = (pdb_data.get("rcsb_entry_info") or {}).get("resolution_combined")
        if res_list and isinstance(res_list, list):
            target["resolution"] = f"{res_list[0]:.2f} Å"

    own_repos = [r for r in repos if not r.get("private") and r.get("name") != USERNAME]
    latest_repo = max(
        own_repos, key=lambda r: r.get("pushed_at", ""), default={"name": "ProtNexus-AI", "pushed_at": ""}
    )
    top_repo = max(
        own_repos, key=lambda r: r.get("stargazers_count", 0), default={"name": "MolecularDocking", "stargazers_count": 32}
    )

    latest_name = latest_repo.get("name", "ProtNexus-AI")
    latest_date = (latest_repo.get("pushed_at") or "")[:10] or "LIVE"
    top_name = top_repo.get("name", "MolecularDocking")
    top_stars = top_repo.get("stargazers_count", 32)

    fact_lines = textwrap.wrap(fact, width=62)[:2]
    fact_l1 = html.escape(fact_lines[0]) if fact_lines else ""
    fact_l2 = html.escape(fact_lines[1]) if len(fact_lines) > 1 else ""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 205" width="100%" height="205" role="img" aria-label="S.H.I.E.L.D. Daily PDB Target and J.A.R.V.I.S. Bio-Intel Radar">
  <defs>
    <linearGradient id="mbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#020714"/>
      <stop offset="50%" stop-color="#071730"/>
      <stop offset="100%" stop-color="#051024"/>
    </linearGradient>
    <linearGradient id="mbdr" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00e5ff"/>
      <stop offset="55%" stop-color="#fbbf24"/>
      <stop offset="100%" stop-color="#ef4444"/>
    </linearGradient>
    <filter id="mglow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .tag {{ font: 700 10.5px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; letter-spacing: 1.7px; }}
    .title {{ font: 800 16.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; fill: #f8fafc; }}
    .sub {{ font: 600 12px -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; fill: #dbeafe; }}
    .mono {{ font: 600 11px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #93c5fd; }}
    .pdb-big {{ font: 800 26px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; fill: #e0faff; letter-spacing: 2px; }}
  </style>

  <polygon points="16,1 1184,1 1199,16 1199,189 1184,204 16,204 1,189 1,16" fill="url(#mbg)" stroke="url(#mbdr)" stroke-width="1.4"/>

  <!-- Left Panel: Daily RCSB PDB Target Scanner -->
  <g transform="translate(24, 20)">
    <polygon points="10,0 562,0 572,10 572,155 562,165 10,165 0,155 0,10" fill="#051226" stroke="#00e5ff" stroke-opacity="0.5" stroke-width="1.2"/>
    <text x="18" y="24" class="tag" fill="#00e5ff">🧬 S.H.I.E.L.D. BIO-INTEL // PDB TARGET OF THE DAY</text>

    <g transform="translate(18, 42)">
      <polygon points="12,0 102,0 114,12 114,88 102,100 12,100 0,88 0,12" fill="#041930" stroke="#00e5ff" stroke-width="1.5" filter="url(#mglow)"/>
      <text x="57" y="38" text-anchor="middle" class="tag" fill="#fbbf24">RCSB PDB</text>
      <text x="57" y="70" text-anchor="middle" class="pdb-big">{html.escape(target['pdb_id'])}</text>
      <text x="57" y="90" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10" fill="#fbbf24" font-weight="700">{html.escape(target['resolution'])}</text>
    </g>

    <g transform="translate(150, 44)">
      <text x="0" y="14" class="tag" fill="#fbbf24">{html.escape(target['class'])}</text>
      <text x="0" y="38" class="title">{html.escape(target['name'][:46])}</text>
      <text x="0" y="61" class="mono">LIGAND: <tspan fill="#00e5ff">{html.escape(target['ligand'])}</tspan></text>
      <text x="0" y="84" class="sub">{html.escape(target['note'][:68])}</text>
      <rect x="0" y="96" width="178" height="19" rx="3" fill="#00e5ff" fill-opacity="0.14" stroke="#00e5ff" stroke-opacity="0.45"/>
      <text x="89" y="109" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="#e0faff">RCSB.ORG/STRUCTURE/{html.escape(target['pdb_id'])}</text>
    </g>
  </g>

  <!-- Right Panel: J.A.R.V.I.S. Live Radar & Curiosity Intel -->
  <g transform="translate(614, 20)">
    <polygon points="10,0 552,0 562,10 562,155 552,165 10,165 0,155 0,10" fill="#091124" stroke="#fbbf24" stroke-opacity="0.45" stroke-width="1.2"/>
    <circle cx="24" cy="20" r="4" fill="#ef4444" filter="url(#mglow)">
      <animate attributeName="opacity" values="1;0.25;1" dur="1.6s" repeatCount="indefinite"/>
    </circle>
    <text x="36" y="24" class="tag" fill="#fbbf24">🛰️ J.A.R.V.I.S. LIVE RADAR &amp; DAILY CHEMINFORMATICS INTEL</text>

    <g transform="translate(18, 40)">
      <rect x="0" y="0" width="256" height="44" rx="5" fill="#06162d" stroke="#00e5ff" stroke-opacity="0.5"/>
      <text x="12" y="17" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="#00e5ff">LATEST DEPLOYED PROTOCOL</text>
      <text x="12" y="34" font-family="ui-monospace, Menlo, monospace" font-size="12.5" font-weight="800" fill="#f8fafc">{html.escape(latest_name[:22])} <tspan fill="#7dd3fc" font-size="10">({latest_date})</tspan></text>
    </g>
    <g transform="translate(288, 40)">
      <rect x="0" y="0" width="256" height="44" rx="5" fill="#1a1106" stroke="#fbbf24" stroke-opacity="0.55"/>
      <text x="12" y="17" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="#fbbf24">FLAGSHIP MARK PROTOCOL</text>
      <text x="12" y="34" font-family="ui-monospace, Menlo, monospace" font-size="12.5" font-weight="800" fill="#f8fafc">{html.escape(top_name[:19])} <tspan fill="#fbbf24">★ {top_stars}</tspan></text>
    </g>

    <g transform="translate(18, 96)">
      <rect x="0" y="0" width="526" height="54" rx="5" fill="#040b1a" stroke="#ef4444" stroke-opacity="0.45"/>
      <text x="14" y="17" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="700" fill="#fca5a5">⚡ DID YOU KNOW? // BRIEFING #{(day_index % 99) + 1:02d}</text>
      <text x="14" y="33" class="sub" font-size="11.5">{fact_l1}</text>
      <text x="14" y="47" class="sub" font-size="11.5">{fact_l2}</text>
    </g>
  </g>
</svg>
"""
    out_path = ROOT / "assets" / "molecule-of-the-day.svg"
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} (PDB={target['pdb_id']})")


def generate_repo_cards(repos: list) -> None:
    """Generate 8 clickable Avengers / Stark Protocol Bento SVG cards (MARK-I .. MARK-VIII)."""
    repo_map = {r.get("name"): r for r in repos}
    out_dir = ROOT / "assets" / "repos"
    out_dir.mkdir(parents=True, exist_ok=True)

    lang_colors = {
        "Python": "#00e5ff",
        "Jupyter Notebook": "#fbbf24",
        "JavaScript": "#ef4444",
        "HTML": "#38bdf8",
    }

    for cfg in FEATURED_REPOS:
        data = repo_map.get(cfg["repo"], {})
        stars = data.get("stargazers_count", 0)
        forks = data.get("forks_count", 0)
        lang = data.get("language") or "Python"
        lang_col = lang_colors.get(lang, "#38bdf8")
        desc = (data.get("description") or cfg["fallback_desc"]).strip()
        wrapped = textwrap.wrap(desc, width=68)
        line1 = html.escape(wrapped[0]) if wrapped else ""
        if len(wrapped) > 2:
            line2_raw = textwrap.shorten(" ".join(wrapped[1:]), width=66, placeholder="…")
            line2 = html.escape(line2_raw)
        else:
            line2 = html.escape(wrapped[1]) if len(wrapped) > 1 else ""

        accent = cfg["accent"]
        stripe = cfg["stripe"]
        bg = cfg["bg"]
        pushed = (data.get("pushed_at") or "")[:7] or "ACTIVE"

        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 162" width="100%" height="162" role="img" aria-label="{html.escape(cfg['repo'])} Stark Protocol Card">
  <defs>
    <linearGradient id="cbg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#030816"/>
      <stop offset="100%" stop-color="{bg}"/>
    </linearGradient>
    <filter id="cg" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <polygon points="14,1 571,1 584,14 584,148 571,161 14,161 1,148 1,14" fill="url(#cbg)" stroke="{accent}" stroke-opacity="0.75" stroke-width="1.4"/>
  <rect x="1" y="20" width="4.5" height="50" fill="{stripe}" filter="url(#cg)"/>

  <polygon points="20,16 206,16 214,24 214,36 20,36" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.58" stroke-width="1"/>
  <text x="30" y="30" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="700" font-size="10" fill="{accent}" letter-spacing="1.1">{html.escape(cfg['tag'])}</text>

  <text x="562" y="30" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="700" font-size="11.5" fill="#fbbf24">★ {stars}   <tspan fill="#bae6fd">⑂ {forks}</tspan></text>

  <text x="20" y="64" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-weight="800" font-size="21" fill="#f8fafc">{html.escape(cfg['repo'])}</text>

  <text x="20" y="88" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-weight="500" font-size="12.5" fill="#bae6fd">{line1}</text>
  <text x="20" y="106" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-weight="500" font-size="12.5" fill="#bae6fd">{line2}</text>

  <line x1="20" y1="122" x2="565" y2="122" stroke="{accent}" stroke-opacity="0.25" stroke-width="1"/>
  <circle cx="27" cy="141" r="4.5" fill="{lang_col}"/>
  <text x="39" y="145" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="600" font-size="11" fill="#e0faff">{html.escape(lang)}</text>
  <text x="210" y="145" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="600" font-size="10.5" fill="#7dd3fc">SYNC :: {html.escape(pushed)}</text>

  <polygon points="424,129 557,129 565,137 565,151 424,151" fill="{stripe}" fill-opacity="0.18" stroke="{accent}" stroke-opacity="0.8" stroke-width="1"/>
  <text x="494" y="144" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="800" font-size="10.2" fill="{accent}" letter-spacing="0.8">{html.escape(cfg['cta'])}</text>
</svg>
"""
        out_path = out_dir / f"repo-{cfg['slug']}.svg"
        out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {len(FEATURED_REPOS)} Stark Protocol repo cards into {out_dir}")


def sync_orcid_publications() -> int:
    readme_path = ROOT / "README.md"
    data = safe_fetch_json(
        f"https://pub.orcid.org/v3.0/{ORCID_ID}/works",
        headers={"Accept": "application/json"},
    )
    if not isinstance(data, dict):
        return 5

    groups = data.get("group", [])
    rows = []
    for g in groups:
        ws = (g.get("work-summary") or [{}])[0]
        title = (ws.get("title") or {}).get("title", {}).get("value", "").strip()
        year = ((ws.get("publication-date") or {}).get("year") or {}).get("value", "—")
        journal = (ws.get("journal-title") or {}).get("value", "Journal Article")
        doi = ""
        for ext in (ws.get("external-ids") or {}).get("external-id", []):
            if ext.get("external-id-type") == "doi":
                doi = ext.get("external-id-value", "")
                break
        if title:
            doi_badge = (
                f"[![DOI](https://img.shields.io/badge/DOI-{doi.replace('-', '--')}-00e5ff?style=flat-square&labelColor=030917)](https://doi.org/{doi})"
                if doi
                else "—"
            )
            rows.append(f"| **`{year}`** | {title} | *{journal}* | {doi_badge} |")

    if rows and readme_path.exists():
        block = (
            "<!-- ORCID_PUBLICATIONS:START -->\n"
            "| Year | Publication | Journal | Link |\n"
            "|:---:|---|---|---|\n"
            + "\n".join(rows)
            + "\n<!-- ORCID_PUBLICATIONS:END -->"
        )
        content = readme_path.read_text(encoding="utf-8")
        new_content = re.sub(
            r"<!-- ORCID_PUBLICATIONS:START -->.*?<!-- ORCID_PUBLICATIONS:END -->",
            block,
            content,
            flags=re.DOTALL,
        )
        if new_content != content:
            readme_path.write_text(new_content, encoding="utf-8")
            print(f"Updated ORCID publications in {readme_path} ({len(rows)} works)")

    return len(rows) or 5


def main() -> None:
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    events = safe_fetch_json(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")
    orcid_count = sync_orcid_publications()

    generate_stats_hud(user, repos, events, orcid_count)
    generate_molecule_of_the_day(repos)
    generate_repo_cards(repos)


if __name__ == "__main__":
    main()
