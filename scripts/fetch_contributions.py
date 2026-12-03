"""Fetch the public GitHub contribution calendar without an API token."""
from datetime import date
import json
from pathlib import Path
import re

import requests
from bs4 import BeautifulSoup

USERNAME = "lopezqueirhol-debug"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def main() -> None:
    url = f"https://github.com/users/{USERNAME}/contributions"
    response = requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    tooltips = {
        tooltip.get("for"): tooltip.get_text(" ", strip=True)
        for tooltip in soup.select("tool-tip[for]")
    }

    days = []
    for cell in soup.select("td[data-date]"):
        tooltip = tooltips.get(cell.get("id"), "")
        match = re.search(r"([\d,]+) contributions?", tooltip, re.IGNORECASE)
        count = int(match.group(1).replace(",", "")) if match else 0
        level = cell.get("data-level", "0")
        try:
            level = max(0, min(4, int(level)))
        except (TypeError, ValueError):
            level = 0
        days.append({"date": cell["data-date"], "count": count, "level": level})

    if not days:
        raise SystemExit(
            "No se encontraron contribuciones; puede haber cambiado el HTML publico de GitHub."
        )

    days.sort(key=lambda item: item["date"])
    output = Path("data/contributions.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(
            {
                "username": USERNAME,
                "updated": date.today().isoformat(),
                "days": days,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Guardados {len(days)} dias en {output}")


if __name__ == "__main__":
    main()
