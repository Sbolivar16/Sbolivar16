#!/usr/bin/env python3
"""Generate clean minimalist SVG cards (metrics, daily PDB, repo grid) & sync ORCID works."""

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
        "class": "Immuno-Oncology · Heme Dioxygenase",
        "ligand": "L-Tryptophan / Natural Product Inhibitors",
        "resolution": "2.20 Å",
    },
    {
        "pdb_id": "1M17",
        "name": "EGFR Tyrosine Kinase Domain + Erlotinib",
        "class": "Oncology · Receptor Tyrosine Kinase",
        "ligand": "AQ4 (Erlotinib)",
        "resolution": "2.60 Å",
    },
    {
        "pdb_id": "2FOM",
        "name": "Dengue Virus NS2B-NS3 Serine Protease",
        "class": "Antiviral · Flavivirus Protease",
        "ligand": "Catalytic Triad (His51-Asp75-Ser135)",
        "resolution": "1.50 Å",
    },
    {
        "pdb_id": "6LU7",
        "name": "SARS-CoV-2 Main Protease (Mpro / 3CLpro)",
        "class": "Antiviral · Cysteine Protease",
        "ligand": "N3 Peptidomimetic Inhibitor",
        "resolution": "2.16 Å",
    },
    {
        "pdb_id": "4MNF",
        "name": "BRAF V600E Oncogenic Kinase Complex",
        "class": "Oncology · MAPK Signaling",
        "ligand": "Vemurafenib / Type-I Inhibitor",
        "resolution": "2.50 Å",
    },
    {
        "pdb_id": "1HCK",
        "name": "Human Cyclin-Dependent Kinase 2 (CDK2)",
        "class": "Cell Cycle · Ser/Thr Kinase",
        "ligand": "ATP-Competitive Scaffolds",
        "resolution": "1.90 Å",
    },
    {
        "pdb_id": "3ERK",
        "name": "MAP Kinase ERK2 Structural Complex",
        "class": "Signaling · Cancer Therapeutics",
        "ligand": "Allosteric & ATP-Site Modulators",
        "resolution": "2.10 Å",
    },
]

FEATURED_REPOS = [
    {
        "repo": "ProtNexus-AI",
        "slug": "protnexus-ai",
        "tag": "PPI & 3D Docking Studio",
        "fallback_desc": "Cytoscape-style Protein-Protein Interaction & 3D Structural Docking Studio with a Real-Time AI Tutor.",
    },
    {
        "repo": "OncoScout-AI",
        "slug": "oncoscout-ai",
        "tag": "Oncology QSAR · AUC 0.955",
        "fallback_desc": "Bilingual QSAR screening across 45 cancer cell lines (12 tumor types) & 30 PDB docking targets.",
    },
    {
        "repo": "MolecularDocking",
        "slug": "moleculardocking",
        "tag": "Multi-Engine Docking",
        "fallback_desc": "Curated Colab & Python workflows for AutoDock Vina, GNINA CNN, PandaDock & UniGBSA rescoring.",
    },
    {
        "repo": "BioDock-Lab-3D",
        "slug": "biodock-lab-3d",
        "tag": "Interactive 3D WebGL Lab",
        "fallback_desc": "Browser-based 3D Molecular Docking Virtual Laboratory powered by React, Three.js & 3Dmol.js.",
    },
    {
        "repo": "Docking-Suite-Multimotor-Colab",
        "slug": "docking-suite",
        "tag": "Colab Docking Suite",
        "fallback_desc": "Trilingual multi-engine docking suite: pH prep, DUD-E/ROC/BEDROC validation & BindView 2D/3D reports.",
    },
    {
        "repo": "TargetScout-PDB-Colab",
        "slug": "targetscout-pdb",
        "tag": "Target Discovery · PDB",
        "fallback_desc": "Therapeutic target discovery (OpenTargets, UniProt, PDB), MolProbity validation & PROPKA3/Meeko prep.",
    },
    {
        "repo": "KhemSAR",
        "slug": "khemsar",
        "tag": "AI-Assisted QSAR & Design",
        "fallback_desc": "Multilingual (ES/EN/PT) AI-assisted QSAR/SAR modeling, scientific tutoring & bioisosteric de novo design.",
    },
    {
        "repo": "MD-Prep-Studio",
        "slug": "md-prep-studio",
        "tag": "GROMACS MD Setup · Zenodo DOI",
        "fallback_desc": "Automated protein-ligand GROMACS MD setup from docking poses: PDBFixer, PROPKA, ACPYPE & SLURM scripts.",
    },
]


