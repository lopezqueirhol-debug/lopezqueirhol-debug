"""Generate Queirhol's terminal/neofetch-style profile card."""
from datetime import datetime, timezone
from pathlib import Path
import os
import xml.sax.saxutils as saxutils

WIDTH = 490
HEIGHT = 340

ROWS = [
    ("user", "lopezqueirhol-debug", "#79c0ff"),
    ("role", "Software Dev Student", "#d2a8ff"),
    ("focus", "Developing software, developing myself", "#a5d6ff"),
    ("stack", "C# \u00b7 Java \u00b7 TypeScript \u00b7 JavaScript", "#7ee787"),
    ("status", "Open to collaborate \u00b7 ready for what's next", "#ffa657"),
    ("location", "Santo Domingo Este, DR", "#ffa657"),
]


def main() -> None:
    animated = os.getenv("STATIC") != "1"
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    escape = saxutils.escape

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}">',
        f"<!-- generated {updated} -->",
        f'<title>lopezqueirhol-debug - neofetch</title>',
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="12" fill="#0d1117" stroke="#30363d"/>',
        '<rect width="490" height="42" rx="12" fill="#161b22"/>'
        '<path d="M0 30h490v12H0z" fill="#161b22"/>',
        '<circle cx="22" cy="21" r="6" fill="#ff7b72"/>'
        '<circle cx="42" cy="21" r="6" fill="#d29922"/>'
        '<circle cx="62" cy="21" r="6" fill="#3fb950"/>',
        '<text x="245" y="26" text-anchor="middle" fill="#8b949e" '
        'font-family="monospace" font-size="13">lopezqueirhol-debug - neofetch</text>',
        "<style>text{font-family:monospace}.line{opacity:1;transform:translateY(0)}",
    ]
    if animated:
        svg.append(
            ".line{opacity:0;transform:translateY(5px);animation:show .45s ease forwards}"
            "@keyframes show{to{opacity:1;transform:translateY(0)}}"
        )
    svg.append(
        '</style><text x="24" y="82" fill="#7ee787" font-size="18">'
        "lopezqueirhol-debug@github</text>"
        '<line x1="24" y1="104" x2="185" y2="104" stroke="#30363d"/>'
    )

    for index, (key, value, color) in enumerate(ROWS):
        y = 137 + index * 30
        delay = f' style="animation-delay:{index * 0.13:.2f}s"' if animated else ""
        svg.append(
            f'<text class="line"{delay} x="28" y="{y}" fill="{color}" '
            f'font-size="14">{escape(key)}</text>'
            f'<text class="line"{delay} x="112" y="{y}" fill="#c9d1d9" '
            f'font-size="14">{escape(value)}</text>'
        )

    svg.append(
        f'<text x="24" y="322" fill="#8b949e" font-size="12">'
        f"$ last refresh: {updated}</text></svg>"
    )

    Path("info-card.svg").write_text("\n".join(svg), encoding="utf-8")
    print("Generado info-card.svg")


if __name__ == "__main__":
    main()
