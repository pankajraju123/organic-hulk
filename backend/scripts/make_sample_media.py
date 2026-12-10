"""Generate illustrated sample packshots (SVG) for the dev seed catalog.

    .venv/bin/python scripts/make_sample_media.py   # writes media/products/sample-*.svg

These are drawn illustrations in the design-system palette, not photographs. Replace them
with real photos via `python -m app.media add-image …` (see backend/README.md).
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "media" / "products"
W, H = 800, 1000  # 4:5, matches the storefront card frame

INK, FOREST, CANVAS, STONE, LINE = "#181C18", "#1B4332", "#FAF9F5", "#F2EFE9", "#E2DDD3"


def frame(body: str, tint: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
  <radialGradient id="bg" cx="35%" cy="25%" r="90%">
    <stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="{CANVAS}"/>
    <stop offset="1" stop-color="{tint}"/>
  </radialGradient>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/>
    <stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g fill="none" stroke="{FOREST}" stroke-opacity=".14" stroke-width="3" stroke-linecap="round">
  <path d="M60 960c40-140 90-240 190-330"/><path d="M118 820c-40-8-70-36-80-78 40 6 70 30 80 78Z"/>
  <path d="M150 750c6-44 30-76 72-90-2 44-28 76-72 90Z"/><path d="M740 60c-50 90-80 190-80 320"/>
  <path d="M690 180c34-18 70-18 100 0-34 18-66 18-100 0Z"/><path d="M682 250c-34-16-68-14-96 8 34 16 68 14 96-8Z"/>
</g>
<ellipse cx="400" cy="880" rx="250" ry="34" fill="{INK}" fill-opacity=".10"/>
{body}
</svg>
"""


def label(cx: float, y: float, w: float, title: str, sub: str, color: str = FOREST) -> str:
    narrow = w < 260  # bottles: smaller, tighter subtitle so it fits the label
    sub_size, spacing = (20, 1.5) if narrow else (26, 3)
    return f"""<g>
  <rect x="{cx - w / 2}" y="{y}" width="{w}" height="150" rx="18" fill="{CANVAS}" stroke="{LINE}" stroke-width="3"/>
  <text x="{cx}" y="{y + 66}" text-anchor="middle" font-family="Georgia, serif" font-size="40" font-weight="600" fill="{color}">{escape(title)}</text>
  <line x1="{cx - 60}" x2="{cx + 60}" y1="{y + 88}" y2="{y + 88}" stroke="#C26D1F" stroke-width="3"/>
  <text x="{cx}" y="{y + 124}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="{sub_size}" letter-spacing="{spacing}" fill="#525B52">{escape(sub.upper())}</text>
</g>"""


def sack(color: str, title: str, sub: str) -> str:
    return f"""<path d="M250 300 Q240 250 290 230 L510 230 Q560 250 550 300 L600 820 Q600 870 550 870 L250 870 Q200 870 200 820 Z" fill="{color}"/>
<path d="M290 230 Q400 190 510 230 L500 270 Q400 245 300 270 Z" fill="{INK}" fill-opacity=".15"/>
<path d="M330 205 Q400 170 470 205" fill="none" stroke="#8A4A12" stroke-width="10" stroke-linecap="round"/>
<path d="M250 300 L600 820" stroke="#fff" stroke-opacity=".06" stroke-width="80"/>
{label(400, 470, 330, title, sub)}"""


def bottle(liquid: str, title: str, sub: str) -> str:
    return f"""<rect x="365" y="150" width="70" height="60" rx="10" fill="{FOREST}"/>
<path d="M375 210 L425 210 L430 290 Q520 330 520 420 L520 820 Q520 870 470 870 L330 870 Q280 870 280 820 L280 420 Q280 330 370 290 Z" fill="{liquid}" fill-opacity=".85"/>
<path d="M300 420 L300 820 Q300 850 330 850 L340 850 L340 420 Z" fill="url(#shine)"/>
{label(400, 500, 210, title, sub)}"""


def jar(fill: str, lid: str, title: str, sub: str) -> str:
    return f"""<rect x="250" y="300" width="300" height="70" rx="16" fill="{lid}"/>
<rect x="240" y="360" width="320" height="22" rx="8" fill="{INK}" fill-opacity=".18"/>
<path d="M240 382 L560 382 Q600 400 600 450 L600 820 Q600 870 550 870 L250 870 Q200 870 200 820 L200 450 Q200 400 240 382 Z" fill="{fill}"/>
<path d="M225 450 L225 820 Q225 845 250 845 L270 845 L270 450 Z" fill="url(#shine)"/>
{label(400, 520, 330, title, sub)}"""


def pouch(color: str, title: str, sub: str) -> str:
    return f"""<path d="M240 250 L560 250 L570 300 L590 860 Q590 875 575 875 L225 875 Q210 875 210 860 L230 300 Z" fill="{color}"/>
<rect x="240" y="250" width="320" height="40" fill="{INK}" fill-opacity=".14"/>
<circle cx="400" cy="275" r="9" fill="{CANVAS}"/>
{label(400, 480, 300, title, sub)}"""


