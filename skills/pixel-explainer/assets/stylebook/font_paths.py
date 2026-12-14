"""Resolve local typefaces for Pillow and Skia. No fonts are bundled."""

import os
import sys
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _font_files():
    """Index installed filenames once. Windows lookup is case insensitive."""
    home = Path.home()
    if os.name == "nt":
        roots = [
            Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
            Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local")) / "Microsoft/Windows/Fonts",
        ]
    elif sys.platform == "darwin":
        roots = [home / "Library/Fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts")]
    else:
        roots = [
            Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")) / "fonts",
            home / ".fonts",
            Path("/usr/local/share/fonts"),
            Path("/usr/share/fonts"),
        ]
    result = {}
    for root in roots:
        for directory, _, names in os.walk(root):
            for name in names:
                if name.lower().endswith((".ttf", ".ttc", ".otf", ".otc")):
                    path = Path(directory) / name
                    if path.is_file():
                        result.setdefault(name.lower(), str(path))
    return result


_CJK = (
    "NotoSansCJKsc-Regular.otf",
    "NotoSansSC-Regular.ttf",
    "NotoSansCJK-Regular.ttc",
    "NotoSansSC-Regular.otf",
    "NotoSansCJK-VF.ttc",
    "NotoSansSC-VF.ttf",
    "NotoSansSC[wght].ttf",
    "SourceHanSansSC-Regular.otf",
    "SourceHanSansCN-Regular.otf",
    "PingFang.ttc",
    "PingFang SC.ttc",
    "STHeiti Medium.ttc",
    "msyh.ttc",
    "msyhbd.ttc",
    "wqy-zenhei.ttc",
    "wqy-microhei.ttc",
    "DroidSansFallbackFull.ttf",
    "NotoSerifCJK-Regular.ttc",
    "NotoSerifCJK-VF.ttc",
    "simsun.ttc",
)
_SANS = (
    "LiberationSans-Regular.ttf",
    "DejaVuSans.ttf",
    "NotoSans-Regular.ttf",
    "Arial.ttf",
    "Helvetica.ttc",
    "FreeSans.ttf",
)
_BOLD = ("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf", "Arial Bold.ttf")


def _alternatives(stem):
    if stem in {"msyh", "msyhbd", "dengb", "simkai", "simsun", "simhei"}:
        if stem in {"simkai", "simsun"}:
            yield from (
                "Kaiti.ttc",
                "STKaiti.ttf",
                "NotoSerifCJKsc-Regular.otf",
                "NotoSerifCJK-Regular.ttc",
                "Songti.ttc",
            )
        if stem in {"msyhbd", "dengb", "simhei"}:
            yield from (
                "NotoSansCJKsc-Bold.otf",
                "NotoSansSC-Bold.ttf",
                "NotoSansCJK-Bold.ttc",
                "SourceHanSansSC-Bold.otf",
            )
        yield from _CJK
        if os.environ.get("PIXEL_LANG", "zh") != "en":
            return  # Fail explicitly rather than drawing boxes for Chinese captions.
        yield from _BOLD
    elif stem.startswith("georgia"):
        weight = {"georgiab": "Bold", "georgiai": "Italic"}.get(stem, "Regular")
        yield "Georgia " + weight + ".ttf"
        yield "LiberationSerif-" + weight + ".ttf"
        yield "DejaVuSerif" + ("" if weight == "Regular" else "-" + weight) + ".ttf"
        yield "Times.ttc"
    elif stem.startswith("consola"):
        yield from ("LiberationMono-Bold.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc")
    elif stem in {"arialbd", "arialbi", "comicbd", "impact"}:
        if stem == "impact":
            yield from ("DejaVuSansCondensed-Bold.ttf", "Arial Narrow Bold.ttf")
        if stem == "arialbi":
            yield from ("Arial Bold Italic.ttf", "LiberationSans-BoldItalic.ttf")
        yield from _BOLD
    yield from _SANS
    yield from _CJK


@lru_cache(maxsize=128)
def font_path(name):
    """Prefer the requested face, then PIXEL_FONT, then an installed alternative.

    Set PIXEL_FONT to an existing TTF, TTC or OTF file before starting Python.
    Pass the explicit file path as name to override a site's default font.
    """
    requested = Path(name).expanduser()
    if requested.is_file():
        return str(requested.resolve())
    files = _font_files()
    match = files.get(requested.name.lower())
    if match:
        return match
    custom = os.environ.get("PIXEL_FONT")
    if custom:
        path = Path(custom).expanduser()
        if path.is_file():
            return str(path.resolve())
        if custom.lower() in files:
            return files[custom.lower()]
        raise FileNotFoundError(f"PIXEL_FONT does not point to an installed font: {custom}")
    for candidate in _alternatives(requested.stem.lower()):
        if candidate.lower() in files:
            return files[candidate.lower()]
    raise FileNotFoundError(
        f"No local font for {name}. Install Noto Sans CJK or set PIXEL_FONT to a CJK font file."
    )
