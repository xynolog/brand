"""Writes every derivative of src/mark.svg and src/palette.toml: the favicons,
the app icons, and the colours as Swift.

Run by generate.sh inside its pinned container, which supplies rsvg-convert.
It owns favicons/, app-icon/ and swift/ whole: each is emptied and written
again, so an output nobody writes any more disappears with them.
"""

import json
import pathlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)

ROOT = pathlib.Path(sys.argv[1])
SOURCE = ROOT / "src" / "mark.svg"
PALETTE = ROOT / "src" / "palette.toml"
FAVICONS = ROOT / "favicons"
APP_ICON = ROOT / "app-icon"
SWIFT = ROOT / "swift"

HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
SWIFT_NAME = re.compile(r"[a-z]+")

# The colours the palette names besides the mark's and the accent, as AppKit states them.
APPKIT_COLOURS = {
    "white": "NSColor.white",
    "black": "NSColor.black",
    "text": "NSColor.labelColor",
    "yellow": "NSColor.systemYellow",
    "orange": "NSColor.systemOrange",
    "red": "NSColor.systemRed",
    "grey": "NSColor.systemGray",
}
# The colours the accent may be: those that are the same in light and dark mode.
FIXED_COLOURS = ("blue", "cyan", "ink", "white", "black")

FAVICON_SIZES = (16, 32, 48, 64, 96, 128)
FAVICON_ICO_SIZES = (16, 32, 48)
APPLE_TOUCH_SIZE = 180
ANDROID_SIZES = (192, 512)
APP_ICON_SIZE = 1024
# Apple's macOS icon grid: the tile is 824 of the 1024 canvas, centred.
APP_TILE_SIZE = 824
APP_ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
# Each ICNS slot and the pixel size of the PNG it holds.
ICNS_SLOTS = (
    ("icp4", 16), ("ic11", 32), ("icp5", 32), ("ic12", 64), ("ic07", 128),
    ("ic13", 256), ("ic08", 256), ("ic14", 512), ("ic09", 512), ("ic10", 1024),
)


def mark():
    tree = ET.parse(SOURCE)
    root = tree.getroot()
    if root.get("viewBox") != "0 0 64 64":
        raise SystemExit(f"{SOURCE}: the viewBox must be 0 0 64 64")
    return root


def tile(root):
    found = root.find(f"{{{SVG}}}rect[@id='tile']")
    if found is None:
        raise SystemExit(f"{SOURCE}: no <rect id=\"tile\">")
    return found


def hex_colour(value, where):
    if value is None or HEX_COLOUR.fullmatch(value) is None:
        raise SystemExit(f"{SOURCE}: {where} must be a #rrggbb colour, not {value!r}")
    return value


def mark_colours(root):
    """The mark's colours: its edge gradient runs from cyan to blue, on an ink tile."""
    gradient = root.find(f".//{{{SVG}}}linearGradient[@id='edge']")
    if gradient is None:
        raise SystemExit(f"{SOURCE}: no <linearGradient id=\"edge\">")
    stops = gradient.findall(f"{{{SVG}}}stop")
    if len(stops) != 2:
        raise SystemExit(f"{SOURCE}: the edge gradient must have exactly two stops, not {len(stops)}")
    cyan, blue = (hex_colour(stop.get("stop-color"), "each edge stop's stop-color") for stop in stops)
    ink = hex_colour(tile(root).get("fill"), "the tile's fill")
    return {"blue": blue, "cyan": cyan, "ink": ink}


def exactly(value, keys, where):
    if not isinstance(value, dict) or set(value) != set(keys):
        found = ", ".join(value) if isinstance(value, dict) else repr(value)
        raise SystemExit(f"{PALETTE}: {where} must have exactly {', '.join(keys)}, not {found}")
    return value


def named(value, allowed, where):
    if value not in allowed:
        raise SystemExit(f"{PALETTE}: {where} must be one of {', '.join(allowed)}, not {value!r}")
    return value


