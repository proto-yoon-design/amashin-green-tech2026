"""Builds the hero's subset webfonts into assets/fonts/.

Only the main hero (title, tagline, date and venue) uses bundled webfonts, matching
the XD: Noto Sans JP (Medium for あましん / date / venue, SemiBold for the tagline) and
Montserrat Medium for Latin and numbers. The rest of the page uses the device's
Japanese fonts. The agenda times also get a tiny Roboto Bold subset (digits, ":", "-").
The Noto files only contain characters found inside the hero section of index.html,
so re-run this after changing hero copy:

    python3 -m venv .venv && .venv/bin/pip install fonttools brotli
    .venv/bin/python tools/build-fonts.py

Source fonts are downloaded from the authors' repositories into ~/.cache/amashin-fonts.
"""

from pathlib import Path
from urllib.request import urlretrieve
import re

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"
CACHE = Path.home() / ".cache" / "amashin-fonts"

SOURCES = {
    "NotoSansJP[wght].ttf": "https://github.com/google/fonts/raw/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf",
    "Montserrat-Medium.ttf": "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-Medium.ttf",
    "Roboto[wdth,wght].ttf": "https://github.com/google/fonts/raw/main/ofl/roboto/Roboto%5Bwdth,wght%5D.ttf",
}

ASCII = "".join(chr(c) for c in range(0x20, 0x7F))


def source(name: str) -> Path:
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {name}…")
        urlretrieve(SOURCES[name], path)
    return path


def hero_characters() -> str:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    start = html.index('<section class="hero"')
    hero = html[start:html.index("</section>", start)]
    text = re.sub(r"<[^>]+>", "", hero)
    text = re.sub(r"&[a-z]+;", "", text)
    return "".join(sorted(set(text + " ") - set("\n\r\t")))


def write_subset(font: TTFont, text: str, out_name: str) -> None:
    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    options.flavor = "woff2"
    subsetter = subset.Subsetter(options)
    subsetter.populate(text=text)
    subsetter.subset(font)
    font.flavor = "woff2"
    font.save(OUT / out_name)
    print(f"  {out_name}: {(OUT / out_name).stat().st_size // 1024}KB")


def main() -> None:
    text = hero_characters()
    print(f"{len(text)} hero characters")
    for weight in (500, 600):
        font = instancer.instantiateVariableFont(
            TTFont(source("NotoSansJP[wght].ttf")), {"wght": weight}, updateFontNames=True
        )
        write_subset(font, text, f"hero-noto-{weight}.woff2")
    write_subset(TTFont(source("Montserrat-Medium.ttf")), ASCII, "hero-montserrat-500.woff2")

    # Agenda times (e.g. 14:00-14:10) in Roboto Bold, as in the XD.
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    times = "".join(re.findall(r'<p class="agenda-time">([^<]*)</p>', html))
    roboto = instancer.instantiateVariableFont(
        TTFont(source("Roboto[wdth,wght].ttf")), {"wght": 700, "wdth": 100}, updateFontNames=True
    )
    write_subset(roboto, "".join(sorted(set(times + "0123456789:- "))), "agenda-roboto-700.woff2")


if __name__ == "__main__":
    main()
