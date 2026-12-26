"""Build and describe a static social preview for GitHub Pages."""
from html import escape
from pathlib import Path
from struct import unpack
import typst

SITE_URL = "https://tani.github.io/visual-lean4-reference/"
TITLE = "Visual Lean 4 Reference"
IMAGE = "ogp.png"
WIDTH, HEIGHT = 1200, 630
ALT = "Visual Lean 4 Reference — intro h の図解とリファレンスの概要"

def description(entries, figures):
    return f"Lean 4のタクティックを図解で理解する。{entries}項目・{figures}図解、実行可能な証明例と実際のInfoViewを収録。"

def metadata(entries, figures):
    desc = description(entries, figures)
    properties = {
        "og:type": "website",
        "og:site_name": TITLE,
        "og:title": TITLE,
        "og:description": desc,
        "og:url": SITE_URL,
        "og:locale": "ja_JP",
        "og:image": SITE_URL + IMAGE,
        "og:image:secure_url": SITE_URL + IMAGE,
        "og:image:type": "image/png",
        "og:image:width": str(WIDTH),
        "og:image:height": str(HEIGHT),
        "og:image:alt": ALT,
    }
    names = {
        "description": desc,
        "twitter:card": "summary_large_image",
        "twitter:title": TITLE,
        "twitter:description": desc,
        "twitter:image": SITE_URL + IMAGE,
        "twitter:image:alt": ALT,
    }
    tags = [f'<link rel="canonical" href="{SITE_URL}">']
    for attr, values in [("property", properties), ("name", names)]:
        tags += [f'<meta {attr}="{key}" content="{escape(value, quote=True)}">'
                 for key, value in values.items()]
    return "\n".join(tags)

def render(out: Path, diagram: str, entries: int, figures: int):
    template = Path(__file__).with_suffix(".typ")
    # 72 dpi means 1 Typst point = 1 output pixel.
    typst.compile(template.read_bytes(), root=str(out), format="png", ppi=72,
                  output=str(out / IMAGE), sys_inputs={
                      "diagram": "/" + diagram,
                      "entries": str(entries),
                      "figures": str(figures),
                      "states": str(figures * 2),
                  })
    assert_image(out / IMAGE)

def assert_image(path: Path):
    data = path.read_bytes()
    assert data[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", path
    assert unpack(">II", data[16:24]) == (WIDTH, HEIGHT), path
    assert len(data) < 5_000_000, "Social image exceeds 5 MB"
