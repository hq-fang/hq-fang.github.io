#!/usr/bin/env python3
"""Rebuild the icon fonts the site serves so they hold only the icons the site uses.

The complete fonts live in _icon-fonts/ (not served). The icons in use are listed in
_sass/_site-icons.scss, which also decides which icons get a CSS rule. This script reads
that list and writes:

    assets/webfonts/fa-solid-900.woff2 / .ttf     Font Awesome 6 Free (solid)
    assets/webfonts/fa-brands-400.woff2 / .ttf    Font Awesome 6 Brands
    assets/fonts/academicons.woff2 / .woff / .ttf Academicons

Glyph outlines and font metrics are copied unchanged. The fonts' plain letters and digits
and any other characters that share an icon's glyph are kept too, because Linux uses them
when it places small glyphs on the pixel grid. With those, every icon renders exactly as it
did from the complete font (checked pixel by pixel in Chromium and Firefox).

Needs fontTools and brotli:  pip install fonttools brotli
Usage:  python3 scripts/subset_icon_fonts.py [--check-site _site]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "_icon-fonts"
ICON_LIST = ROOT / "_sass" / "_site-icons.scss"
FA_VARIABLES = ROOT / "_sass" / "vendor" / "font-awesome" / "_variables.scss"


def scss_list(text: str, name: str) -> list[str]:
    body = re.search(r"\$" + re.escape(name) + r":\s*\((.*?)\);", text, re.S)
    if not body:
        sys.exit(f"{ICON_LIST}: no ${name} list")
    without_comments = re.sub(r"/\*.*?\*/", "", body.group(1), flags=re.S)
    return [item.strip() for item in without_comments.split(",") if item.strip()]


def scss_map_keys(text: str, name: str) -> set[str]:
    body = re.search(r"\$" + re.escape(name) + r":\s*\((.*?)\n\);", text, re.S)
    if not body:
        sys.exit(f"{FA_VARIABLES}: no ${name} map")
    return set(re.findall(r'"([^"]+)":', body.group(1)))


def write_subset(source: Path, codepoints: list[int], targets: list[tuple[Path, str | None]]) -> None:
    cmap = TTFont(source).getBestCmap()
    missing = [f"U+{cp:04X}" for cp in codepoints if cp not in cmap]
    if missing:
        sys.exit(f"{source.name} has no glyph for {', '.join(missing)}")
    icons = len(codepoints)
    # Two things besides the outline decide how a small icon lands on the pixel grid on
    # Linux (FreeType's auto-hinter), so both are kept:
    #  - every other character that maps to the same glyph. The quote icon, for one, is also
    #    the font's U+201D; with that mapping the hinter treats the glyph as Latin text, and
    #    without it the icon came out a pixel narrower at 10px.
    #  - the font's plain letters and digits, from which the hinter measures its Latin zones.
    glyphs = {cmap[cp] for cp in codepoints}
    codepoints = sorted(set(codepoints) | {cp for cp, glyph in cmap.items() if glyph in glyphs} | {cp for cp in cmap if 0x20 <= cp <= 0x7E})
    for target, flavor in targets:
        options = subset.Options()
        options.flavor = flavor
        options.layout_features = ["*"]
        options.name_IDs = ["*"]
        options.name_languages = ["*"]
        options.notdef_outline = True
        options.glyph_names = True
        options.hinting = True
        font = subset.load_font(str(source), options)
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=codepoints)
        subsetter.subset(font)
        target.parent.mkdir(parents=True, exist_ok=True)
        subset.save_font(font, str(target), options)
        print(f"  {target.relative_to(ROOT)}  {target.stat().st_size:,} bytes  ({icons} icons, {len(codepoints) - icons} more characters kept so they render the same)")


def main() -> None:
    icon_text = ICON_LIST.read_text(encoding="utf-8")
    fa_names = scss_list(icon_text, "site-icons")
    academicon_names = scss_list(icon_text, "site-academicons")

    variables = FA_VARIABLES.read_text(encoding="utf-8")
    codes = {name: int(code, 16) for name, code in re.findall(r"^\$fa-var-([a-z0-9-]+):\s*\\([0-9a-f]+);", variables, re.M)}
    solid_names = scss_map_keys(variables, "fa-icons")
    brand_names = scss_map_keys(variables, "fa-brand-icons")

    solid, brands = [], []
    for name in fa_names:
        if name in brand_names:
            brands.append(codes[name])
        elif name in solid_names:
            solid.append(codes[name])
        else:
            sys.exit(f"{ICON_LIST.name}: '{name}' is not a Font Awesome 6 Free icon name")

    academicon_css = (FULL / "academicons.css").read_text(encoding="utf-8")
    academicon_codes = {name: int(code, 16) for name, code in re.findall(r'\.ai-([a-z0-9-]+):before\s*\{\s*content:\s*"\\([0-9a-f]+)";', academicon_css)}
    academicons = []
    for name in academicon_names:
        if name not in academicon_codes:
            sys.exit(f"{ICON_LIST.name}: '{name}' is not an Academicons icon name")
        academicons.append(academicon_codes[name])

    webfonts, fonts = ROOT / "assets" / "webfonts", ROOT / "assets" / "fonts"
    print("Font Awesome solid:")
    write_subset(FULL / "fa-solid-900.ttf", sorted(set(solid)), [(webfonts / "fa-solid-900.woff2", "woff2"), (webfonts / "fa-solid-900.ttf", None)])
    print("Font Awesome brands:")
    write_subset(FULL / "fa-brands-400.ttf", sorted(set(brands)), [(webfonts / "fa-brands-400.woff2", "woff2"), (webfonts / "fa-brands-400.ttf", None)])
    print("Academicons:")
    write_subset(FULL / "academicons.ttf", sorted(set(academicons)), [(fonts / "academicons.woff2", "woff2"), (fonts / "academicons.woff", "woff"), (fonts / "academicons.ttf", None)])

    if "--check-site" in sys.argv:
        site = Path(sys.argv[sys.argv.index("--check-site") + 1])
        known = set(fa_names) | {"solid", "brands", "regular", "fw", "spin", "lg"}
        unknown: dict[str, set[str]] = {}
        for page in site.rglob("*.html"):
            for classes in re.findall(r'<i\b[^>]*class="([^"]+)"', page.read_text(encoding="utf-8", errors="replace")):
                for item in classes.split():
                    if item.startswith("fa-") and item[3:] not in known:
                        unknown.setdefault(item, set()).add(page.relative_to(site).as_posix())
                    if item.startswith("ai-") and item[3:] not in set(academicon_names) | {"fw"}:
                        unknown.setdefault(item, set()).add(page.relative_to(site).as_posix())
        if unknown:
            for item, pages in sorted(unknown.items()):
                print(f"NOT IN THE ICON LIST: {item} (used in {', '.join(sorted(pages))})")
            sys.exit(1)
        print(f"every icon used in {site} is in the list")


if __name__ == "__main__":
    main()