def entries(value, where):
    """A table of named entries: motivations or states, each named in lowercase letters."""
    if not isinstance(value, dict) or not value:
        raise SystemExit(f"{PALETTE}: {where} must be a table with at least one entry")
    for key in value:
        if SWIFT_NAME.fullmatch(key) is None:
            raise SystemExit(f"{PALETTE}: {where} names {key!r}, which must be lowercase letters")
    return value


def palette(of_mark):
    """src/palette.toml, every colour in it one this script can write."""
    with PALETTE.open("rb") as file:
        found = tomllib.load(file)
    exactly(found, ("accent", "on_accent", "motivations", "status"), "the palette")
    every = [*of_mark, "accent", *APPKIT_COLOURS]
    for part in ("accent", "on_accent"):
        for appearance, colour in exactly(found[part], ("light", "dark"), f"[{part}]").items():
            named(colour, FIXED_COLOURS, f"[{part}] {appearance}")
    for motivation, colours in entries(found["motivations"], "[motivations]").items():
        for surface, colour in exactly(colours, ("app", "picture"), f"[motivations.{motivation}]").items():
            named(colour, every, f"[motivations.{motivation}] {surface}")
    for state, colour in entries(found["status"], "[status]").items():
        named(colour, every, f"[status] {state}")
    return found


def write_swift(of_mark, colours, path):
    def appkit(name):
        return f"Brand.{name}" if name in of_mark or name == "accent" else APPKIT_COLOURS[name]

    def by_appearance(part):
        return f"Brand.isDark($0) ? {appkit(colours[part]['dark'])} : {appkit(colours[part]['light'])}"

    lines = [
        "// Written by generate.py from src/mark.svg and src/palette.toml. Edit those and run generate.sh, not this file.",
        "import AppKit",
        "import SwiftUI",
        "",
        "/// Xynolog's colours. The mark's edge gradient runs from cyan to blue, on an ink tile.",
        "public enum Brand {",
    ]
    for name, value in of_mark.items():
        red, green, blue = (f"0x{value[i:i + 2].lower()} / 255" for i in (1, 3, 5))
        lines.append(f"  public static let {name} = NSColor(srgbRed: {red}, green: {green}, blue: {blue}, alpha: 1)")
    lines += [
        "",
        "  /// The app's tint.",
        f"  public static let accent = NSColor(name: \"XynologAccent\") {{ {by_appearance('accent')} }}",
        "  /// Text and glyphs on a fill of the accent.",
        f"  public static let onAccent = NSColor(name: \"XynologOnAccent\") {{ {by_appearance('on_accent')} }}",
        "",
        "  /// An annotation's colour in the app, and on a picture, whose own colours are behind it.",
        "  public struct MotivationColor: Sendable {",
        "    public let app: NSColor",
        "    public let picture: NSColor",
        "  }",
        "",
        "  /// What an annotation is for, by its W3C motivation.",
        "  public enum Motivation {",
    ]
    for motivation, surfaces in colours["motivations"].items():
        lines.append(
            f"    public static let {motivation} = MotivationColor("
            f"app: {appkit(surfaces['app'])}, picture: {appkit(surfaces['picture'])})")
    lines += [
        "  }",
        "",
        "  /// What a state is.",
        "  public enum Status {",
    ]
    for state, colour in colours["status"].items():
        lines.append(f"    public static let {state} = {appkit(colour)}")
    lines += [
        "  }",
        "",
        "  private static func isDark(_ appearance: NSAppearance) -> Bool {",
        "    appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua",
        "  }",
        "}",
        "",
        "/// The accent and the states, for SwiftUI.",
        "extension ShapeStyle where Self == Color {",
        "  public static var accent: Color { Color(nsColor: Brand.accent) }",
        "  public static var onAccent: Color { Color(nsColor: Brand.onAccent) }",
    ]
    for state in colours["status"]:
        lines.append(f"  public static var {state}: Color {{ Color(nsColor: Brand.Status.{state}) }}")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n")


def write_svg(root, path):
    path.write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=False) + b"\n")


def square(root):
    """The mark on a square tile, for platforms that round the corners themselves."""
    copy = ET.fromstring(ET.tostring(root))
    tile(copy).attrib.pop("rx")
    return copy


