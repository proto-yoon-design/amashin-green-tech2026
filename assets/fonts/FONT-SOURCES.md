# Webfonts

Only the main hero uses bundled webfonts (the XD fonts); the rest of the page uses
the device's Japanese fonts ("Noto Sans JP", Hiragino, Yu Gothic, Meiryo). The
copyright line and the agenda times use small Roboto subsets. All are licensed under the SIL Open Font
License 1.1; the license texts are in this directory.

| Webfont | Source/version | Included characters |
| --- | --- | --- |
| `hero-noto-500.woff2`, `hero-noto-600.woff2` | Noto Sans JP 2.004 variable font, instanced at 500 / 600 | Characters inside the hero section of `index.html` |
| `hero-montserrat-500.woff2` | Montserrat 9.000 Medium | Printable ASCII |
| `agenda-roboto-700.woff2` | Roboto 3.015 variable font, instanced at Bold (700) | Digits, `:`, `-` and space (agenda times) |
| `roboto-regular-copyright.woff2` | Roboto 3.015 Regular | `Copyright(c) AMAGASAKI SHINKIN BANK All Rights Reserved.` |

`tools/build-fonts.py` builds the hero files from the official sources (cached in
`~/.cache/amashin-fonts`). **Re-run it after changing hero copy**, otherwise new
characters fall back to the device font.

Official source files:

- [Noto Sans JP variable](https://github.com/google/fonts/blob/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf) / [license](https://github.com/google/fonts/blob/main/ofl/notosansjp/OFL.txt)
- [Montserrat Medium](https://github.com/JulietaUla/Montserrat/blob/master/fonts/ttf/Montserrat-Medium.ttf) / [license](https://github.com/JulietaUla/Montserrat/blob/master/OFL.txt)
- [Roboto variable](https://github.com/google/fonts/blob/main/ofl/roboto/Roboto%5Bwdth,wght%5D.ttf) / [license](https://github.com/google/fonts/blob/main/ofl/roboto/OFL.txt)

Noto Sans JP is the Google Fonts distribution of the same design as Noto Sans
CJK JP (both version 2.004). The XD matching notes below were made against
Noto Sans CJK JP; the glyph shapes are the same design.

## Matching the XD title

The XD title was converted to outlines, so it contains no original font-family
metadata. These fonts were identified by comparing the source glyph geometry
with the extracted SVG paths:

- The four Japanese title characters match Noto Sans CJK JP Medium geometry
  within about 0.001% in width-to-height ratio. Their implied size in the
  520.019 × 347.499 SVG coordinate system is approximately 83.0525 px.
- The English letters and numerals match Montserrat Medium geometry within
  about 0.0015% in width-to-height ratio. Their implied size is approximately
  91.3548 px.
- The tagline closely matches Noto Sans CJK JP Bold at approximately
  26.836 px. Some Kanji have small differences, consistent with a font version
  difference or previous outline adjustment. An exact original version cannot
  be verified from the outlined document.
- The original has individually adjusted letter placement. Font matching alone
  does not reproduce these custom spaces; the page applies layout adjustments.

The Japanese files deliberately contain only the hero's characters. If that
copy changes, regenerate the subset with all new characters, or replace it with
a fuller font file before publishing.
