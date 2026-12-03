"""Generate a GitHub stats card and a top-languages card as local SVGs."""
from datetime import datetime, timezone
import os
from pathlib import Path
import xml.sax.saxutils as saxutils

import requests

USERNAME = "lopezqueirhol-debug"
API = "https://api.github.com"
TIMEOUT = 30

LANG_COLORS = {
    "C#": "#178600",
    "C++": "#f34b7d",
    "CSS": "#563d7c",
    "Go": "#00ADD8",
    "HTML": "#e34c26",
    "Java": "#b07219",
    "JavaScript": "#f7df1e",
    "Jupyter Notebook": "#DA5B0B",
    "PHP": "#4F5D95",
    "Python": "#3572A5",
    "Shell": "#89e051",
    "TypeScript": "#3178c6",
    "Vue": "#41b883",
}
FALLBACK_COLORS = ["#39d353", "#79c0ff", "#d2a8ff", "#ffa657", "#7ee787"]

HEADERS = {
    "User-Agent": "profile-readme-generator",
    "Accept": "application/vnd.github+json",
}
if os.getenv("GITHUB_TOKEN"):
    HEADERS["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"


def get_json(url: str):
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def collect() -> tuple[dict, list[dict]]:
    user = get_json(f"{API}/users/{USERNAME}")
    repos: list[dict] = []
    page = 1
    while True:
        chunk = get_json(
            f"{API}/users/{USERNAME}/repos?per_page=100&page={page}&sort=updated"
        )
        repos.extend(chunk)
        if len(chunk) < 100:
            break
        page += 1
    return user, repos


def language_totals(repos: list[dict]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for repo in repos:
        languages = {}
        if not repo.get("fork") and repo.get("languages_url"):
            try:
                languages = get_json(repo["languages_url"])
            except Exception:
                languages = {}
        if not languages and repo.get("language"):
            languages = {repo["language"]: max(1, int(repo.get("size", 1)))}
        for name, size in languages.items():
            totals[name] = totals.get(name, 0) + int(size)
    return totals


def stats_svg(user: dict, repos: list[dict], updated: str) -> str:
    stars = sum(int(repo.get("stargazers_count", 0)) for repo in repos)
    forks = sum(int(repo.get("forks_count", 0)) for repo in repos)
    items = [
        ("Repos", int(user.get("public_repos", len(repos)))),
        ("Stars", stars),
        ("Forks", forks),
        ("Followers", int(user.get("followers", 0))),
        ("Following", int(user.get("following", 0))),
    ]
    width, height = 420, 165
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        f"<!-- generated {updated} -->",
        '<rect width="100%" height="100%" rx="12" fill="#0d1117" stroke="#30363d"/>',
        '<text x="20" y="30" fill="#39d353" font-family="monospace" font-size="13">'
        f"{USERNAME} \u00b7 github stats</text>",
        f'<text x="{width - 20}" y="30" text-anchor="end" fill="#8b949e" '
        f'font-family="monospace" font-size="10">updated {updated}</text>',
        f'<line x1="20" y1="42" x2="{width - 20}" y2="42" stroke="#30363d"/>',
    ]
    positions = [(20, 72), (155, 72), (290, 72), (20, 124), (155, 124)]
    for (label, value), (x, y) in zip(items, positions):
        parts.append(
            f'<text x="{x}" y="{y}" fill="#39d353" font-family="monospace" '
            f'font-size="24">{value}</text>'
            f'<text x="{x}" y="{y + 18}" fill="#8b949e" font-family="monospace" '
            f'font-size="11">{label}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def languages_svg(totals: dict[str, int], updated: str) -> str:
    width, height = 420, 165
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)[:5]
    total = sum(size for _, size in ranked) or 1
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        f"<!-- generated {updated} -->",
        '<rect width="100%" height="100%" rx="12" fill="#0d1117" stroke="#30363d"/>',
        '<text x="20" y="30" fill="#39d353" font-family="monospace" font-size="13">'
        "Top languages</text>",
        f'<text x="{width - 20}" y="30" text-anchor="end" fill="#8b949e" '
        f'font-family="monospace" font-size="10">by code volume</text>',
        f'<line x1="20" y1="42" x2="{width - 20}" y2="42" stroke="#30363d"/>',
    ]
    escape = saxutils.escape
    for index, (name, size) in enumerate(ranked):
        y = 56 + index * 22
        color = LANG_COLORS.get(name, FALLBACK_COLORS[index % len(FALLBACK_COLORS)])
        percent = 100 * size / total
        bar_width = max(3, round(240 * size / total))
        parts.append(
            f'<text x="20" y="{y + 10}" fill="#c9d1d9" font-family="monospace" '
            f'font-size="11">{escape(name)}</text>'
            f'<rect x="120" y="{y + 2}" width="240" height="9" rx="4" fill="#161b22"/>'
            f'<rect x="120" y="{y + 2}" width="{bar_width}" height="9" rx="4" '
            f'fill="{color}"/>'
            f'<text x="{width - 20}" y="{y + 10}" text-anchor="end" fill="#8b949e" '
            f'font-family="monospace" font-size="10">{percent:.1f}%</text>'
        )
    if not ranked:
        parts.append(
            '<text x="20" y="70" fill="#8b949e" font-family="monospace" '
            'font-size="11">Sin datos de lenguajes todavia</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    user, repos = collect()
    totals = language_totals(repos)
    Path("github-stats.svg").write_text(stats_svg(user, repos, updated), encoding="utf-8")
    Path("top-langs.svg").write_text(languages_svg(totals, updated), encoding="utf-8")
    print(f"Generados github-stats.svg y top-langs.svg ({len(repos)} repos)")


if __name__ == "__main__":
    main()
