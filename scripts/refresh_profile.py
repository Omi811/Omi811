"""Render dark/light SVG profile cards from public GitHub REST data.

No third-party stats service or PAT is required.
GITHUB_TOKEN is optional and used only with api.github.com (e.g. in Actions).
"""

from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
import json
import os
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
USER = "Omi811"

THEMES = {
    "dark": {
        "bg": "#11161f",
        "border": "#242e3d",
        "divider": "#212936",
        "track": "#1e2736",
        "eyebrow": "#8b949e",
        "tag": "#6e7681",
        "title": "#f0f6fc",
        "text": "#c9d1d9",
        "muted": "#8b949e",
        "accent": "#38bdf8",
        "bar_fallback": "#38bdf8",
    },
    "light": {
        "bg": "#f8fafc",
        "border": "#d8dee4",
        "divider": "#e2e8f0",
        "track": "#e2e8f0",
        "eyebrow": "#57606a",
        "tag": "#6e7781",
        "title": "#0f172a",
        "text": "#334155",
        "muted": "#57606a",
        "accent": "#0284c7",
        "bar_fallback": "#0284c7",
    },
}

LANG_COLORS = {
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "TypeScript": "#3178c6",
    "JavaScript": "#eab308",
    "Python": "#3572a5",
    "Go": "#00add8",
    "Rust": "#dea584",
    "Ruby": "#cc342d",
    "Shell": "#89e051",
    "Kotlin": "#a97bff",
}


def fetch(path: str):
    headers = {
        "User-Agent": "Omi811-public-profile-cards",
        "Accept": "application/vnd.github+json",
    }
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    req = urllib.request.Request(f"https://api.github.com/{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)


def render_shell(title: str, desc: str, tag: str, subtitle: str, body: str, stamp: str, footer_right: str, t: dict) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="430" height="206" viewBox="0 0 430 206" '
        f'role="img" aria-labelledby="t d">'
        f'<title id="t">{escape(title)}</title>'
        f'<desc id="d">{escape(desc)}</desc>'
        f'<defs><style>'
        f'.sans{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}'
        f'.mono{{font-family:ui-monospace,"SF Mono","SFMono-Regular",Menlo,Consolas,monospace}}'
        f'</style></defs>'
        f'<rect x="0.75" y="0.75" width="428.5" height="204.5" rx="12" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1.25"/>'
        f'<text x="22" y="30" fill="{t["eyebrow"]}" font-size="10" font-weight="600" letter-spacing="1.3" class="mono">{escape(title)}</text>'
        f'<text x="408" y="30" text-anchor="end" fill="{t["tag"]}" font-size="9.5" letter-spacing="0.8" class="mono">{escape(tag)}</text>'
        f'<text x="22" y="52" fill="{t["muted"]}" font-size="11.5" class="sans">{escape(subtitle)}</text>'
        f'{body}'
        f'<line x1="22" y1="162" x2="408" y2="162" stroke="{t["divider"]}" stroke-width="1"/>'
        f'<text x="22" y="185" fill="{t["tag"]}" font-size="10" class="mono">{escape(stamp)}</text>'
        f'<text x="408" y="185" text-anchor="end" fill="{t["tag"]}" font-size="10" class="mono">{escape(footer_right)}</text>'
        f'</svg>\n'
    )


def build_activity(public_repos: int, original_repos: int, pages_sites: int, stamp: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    metrics = [
        (public_repos, "PUBLIC REPOS"),
        (original_repos, "ORIGINAL"),
        (pages_sites, "PAGES SITES"),
    ]
    parts = []
    for idx, (value, label) in enumerate(metrics):
        x = 22 + idx * 138
        color = t["accent"] if idx == 2 else t["title"]
        parts.append(
            f'<text x="{x}" y="114" fill="{color}" font-size="38" font-weight="700" letter-spacing="-1" class="sans">{value}</text>'
            f'<text x="{x}" y="137" fill="{t["muted"]}" font-size="9.5" font-weight="600" letter-spacing="0.9" class="mono">{escape(label)}</text>'
        )
    desc = f"{USER}: {public_repos} public repositories, {original_repos} original non-fork repositories, {pages_sites} GitHub Pages sites."
    return render_shell(
        title="PUBLIC SNAPSHOT",
        desc=desc,
        tag="GITHUB API",
        subtitle=f"Public repository counts for @{USER}",
        body="".join(parts),
        stamp=f"Updated {stamp} UTC",
        footer_right="Refreshed weekly",
        t=t,
    )


def build_languages(languages: Counter, stamp: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    total = sum(languages.values()) or 1
    top = languages.most_common(4)
    parts = []
    row_step = 26 if len(top) <= 3 else 22
    block_h = max(0, len(top) - 1) * row_step
    start_y = 112 - block_h // 2
    for idx, (lang, count) in enumerate(top):
        y = start_y + idx * row_step
        bar_w = max(8.0, 206.0 * count / total)
        dot_color = LANG_COLORS.get(lang, t["bar_fallback"])
        unit = "repo" if count == 1 else "repos"
        parts.append(
            f'<circle cx="27" cy="{y - 4}" r="3.5" fill="{dot_color}"/>'
            f'<text x="38" y="{y}" fill="{t["text"]}" font-size="11.5" class="sans">{escape(lang)}</text>'
            f'<rect x="128" y="{y - 7.5}" width="206" height="7" rx="3.5" fill="{t["track"]}"/>'
            f'<rect x="128" y="{y - 7.5}" width="{bar_w:.1f}" height="7" rx="3.5" fill="{dot_color}"/>'
            f'<text x="408" y="{y}" text-anchor="end" fill="{t["muted"]}" font-size="10.5" class="mono">{count} {unit}</text>'
        )
    summary = ", ".join(f"{lang}: {count}" for lang, count in top) or "No primary languages detected"
    return render_shell(
        title="LANGUAGE MIX",
        desc=f"Primary language counts across original public repos: {summary}.",
        tag="ORIGINAL REPOS",
        subtitle="Grouped by primary repository language",
        body="".join(parts),
        stamp=f"Updated {stamp} UTC",
        footer_right="By repo count",
        t=t,
    )


def main() -> None:
    profile = fetch(f"users/{USER}")
    repos = []
    page = 1
    while True:
        batch = fetch(f"users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    originals = [r for r in repos if not r["fork"]]
    pages_sites = sum(1 for r in originals if r.get("has_pages"))
    languages = Counter(r["language"] for r in originals if r.get("language"))

    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d")

    outputs = {
        "activity-dark.svg": build_activity(profile["public_repos"], len(originals), pages_sites, stamp, "dark"),
        "activity-light.svg": build_activity(profile["public_repos"], len(originals), pages_sites, stamp, "light"),
        "languages-dark.svg": build_languages(languages, stamp, "dark"),
        "languages-light.svg": build_languages(languages, stamp, "light"),
        "profile-snapshot.json": json.dumps(
            {
                "updated_utc": now.isoformat(),
                "user": USER,
                "public_repos": profile["public_repos"],
                "original_public_repos": len(originals),
                "pages_sites": pages_sites,
                "followers": profile["followers"],
                "primary_language_repo_counts": dict(languages.most_common()),
            },
            indent=2,
        )
        + "\n",
    }

    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    # Write atomically only after every network fetch and render succeeds.
    for name, content in outputs.items():
        target = assets / name
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(content, encoding="utf-8")
        tmp.replace(target)

    print(
        f"Updated dark/light snapshot SVGs for @{USER}: "
        f"{profile['public_repos']} public, {len(originals)} original, {pages_sites} Pages sites."
    )


if __name__ == "__main__":
    main()