def app_icon(root):
    """The mark at the size and inset of a desktop application icon."""
    scale = APP_TILE_SIZE / 64
    inset = (APP_ICON_SIZE - APP_TILE_SIZE) / 2
    canvas = ET.Element(f"{{{SVG}}}svg", {
        "viewBox": f"0 0 {APP_ICON_SIZE} {APP_ICON_SIZE}",
        "width": str(APP_ICON_SIZE),
        "height": str(APP_ICON_SIZE),
    })
    canvas.extend(child for child in root if child.tag == f"{{{SVG}}}title")
    group = ET.SubElement(canvas, f"{{{SVG}}}g", {"transform": f"translate({inset:g} {inset:g}) scale({scale:g})"})
    group.extend(child for child in root if child.tag != f"{{{SVG}}}title")
    return canvas


def render(svg_path, size, png_path):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(png_path), str(svg_path)], check=True)


def write_ico(payloads, path):
    header_size = 6 + 16 * len(payloads)
    offset = header_size
    entries = []
    for size, payload in payloads:
        dimension = 0 if size == 256 else size
        entries.append(struct.pack("<BBBBHHII", dimension, dimension, 0, 0, 1, 32, len(payload), offset))
        offset += len(payload)
    path.write_bytes(struct.pack("<HHH", 0, 1, len(payloads)) + b"".join(entries) + b"".join(p for _, p in payloads))


def write_icns(slots, path):
    chunks = b"".join(kind.encode("ascii") + struct.pack(">I", 8 + len(payload)) + payload for kind, payload in slots)
    path.write_bytes(b"icns" + struct.pack(">I", 8 + len(chunks)) + chunks)


def main():
    root = mark()
    of_mark = mark_colours(root)
    colours = palette(of_mark)
    for directory in (FAVICONS, APP_ICON, SWIFT):
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir()

    write_swift(of_mark, colours, SWIFT / "Brand.swift")

    with tempfile.TemporaryDirectory() as scratch:
        scratch = pathlib.Path(scratch)
        rendered = {}

        def png(svg_path, size):
            key = (svg_path, size)
            if key not in rendered:
                out = scratch / f"{svg_path.stem}-{size}.png"
                render(svg_path, size, out)
                rendered[key] = out.read_bytes()
            return rendered[key]

        favicon_svg = FAVICONS / "favicon.svg"
        shutil.copyfile(SOURCE, favicon_svg)
        for size in FAVICON_SIZES:
            (FAVICONS / f"favicon-{size}x{size}.png").write_bytes(png(favicon_svg, size))
        write_ico([(size, png(favicon_svg, size)) for size in FAVICON_ICO_SIZES], FAVICONS / "favicon.ico")

        square_svg = scratch / "square.svg"
        write_svg(square(root), square_svg)
        (FAVICONS / "apple-touch-icon.png").write_bytes(png(square_svg, APPLE_TOUCH_SIZE))

        for size in ANDROID_SIZES:
            (FAVICONS / f"android-chrome-{size}x{size}.png").write_bytes(png(favicon_svg, size))
        manifest = {
            "name": "Xynolog",
            "short_name": "Xynolog",
            "icons": [
                {"src": f"android-chrome-{size}x{size}.png", "sizes": f"{size}x{size}", "type": "image/png"}
                for size in ANDROID_SIZES
            ],
            "theme_color": of_mark["ink"],
            "background_color": of_mark["ink"],
            "display": "standalone",
        }
        (FAVICONS / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")

        app_svg = APP_ICON / "app-icon.svg"
        write_svg(app_icon(mark()), app_svg)
        (APP_ICON / "icon.png").write_bytes(png(app_svg, APP_ICON_SIZE))
        write_ico([(size, png(app_svg, size)) for size in APP_ICO_SIZES], APP_ICON / "icon.ico")
        write_icns([(kind, png(app_svg, size)) for kind, size in ICNS_SLOTS], APP_ICON / "icon.icns")


main()