def fetch_json(url: str, headers: dict[str, str] | None = None) -> dict | list:
    req_headers = {"User-Agent": "Sbolivar16-Minimal-Updater/4.0"}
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


def generate_stats_card(user: dict, repos: list, orcid_count: int) -> None:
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
        "Jupyter Notebook": "#58a6ff",
        "Python": "#c9d1d9",
        "JavaScript": "#8b949e",
        "HTML": "#6e7681",
    }

    bar_width = 430
    x_offset = 0
    bar_rects = []
    legend_items = []
    for idx, (lang, count) in enumerate(sorted_langs):
        pct = (count / total_lang_repos) * 100
        seg_w = max(8, round((count / total_lang_repos) * bar_width))
        if idx == len(sorted_langs) - 1:
            seg_w = max(8, bar_width - x_offset)
        color = lang_colors.get(lang, "#6e7681")
        bar_rects.append(
            f'<rect x="{x_offset}" y="0" width="{seg_w}" height="7" fill="{color}"/>'
        )
        lx = (idx % 2) * 220
        ly = (idx // 2) * 22
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="4" cy="5" r="3.5" fill="{color}"/>'
            f'<text x="14" y="9" class="ltxt">{html.escape(lang)} · {pct:.0f}%</text>'
            f"</g>"
        )
        x_offset += seg_w

    updated_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 176" width="100%" height="176" role="img" aria-label="Open-Source Research Metrics for {USERNAME}">
  <defs>
    <clipPath id="barClip">
      <rect x="0" y="0" width="{bar_width}" height="7" rx="3.5"/>
    </clipPath>
  </defs>
  <style>
    .kicker {{ font: 600 10.5px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #8b949e; letter-spacing: 1.6px; }}
    .val {{ font: 700 28px -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; fill: #f0f6fc; }}
    .lbl {{ font: 500 11.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; fill: #8b949e; }}
    .ltxt {{ font: 500 11.5px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #c9d1d9; }}
    .meta {{ font: 500 10.5px ui-monospace, SFMono-Regular, Menlo, monospace; fill: #6e7681; }}
  </style>

  <rect x="0.75" y="0.75" width="1198.5" height="174.5" rx="12" fill="#0d1117" stroke="#262c36" stroke-width="1.2"/>
  <text x="28" y="30" class="kicker">OPEN-SOURCE METRICS · AUTO-SYNCED</text>
  <text x="1172" y="30" text-anchor="end" class="meta">Updated {updated_str}</text>
  <line x1="28" y1="42" x2="1172" y2="42" stroke="#21262d" stroke-width="1"/>

  <!-- 5 Minimalist Metric Tiles -->
  <g transform="translate(28, 56)">
    <rect width="124" height="92" rx="8" fill="#131922" stroke="#262c36"/>
    <text x="18" y="45" class="val">{total_stars}</text>
    <text x="18" y="71" class="lbl">Stars</text>
  </g>
  <g transform="translate(166, 56)">
    <rect width="124" height="92" rx="8" fill="#131922" stroke="#262c36"/>
    <text x="18" y="45" class="val">{total_forks}</text>
    <text x="18" y="71" class="lbl">Forks</text>
  </g>
  <g transform="translate(304, 56)">
    <rect width="124" height="92" rx="8" fill="#131922" stroke="#262c36"/>
    <text x="18" y="45" class="val">{len(public_repos)}</text>
    <text x="18" y="71" class="lbl">Repositories</text>
  </g>
  <g transform="translate(442, 56)">
    <rect width="124" height="92" rx="8" fill="#131922" stroke="#262c36"/>
    <text x="18" y="45" class="val">{followers}</text>
    <text x="18" y="71" class="lbl">Followers</text>
  </g>
  <g transform="translate(580, 56)">
    <rect width="124" height="92" rx="8" fill="#131922" stroke="#262c36"/>
    <text x="18" y="45" class="val">{orcid_count}</text>
    <text x="18" y="71" class="lbl">ORCID Papers</text>
  </g>

  <!-- Language Distribution -->
  <g transform="translate(740, 62)">
    <text x="0" y="10" class="kicker">PRIMARY LANGUAGES</text>
    <g transform="translate(0, 24)" clip-path="url(#barClip)">
      {''.join(bar_rects)}
    </g>
    <g transform="translate(0, 48)">
      {''.join(legend_items)}
    </g>
  </g>
</svg>
"""
    out_path = ROOT / "assets" / "stats-card.svg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} (stars={total_stars}, forks={total_forks}, repos={len(public_repos)})")


def generate_molecule_of_the_day(repos: list) -> None:
    day_index = datetime.now(timezone.utc).date().toordinal()
    target = dict(CURATED_TARGETS[day_index % len(CURATED_TARGETS)])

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
    latest_date = (latest_repo.get("pushed_at") or "")[:10] or "Active"
    top_name = top_repo.get("name", "MolecularDocking")
    top_stars = top_repo.get("stargazers_count", 32)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 132" width="100%" height="132" role="img" aria-label="Daily RCSB PDB Structure Spotlight">
  <rect x="0.75" y="0.75" width="1198.5" height="130.5" rx="12" fill="#0d1117" stroke="#262c36" stroke-width="1.2"/>

  <!-- Left: Daily PDB Structure -->
  <g transform="translate(28, 22)">
    <rect x="0" y="0" width="96" height="88" rx="8" fill="#131922" stroke="#30363d"/>
    <text x="48" y="26" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="9.5" font-weight="600" fill="#8b949e">RCSB PDB</text>
    <text x="48" y="55" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="22" font-weight="700" fill="#58a6ff">{html.escape(target['pdb_id'])}</text>
    <text x="48" y="75" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="10" fill="#c9d1d9">{html.escape(target['resolution'])}</text>

    <g transform="translate(116, 10)">
      <text x="0" y="8" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="600" fill="#8b949e" letter-spacing="1.4">DAILY STRUCTURE SPOTLIGHT · {html.escape(target['class'].upper())}</text>
      <text x="0" y="34" font-family="-apple-system, Inter, sans-serif" font-size="17" font-weight="700" fill="#f0f6fc">{html.escape(target['name'][:48])}</text>
      <text x="0" y="58" font-family="ui-monospace, Menlo, monospace" font-size="11.5" fill="#8b949e">Ligand: <tspan fill="#c9d1d9">{html.escape(target['ligand'])}</tspan></text>
    </g>
  </g>

  <line x1="740" y1="22" x2="740" y2="110" stroke="#21262d" stroke-width="1"/>

  <!-- Right: Latest & Flagship -->
  <g transform="translate(768, 26)">
    <text x="0" y="10" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="600" fill="#8b949e" letter-spacing="1.4">RECENTLY UPDATED</text>
    <text x="0" y="32" font-family="-apple-system, Inter, sans-serif" font-size="15" font-weight="600" fill="#f0f6fc">{html.escape(latest_name)} <tspan font-family="ui-monospace, Menlo, monospace" font-size="11" fill="#8b949e">· {latest_date}</tspan></text>

    <text x="0" y="62" font-family="ui-monospace, Menlo, monospace" font-size="10" font-weight="600" fill="#8b949e" letter-spacing="1.4">MOST STARRED</text>
    <text x="0" y="84" font-family="-apple-system, Inter, sans-serif" font-size="15" font-weight="600" fill="#f0f6fc">{html.escape(top_name)} <tspan font-family="ui-monospace, Menlo, monospace" font-size="11.5" fill="#58a6ff">· ★ {top_stars}</tspan></text>
  </g>
</svg>
"""
    out_path = ROOT / "assets" / "molecule-of-the-day.svg"
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} (PDB={target['pdb_id']})")


def generate_repo_cards(repos: list) -> None:
    repo_map = {r.get("name"): r for r in repos}
    out_dir = ROOT / "assets" / "repos"
    out_dir.mkdir(parents=True, exist_ok=True)

    lang_colors = {
        "Python": "#58a6ff",
        "Jupyter Notebook": "#c9d1d9",
        "JavaScript": "#8b949e",
        "HTML": "#6e7681",
    }

    for cfg in FEATURED_REPOS:
        data = repo_map.get(cfg["repo"], {})
        stars = data.get("stargazers_count", 0)
        forks = data.get("forks_count", 0)
        lang = data.get("language") or "Python"
        lang_col = lang_colors.get(lang, "#8b949e")
        desc = (data.get("description") or cfg["fallback_desc"]).strip()
        wrapped = textwrap.wrap(desc, width=68)
        line1 = html.escape(wrapped[0]) if wrapped else ""
        if len(wrapped) > 2:
            line2 = html.escape(textwrap.shorten(" ".join(wrapped[1:]), width=66, placeholder="…"))
        else:
            line2 = html.escape(wrapped[1]) if len(wrapped) > 1 else ""
        pushed = (data.get("pushed_at") or "")[:7] or "Active"

        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 150" width="100%" height="150" role="img" aria-label="{html.escape(cfg['repo'])}">
  <rect x="0.75" y="0.75" width="583.5" height="148.5" rx="10" fill="#0d1117" stroke="#262c36" stroke-width="1.2"/>

  <text x="22" y="30" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="600" font-size="10.5" fill="#58a6ff" letter-spacing="0.8">{html.escape(cfg['tag'])}</text>
  <text x="562" y="30" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="500" font-size="11.5" fill="#8b949e">★ {stars}   ⑂ {forks}</text>

  <text x="22" y="59" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif" font-weight="700" font-size="19.5" fill="#f0f6fc">{html.escape(cfg['repo'])}</text>

  <text x="22" y="83" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif" font-weight="400" font-size="12.5" fill="#8b949e">{line1}</text>
  <text x="22" y="101" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif" font-weight="400" font-size="12.5" fill="#8b949e">{line2}</text>

  <line x1="22" y1="115" x2="563" y2="115" stroke="#21262d" stroke-width="1"/>
  <circle cx="28" cy="133" r="4" fill="{lang_col}"/>
  <text x="39" y="137" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="500" font-size="11" fill="#c9d1d9">{html.escape(lang)}</text>
  <text x="200" y="137" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" fill="#6e7681">{html.escape(pushed)}</text>
  <text x="562" y="137" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-weight="600" font-size="11" fill="#c9d1d9">Open →</text>
</svg>
"""
        out_path = out_dir / f"repo-{cfg['slug']}.svg"
        out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {len(FEATURED_REPOS)} minimalist repo cards into {out_dir}")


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
            doi_link = f"[DOI ↗](https://doi.org/{doi})" if doi else "—"
            rows.append(f"| **{year}** | {title} | *{journal}* | {doi_link} |")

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
    orcid_count = sync_orcid_publications()

    generate_stats_card(user, repos, orcid_count)
    generate_molecule_of_the_day(repos)
    generate_repo_cards(repos)


if __name__ == "__main__":
    main()
