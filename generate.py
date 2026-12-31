"""Writes the favicons and GitHub avatar from the mark.

Run by generate.sh inside its pinned container, which supplies rsvg-convert.
It owns favicons/ whole: it is emptied and written again, so an output nobody
writes any more disappears with it.
"""

import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)

ROOT = pathlib.Path(sys.argv[1])
SOURCE = ROOT / "src" / "mark.svg"
FAVICONS = ROOT / "favicons"
AVATAR = ROOT / "avatar" / "avatar.png"

HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")

FAVICON_SIZES = (16, 32, 48, 64, 96, 128)
FAVICON_ICO_SIZES = (16, 32, 48)
APPLE_TOUCH_SIZE = 180
AVATAR_SIZE = 1024
ANDROID_SIZES = (192, 512)


def mark():
    root = ET.parse(SOURCE).getroot()
    if root.get("viewBox") != "0 0 64 64":
        raise SystemExit(f"{SOURCE}: the viewBox must be 0 0 64 64")
    return root


def tile(root):
    found = root.find(f"{{{SVG}}}rect[@id='tile']")
    if found is None:
        raise SystemExit(f"{SOURCE}: no <rect id=\"tile\">")
    return found


def tile_colour(root):
    fill = tile(root).get("fill")
    if fill is None or HEX_COLOUR.fullmatch(fill) is None:
        raise SystemExit(f"{SOURCE}: the tile's fill must be a #rrggbb colour, not {fill!r}")
    return fill


def write_square(root, path):
    """The mark on a square tile, for platforms that round the corners themselves."""
    tile(root).attrib.pop("rx")
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=False) + b"\n")


def render(svg_path, size, png_path):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(png_path), str(svg_path)], check=True)


def write_ico(payloads, path):
    header_size = 6 + 16 * len(payloads)
    offset = header_size
    entries = []
    for size, payload in payloads:
        entries.append(struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(payload), offset))
        offset += len(payload)
    path.write_bytes(struct.pack("<HHH", 0, 1, len(payloads)) + b"".join(entries) + b"".join(p for _, p in payloads))


def main():
    ink = tile_colour(mark())
    shutil.rmtree(FAVICONS, ignore_errors=True)
    FAVICONS.mkdir()

    svg = FAVICONS / "favicon.svg"
    shutil.copyfile(SOURCE, svg)
    for size in FAVICON_SIZES:
        render(svg, size, FAVICONS / f"favicon-{size}x{size}.png")
    write_ico(
        [(size, (FAVICONS / f"favicon-{size}x{size}.png").read_bytes()) for size in FAVICON_ICO_SIZES],
        FAVICONS / "favicon.ico")

    with tempfile.TemporaryDirectory() as scratch:
        square = pathlib.Path(scratch, "square.svg")
        write_square(mark(), square)
        render(square, APPLE_TOUCH_SIZE, FAVICONS / "apple-touch-icon.png")
        AVATAR.parent.mkdir(exist_ok=True)
        render(square, AVATAR_SIZE, AVATAR)

    for size in ANDROID_SIZES:
        render(svg, size, FAVICONS / f"android-chrome-{size}x{size}.png")
    manifest = {
        "name": "Xynolog",
        "short_name": "Xynolog",
        "icons": [
            {"src": f"android-chrome-{size}x{size}.png", "sizes": f"{size}x{size}", "type": "image/png"}
            for size in ANDROID_SIZES
        ],
        "theme_color": ink,
        "background_color": ink,
        "display": "standalone",
    }
    (FAVICONS / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")


main()