def kurta(color: str, title: str, sub: str) -> str:
    return f"""<path d="M320 200 Q400 250 480 200 L600 250 L680 470 L600 500 L560 380 L570 880 L230 880 L240 380 L200 500 L120 470 L200 250 Z" fill="{color}"/>
<path d="M370 215 Q400 300 430 215" fill="none" stroke="{CANVAS}" stroke-width="6"/>
<path d="M400 290 L400 520" stroke="{CANVAS}" stroke-width="4" stroke-dasharray="6 10"/>
<g stroke="{CANVAS}" stroke-opacity=".35" stroke-width="3">
  <path d="M240 800 H560"/><path d="M240 830 H560"/></g>
{label(400, 590, 280, title, sub)}"""


def comb(title: str, sub: str) -> str:
    teeth = "".join(
        f'<rect x="{190 + i * 21}" y="430" width="11" height="170" rx="5" fill="#A0703F"/>'
        for i in range(20)
    )
    return f"""<rect x="170" y="330" width="460" height="120" rx="40" fill="#B98552"/>
<path d="M200 360 H600" stroke="#8A5A2B" stroke-width="4" stroke-opacity=".5"/>
{teeth}
{label(400, 660, 330, title, sub)}"""


def copper(title: str, sub: str) -> str:
    return f"""<defs><linearGradient id="cu" x1="0" x2="1">
  <stop offset="0" stop-color="#8A4A12"/><stop offset=".35" stop-color="#D98B4B"/>
  <stop offset=".6" stop-color="#C26D1F"/><stop offset="1" stop-color="#7A3E10"/></linearGradient></defs>
<rect x="335" y="140" width="130" height="80" rx="18" fill="#6B3A12"/>
<rect x="290" y="210" width="220" height="660" rx="60" fill="url(#cu)"/>
<g stroke="#000" stroke-opacity=".12" stroke-width="4" fill="none">
  <path d="M290 330 H510"/><path d="M290 760 H510"/></g>
{label(400, 470, 200, title, sub, color="#6B3A12")}"""


def soap(title: str, sub: str) -> str:
    bars = "".join(
        f'<rect x="230" y="{560 - i * 120}" width="340" height="110" rx="34" fill="{c}"/>'
        f'<rect x="270" y="{585 - i * 120}" width="260" height="60" rx="24" fill="#fff" fill-opacity=".18"/>'
        for i, c in enumerate(("#6F8F5A", "#7FA06A", "#8FB079"))
    )
    return f"""{bars}
{label(400, 690, 330, title, sub)}"""


def towel(title: str, sub: str) -> str:
    layers = "".join(
        f'<rect x="200" y="{600 - i * 90}" width="400" height="86" rx="20" fill="{c}"/>'
        f'<path d="M200 {618 - i * 90} H600" stroke="{CANVAS}" stroke-opacity=".5" stroke-width="5"/>'
        f'<path d="M200 {668 - i * 90} H600" stroke="{CANVAS}" stroke-opacity=".5" stroke-width="5"/>'
        for i, c in enumerate(("#D8CBB4", "#E6DCC8", "#F0E8DA"))
    )
    return f"""{layers}
{label(400, 710, 330, title, sub)}"""


SAMPLES = {
    "organic-basmati-rice": (sack("#E9DDC4", "Basmati", "Aged · Unpolished"), "#E7DCC9"),
    "organic-brown-rice": (sack("#C9A97C", "Brown Rice", "Whole grain"), "#E2D3BC"),
    "cold-pressed-groundnut-oil": (bottle("#D9A441", "Groundnut", "Cold-pressed"), "#EDE0C2"),
    "a2-desi-cow-ghee": (jar("#F2D88A", FOREST, "A2 Ghee", "Bilona method"), "#EFE3BF"),
    "himalayan-wildflower-honey": (
        jar("#C9801F", "#8A4A12", "Wild Honey", "Raw · Kinnaur"),
        "#EBD6B5",
    ),
    "organic-jaggery-powder": (pouch("#9C6A3A", "Jaggery", "Unrefined"), "#E6D5BF"),
    "handloom-cotton-kurta": (kurta("#2F5D50", "Handloom", "Cotton kurta"), "#DCE5DF"),
    "handwoven-cotton-towel": (towel("Cotton", "Handwoven"), "#E9E1D2"),
    "neem-wood-comb": (comb("Neem Comb", "Hand-carved"), "#E8DCC8"),
    "herbal-neem-soap": (soap("Neem Soap", "Cold-process"), "#DFE6D6"),
    "copper-water-bottle": (copper("Copper", "Pure"), "#EFD9C4"),
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, (body, tint) in SAMPLES.items():
        (OUT / f"sample-{slug}.svg").write_text(frame(body, tint), encoding="utf-8")
    print(f"Wrote {len(SAMPLES)} illustrations to {OUT}")


if __name__ == "__main__":
    main()
