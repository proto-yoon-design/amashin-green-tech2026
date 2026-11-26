"""Builds the exhibitor logos and the logo grid in index.html from tools/exhibitors.json.

exhibitors.json lists every exhibitor in display order (掲載順). For each one with a
logo, the source file in "from 出展企業/<folder>/" is rendered (SVG via headless Chrome, AI(PDF) / PNG / JPG,
or an image pasted into the entry sheet with "xlsx:<media name>"), trimmed and saved to
assets/exhibitors/<slug>.png. The grid between the EXHIBITORS markers in index.html is
then rewritten. Exhibitors without a logo yet become empty cards.

    python3 -m venv .venv && .venv/bin/pip install pymupdf numpy
    .venv/bin/python tools/build-exhibitors.py
"""

import html
import json
import re
import subprocess
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT.parent / "from 出展企業"  # merged: every delivery (incl. "from 出展企業 3", 2026-11-26)
OUT = ROOT / "assets" / "exhibitors"
DATA = json.loads((ROOT / "tools" / "exhibitors.json").read_text(encoding="utf-8"))
MAX_W, MAX_H = 600, 300  # ~3x the logo area in a 212px card
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
START, END = "<!-- EXHIBITORS:START -->", "<!-- EXHIBITORS:END -->"


def find_folder(name: str) -> Path:
    want = unicodedata.normalize("NFC", name)
    for p in SOURCE.iterdir():
        if unicodedata.normalize("NFC", p.name) == want:
            return p
    raise FileNotFoundError(name)


def find_file(folder: Path, name: str) -> Path:
    want = unicodedata.normalize("NFC", name)
    for p in folder.iterdir():
        if unicodedata.normalize("NFC", p.name) == want:
            return p
    raise FileNotFoundError(f"{folder.name}/{name}")


def load(folder: Path, logo: str) -> fitz.Pixmap:
    if logo.startswith("xlsx:"):
        sheet = next(p for p in folder.iterdir() if p.suffix == ".xlsx")
        data = zipfile.ZipFile(sheet).read(f"xl/media/{logo[5:]}")
        return fitz.Pixmap(data)
    path = find_file(folder, logo)
    if path.suffix.lower() == ".svg":
        return render_svg(path)
    if path.suffix.lower() in (".ai", ".pdf"):
        doc = fitz.open(str(path), filetype="pdf")
        page = doc[0]
        zoom = min(2400 / page.rect.width, 2400 / page.rect.height)
        return page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=True)
    return fitz.Pixmap(str(path))


def render_svg(path: Path) -> fitz.Pixmap:
    """MuPDF drops CSS-styled fills in many exported SVGs, so render them with headless Chrome."""
    svg = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'viewBox="[^"]*?([\d.]+)[ ,]+([\d.]+)"', svg)
    w, h = (float(m.group(1)), float(m.group(2))) if m else (1000.0, 500.0)
    k = min(2400 / w, 2400 / h)
    W, H = round(w * k), round(h * k)
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "svg.html"
        page.write_text(f'<!doctype html><body style="margin:0;background:transparent"><img src="{path.as_uri()}" width="{W}" height="{H}" style="display:block">', encoding="utf-8")
        shot = Path(tmp) / "svg.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--default-background-color=00000000", "--force-device-scale-factor=1", f"--window-size={W},{H}",
                        f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True)
        return fitz.Pixmap(str(shot))


def trim(pix: fitz.Pixmap) -> fitz.Pixmap:
    if pix.colorspace and pix.colorspace.n != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    rgb = a[:, :, :3].astype(int)
    ink = rgb.min(axis=2) < 240  # not (near) white
    if pix.alpha:
        ink &= a[:, :, 3] > 16
    # Ignore stray specks: a row/column needs a few ink pixels to count.
    rows = np.nonzero(ink.sum(axis=1) >= 3)[0]
    cols = np.nonzero(ink.sum(axis=0) >= 3)[0]
    if not len(rows) or not len(cols):
        return pix
    ys, xs = rows, cols
    pad = 2
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, pix.width)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, pix.height)
    out = fitz.Pixmap(pix.colorspace, fitz.IRect(x0, y0, x1, y1), pix.alpha)
    out.copy(pix, fitz.IRect(x0, y0, x1, y1))
    out.set_origin(0, 0)
    return out


def fit(pix: fitz.Pixmap) -> fitz.Pixmap:
    k = min(MAX_W / pix.width, MAX_H / pix.height, 1)
    if k < 1:
        pix = fitz.Pixmap(pix, max(1, round(pix.width * k)), max(1, round(pix.height * k)))
    return pix


def shrink(pix: fitz.Pixmap, scale: float) -> fitz.Pixmap:
    """Pads the logo with transparent margins so it shows at `scale` of its usual size in the 80% logo box."""
    if pix.colorspace and pix.colorspace.n != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    if not pix.alpha:
        pix = fitz.Pixmap(pix, 1)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 4)
    W, H = round(pix.width / scale), round(pix.height / scale)
    out = np.zeros((H, W, 4), dtype=np.uint8)
    x, y = (W - pix.width) // 2, (H - pix.height) // 2
    out[y:y + pix.height, x:x + pix.width] = a
    return fitz.Pixmap(fitz.csRGB, W, H, out.tobytes(), 1)


def card(e: dict) -> str:
    if not e["logo"] and not e["name"]:
        return f'              <li class="exhibitor-card is-empty" aria-hidden="true"></li><!-- {e["order"]}: {e["tableName"]} -->'
    attr = lambda s: html.escape(s, quote=True).replace("\n", "&#10;")
    # Exhibitors with details but no logo yet show their name as text.
    inner = (f'<img src="assets/exhibitors/{e["slug"]}.png" alt="{attr(e["name"])}" loading="lazy">' if e["logo"]
             else f'<span class="exhibitor-card-name">{html.escape(e["name"])}</span>')
    return (
        f'              <li><button class="exhibitor-card" type="button"'
        f' data-exhibitor-name="{attr(e["name"])}" data-exhibitor-description="{attr(e["pr"])}" data-exhibitor-url="{attr(e["url"])}">'
        f'{inner}</button></li>'
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for e in DATA:
        if not e["logo"] or ((OUT / f'{e["slug"]}.png').exists() and not e.get("rebuild")):
            continue  # already built; set "rebuild": true to regenerate
        pix = fit(trim(load(find_folder(e["folder"]), e["logo"])))
        if e.get("scale", 1) < 1:  # optional per-logo size tweak, e.g. "scale": 0.9
            pix = shrink(pix, e["scale"])
        pix.save(OUT / f'{e["slug"]}.png')
        print(f'{e["order"]:>2} {e["slug"]:<16} {pix.width}x{pix.height}')

    index = ROOT / "index.html"
    page = index.read_text(encoding="utf-8")
    a, b = page.index(START) + len(START), page.index(END)
    grid = "\n" + "\n".join(card(e) for e in DATA) + "\n              "
    index.write_text(page[:a] + grid + page[b:], encoding="utf-8")
    print(f"index.html: {sum(1 for e in DATA if e['logo'])} logos, {sum(1 for e in DATA if e['name'] and not e['logo'])} name-only, {len(DATA)} cards")


if __name__ == "__main__":
    main()
