"""Writes every derivative of src/: the favicons, the app icons, the colours
and the menu bar's mark as Swift, and each desktop app's installer background.

Run by generate.sh inside its pinned container, which supplies rsvg-convert,
and fontconfig seeing fonts/ and nothing else. It owns favicons/, app-icon/,
swift/ and installer-background/ whole: each is emptied and written again, so
an output nobody writes any more disappears with them.
"""

import json
import pathlib
import re
import shutil
import string
import struct
import subprocess
import sys
import tempfile
import tomllib
import xml.etree.ElementTree as ET
import zlib
from xml.sax.saxutils import escape

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)

ROOT = pathlib.Path(sys.argv[1])
SOURCE = ROOT / "src" / "mark.svg"
PALETTE = ROOT / "src" / "palette.toml"
INSTALLER = ROOT / "src" / "installer-background.svg"
APPS = ROOT / "src" / "apps.toml"
FONTS = ROOT / "fonts"
FAVICONS = ROOT / "favicons"
APP_ICON = ROOT / "app-icon"
SWIFT = ROOT / "swift"
INSTALLER_BACKGROUND = ROOT / "installer-background"

HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
LOWERCASE_NAME = re.compile(r"[a-z]+")
PATH_TOKEN = re.compile(r"[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)")

# What each element of the mark's drawing may say: a line drawn with round ends and corners, so
# that it reaches half its width past its points and no further, or a filled circle.
LINE_ATTRIBUTES = {"d", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"}
CIRCLE_ATTRIBUTES = {"cx", "cy", "r", "fill"}

# The colours the palette names besides the mark's, as AppKit states them.
APPKIT_COLOURS = {
    "white": "NSColor.white",
    "black": "NSColor.black",
    "text": "NSColor.labelColor",
    "yellow": "NSColor.systemYellow",
    "orange": "NSColor.systemOrange",
    "red": "NSColor.systemRed",
    "grey": "NSColor.systemGray",
}
# The colours a theme may name: those that are the same in light and dark mode.
FIXED_COLOURS = ("blue", "cyan", "ink", "white", "black")
# What a theme colours, for each appearance it has; the parts that may be left to the platform.
THEME_PARTS = ("background", "sidebar", "text", "accent", "on_accent")
SURFACES = ("background", "sidebar", "text")
APPEARANCES = ("light", "dark")

FAVICON_SIZES = (16, 32, 48, 64, 96, 128)
FAVICON_ICO_SIZES = (16, 32, 48)
APPLE_TOUCH_SIZE = 180
ANDROID_SIZES = (192, 512)
APP_ICON_SIZE = 1024
# Apple's macOS icon grid: the tile is 824 of the 1024 canvas, centred.
APP_TILE_SIZE = 824
APP_ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)
# Each ICNS slot and the pixel size of its image, in the encoding Apple's iconutil gives it: ARGB
# (icns_argb) for 16 and 32 px at 1x, and a PNG for every other. macOS can draw a PNG of either of those
# two, in icp4 or icp5, as noise.
ICNS_ARGB_SLOTS = (("ic04", 16), ("ic05", 32))
ICNS_PNG_SLOTS = (
    ("ic11", 32), ("ic12", 64), ("ic07", 128), ("ic13", 256), ("ic08", 256),
    ("ic14", 512), ("ic09", 512), ("ic10", 1024),
)
# The colour types cairo writes a PNG in, RGB and RGBA, and each one's bytes to the pixel.
PNG_PIXEL_BYTES = {2: 3, 6: 4}

# White and black as SVG states them: with the mark's colours, those the installer background names.
SVG_COLOURS = {"white": "#ffffff", "black": "#000000"}
# Each weight a text may ask for, and the name a font gives its instance of that weight.
WEIGHT_STYLES = {
    "100": "Thin", "200": "ExtraLight", "300": "Light", "400": "Regular", "500": "Medium",
    "600": "SemiBold", "700": "Bold", "800": "ExtraBold", "900": "Black",
}
# The installer background's scales: 1x, at 72 pixels to the inch, and 2x, at 144, for a Retina screen.
INSTALLER_SCALES = (1, 2)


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
        if LOWERCASE_NAME.fullmatch(key) is None:
            raise SystemExit(f"{PALETTE}: {where} names {key!r}, which must be lowercase letters")
    return value


def themes(found):
    """The themes: each titled, with a light scheme, a dark one or both, each colouring every part
    with a fixed colour, its own #rrggbb, or, for a surface left to the platform in every
    appearance, platform; and naming a source, where its values come from, only when it writes
    values of its own."""
    for name, theme in entries(found, "[themes]").items():
        where = f"[themes.{name}]"
        appearances = [appearance for appearance in APPEARANCES if appearance in theme]
        if not appearances or set(theme) - {"title", "source", *APPEARANCES} or not isinstance(theme.get("title"), str):
            raise SystemExit(f"{PALETTE}: {where} must have a title, a light or dark scheme or both, and a source only")
        writes_values = False
        for appearance in appearances:
            for part, colour in exactly(theme[appearance], THEME_PARTS, f"{where}.{appearance}").items():
                if isinstance(colour, str) and HEX_COLOUR.fullmatch(colour):
                    writes_values = True
                else:
                    allowed = ("platform", *FIXED_COLOURS) if part in SURFACES else FIXED_COLOURS
                    named(colour, allowed, f"{where}.{appearance} {part}")
        for part in SURFACES:
            if len({theme[appearance][part] == "platform" for appearance in appearances}) > 1:
                raise SystemExit(f"{PALETTE}: {where} leaves {part} to the platform in every appearance or in none")
        if "source" in theme and not writes_values:
            raise SystemExit(f"{PALETTE}: {where} names a source but writes no #rrggbb colours of its own")
    return found


def palette(of_mark):
    """src/palette.toml, every colour in it one this script can write."""
    with PALETTE.open("rb") as file:
        found = tomllib.load(file)
    exactly(found, ("motivations", "status", "themes"), "the palette")
    every = [*of_mark, *APPKIT_COLOURS]
    themes(found["themes"])
    for motivation, colours in entries(found["motivations"], "[motivations]").items():
        for surface, colour in exactly(colours, ("app", "picture"), f"[motivations.{motivation}]").items():
            named(colour, every, f"[motivations.{motivation}] {surface}")
    for state, colour in entries(found["status"], "[status]").items():
        named(colour, every, f"[status] {state}")
    return found


def srgb(value):
    red, green, blue = (f"0x{value[i:i + 2].lower()} / 255" for i in (1, 3, 5))
    return f"NSColor(srgbRed: {red}, green: {green}, blue: {blue}, alpha: 1)"


def write_swift(of_mark, colours, path):
    def appkit(name):
        return f"Brand.{name}" if name in of_mark else APPKIT_COLOURS[name]

    def theme_colour(value):
        return srgb(value) if HEX_COLOUR.fullmatch(value) else appkit(value)

    def theme_part(theme, part):
        """A part's colour, the one its appearances share, or the one the appearance shown asks for."""
        shown = [theme_colour(theme[appearance][part]) for appearance in APPEARANCES if appearance in theme]
        if len(set(shown)) == 1:
            return shown[0]
        light, dark = shown
        return f"NSColor(name: nil) {{ Brand.isDark($0) ? {dark} : {light} }}"

    def paint(theme, part):
        first = next(appearance for appearance in APPEARANCES if appearance in theme)
        return ".platform" if theme[first][part] == "platform" else f".colour({theme_part(theme, part)})"

    def appearances(theme):
        has = tuple(appearance for appearance in APPEARANCES if appearance in theme)
        return {("light", "dark"): ".lightAndDark", ("light",): ".lightOnly", ("dark",): ".darkOnly"}[has]

    def case(name):
        return f"`{name}`" if name == "default" else name

    lines = [
        "// Written by generate.py from src/mark.svg and src/palette.toml. Edit those and run generate.sh, not this file.",
        "import AppKit",
        "import SwiftUI",
        "",
        "/// Xynolog's colours. The mark's edge gradient runs from cyan to blue, on an ink tile.",
        "public enum Brand {",
    ]
    for name, value in of_mark.items():
        lines.append(f"  public static let {name} = {srgb(value)}")
    lines += [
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
        "  /// A colour scheme a window can take: the window's background, the sidebar's, and the text,",
        "  /// each the platform's own or the scheme's; the accent, which is the tint and what succeeds;",
        "  /// and text and glyphs on a fill of the accent. A theme is its name.",
        "  public struct Theme: Equatable, Sendable {",
        "    public let name: ThemeName",
        "    public let title: String",
        "    public let appearances: Appearances",
        "    public let background: Paint",
        "    public let sidebar: Paint",
        "    public let text: Paint",
        "    public let accent: NSColor",
        "    public let onAccent: NSColor",
        "",
        "    public static func == (lhs: Theme, rhs: Theme) -> Bool { lhs.name == rhs.name }",
        "  }",
        "",
        "  /// The appearances a theme is made for: both, or the only one, which its windows take.",
        "  public enum Appearances: Sendable {",
        "    case lightAndDark, lightOnly, darkOnly",
        "  }",
        "",
        "  /// A part of a window a theme colours, or leaves to the platform.",
        "  public enum Paint: Sendable {",
        "    case platform",
        "    case colour(NSColor)",
        "  }",
        "",
        "  /// The themes, in the order they are offered.",
        "  public enum ThemeName: String, CaseIterable, Codable, Sendable {",
        f"    case {', '.join(case(name) for name in colours['themes'])}",
        "",
        "    public var theme: Theme {",
        "      switch self {",
    ]
    for name in colours["themes"]:
        lines.append(f"      case .{name}: Themes.{case(name)}")
    lines += [
        "      }",
        "    }",
        "  }",
        "",
        "  private enum Themes {",
    ]
    for name, theme in colours["themes"].items():
        lines += [
            f"    static let {case(name)} = Theme(",
            f"      name: .{name}, title: {json.dumps(theme['title'])}, appearances: {appearances(theme)},",
            f"      background: {paint(theme, 'background')},",
            f"      sidebar: {paint(theme, 'sidebar')},",
            f"      text: {paint(theme, 'text')},",
            f"      accent: {theme_part(theme, 'accent')},",
            f"      onAccent: {theme_part(theme, 'on_accent')})",
        ]
    lines += [
        "  }",
        "",
        "  private static func isDark(_ appearance: NSAppearance) -> Bool {",
        "    appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua",
        "  }",
        "}",
        "",
        "/// A theme's accent, and what shows on a fill of it, for SwiftUI.",
        "extension Brand.Theme {",
        "  public var accentColor: Color { Color(nsColor: accent) }",
        "  public var onAccentColor: Color { Color(nsColor: onAccent) }",
        "}",
        "",
        "/// The states, for SwiftUI. What succeeds is in a theme's accent.",
        "extension ShapeStyle where Self == Color {",
    ]
    for state in colours["status"]:
        lines.append(f"  public static var {state}: Color {{ Color(nsColor: Brand.Status.{state}) }}")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n")


def number(value, where):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise SystemExit(f"{SOURCE}: {where} must be a number, not {value!r}") from None


def strokes(d):
    """A line's d as its strokes, each the points it runs through. It may use M, L, H and V."""
    tokens = PATH_TOKEN.findall(d)
    if "".join(tokens) != re.sub(r"[\s,]+", "", d):
        raise SystemExit(f"{SOURCE}: a <path> d of {d!r} has something other than commands and numbers")
    found, command, point = [], None, None
    tokens.reverse()

    def coordinate():
        if not tokens or tokens[-1].isalpha():
            raise SystemExit(f"{SOURCE}: a <path> d of {d!r} ends its {command} early")
        return float(tokens.pop())

    while tokens:
        if tokens[-1].isalpha():
            command = tokens.pop()
            if command not in "MLHV":
                raise SystemExit(f"{SOURCE}: a <path> d may use M, L, H and V only, not {command}")
        elif command is None:
            raise SystemExit(f"{SOURCE}: a <path> d of {d!r} starts with a number")
        if command == "M":
            point = (coordinate(), coordinate())
            found.append([point])
            command = "L"
            continue
        if point is None:
            raise SystemExit(f"{SOURCE}: a <path> d of {d!r} draws before its first M")
        if command == "L":
            point = (coordinate(), coordinate())
        elif command == "H":
            point = (coordinate(), point[1])
        else:
            point = (point[0], coordinate())
        found[-1].append(point)
    return found


def drawing(root):
    """What the mark draws on its tile: its lines, each with the strokes it runs through and its
    width, and its circles, each with its centre and radius."""
    lines, circles = [], []
    for element in root:
        kind = element.tag.removeprefix(f"{{{SVG}}}")
        if kind in ("title", "defs") or element.get("id") == "tile":
            continue
        if kind == "path":
            if set(element.attrib) != LINE_ATTRIBUTES or element.get("fill") != "none" \
                    or element.get("stroke-linecap") != "round" or element.get("stroke-linejoin") != "round":
                raise SystemExit(
                    f"{SOURCE}: each <path> has {', '.join(sorted(LINE_ATTRIBUTES))} only,"
                    " with fill none and round ends and corners")
            lines.append((strokes(element.get("d")), number(element.get("stroke-width"), "a <path> stroke-width")))
        elif kind == "circle":
            if set(element.attrib) != CIRCLE_ATTRIBUTES or element.get("fill") == "none":
                raise SystemExit(f"{SOURCE}: each <circle> has {', '.join(sorted(CIRCLE_ATTRIBUTES))} only, and a fill")
            circles.append(tuple(number(element.get(name), f"a <circle> {name}") for name in ("cx", "cy", "r")))
        else:
            raise SystemExit(f"{SOURCE}: the mark draws with <path> and <circle> only, not <{kind}>")
    if not lines and not circles:
        raise SystemExit(f"{SOURCE}: the mark draws nothing on its tile")
    return lines, circles


def bounds(lines, circles):
    """The square, centred on the drawing, that its widest side just fits."""
    edges = [
        (x - width / 2, y - width / 2, x + width / 2, y + width / 2)
        for line, width in lines for stroke in line for x, y in stroke
    ] + [(x - r, y - r, x + r, y + r) for x, y, r in circles]
    left, top = min(edge[0] for edge in edges), min(edge[1] for edge in edges)
    right, bottom = max(edge[2] for edge in edges), max(edge[3] for edge in edges)
    side = max(right - left, bottom - top)
    return (left + right - side) / 2, (top + bottom - side) / 2, side


def write_swift_mark(root, path):
    title = root.find(f"{{{SVG}}}title")
    if title is None or not title.text:
        raise SystemExit(f"{SOURCE}: no <title>, which names the mark to a screen reader")
    lines, circles = drawing(root)
    left, top, side = bounds(lines, circles)

    def point(x, y):
        return f"NSPoint(x: {x:g}, y: {y:g})"

    body = []
    for line, width in lines:
        body += ["      do {", "        let line = NSBezierPath()"]
        for stroke in line:
            first, *rest = stroke
            body.append(f"        line.move(to: {point(*first)})")
            body += [f"        line.line(to: {point(*each)})" for each in rest]
        body += [
            f"        line.lineWidth = {width:g}",
            "        line.lineCapStyle = .round",
            "        line.lineJoinStyle = .round",
            "        line.stroke()",
            "      }",
        ]
    for x, y, r in circles:
        body.append(f"      NSBezierPath(ovalIn: NSRect(x: {x - r:g}, y: {y - r:g}, width: {2 * r:g}, height: {2 * r:g})).fill()")
    swift = [
        "// Written by generate.py from src/mark.svg. Edit that and run generate.sh, not this file.",
        "import AppKit",
        "",
        "extension Brand {",
        "  /// What the mark draws on its tile, without the tile or its colours, as a template image",
        "  /// `side` points square: for a menu bar, which gives it the bar's own colour.",
        "  public static func markTemplate(side: CGFloat) -> NSImage {",
        "    let image = NSImage(size: NSSize(width: side, height: side), flipped: true) { frame in",
        "      let transform = NSAffineTransform()",
        "      transform.translateX(by: frame.minX, yBy: frame.minY)",
        f"      transform.scale(by: frame.width / {side:g})",
        f"      transform.translateX(by: {-left:g}, yBy: {-top:g})",
        "      transform.concat()",
        "      NSColor.black.set()",
        *body,
        "      return true",
        "    }",
        "    image.isTemplate = true",
        f"    image.accessibilityDescription = {json.dumps(title.text)}",
        "    return image",
        "  }",
        "}",
    ]
    path.write_text("\n".join(swift) + "\n")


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


def apps():
    """src/apps.toml: each desktop app, keyed in lowercase letters, by the name it gives itself."""
    with APPS.open("rb") as file:
        found = tomllib.load(file)
    if not found:
        raise SystemExit(f"{APPS}: names no app")
    for key, app in found.items():
        if LOWERCASE_NAME.fullmatch(key) is None or not isinstance(app, dict) or set(app) != {"name"} \
                or not isinstance(app["name"], str) or not app["name"]:
            raise SystemExit(f"{APPS}: [{key}] must be keyed in lowercase letters and have a name and nothing else")
    return {key: app["name"] for key, app in found.items()}


def font_styles():
    """Each family and style fontconfig offers rsvg-convert, which must be fonts/'s every font and
    nothing else, so that no other font draws a text in place of one fonts/ lacks."""
    listed = [
        line.split("\t") for line in subprocess.run(
            ["fc-list", "--format", "%{file}\t%{family[0]}\t%{style[0]}\n"],
            check=True, capture_output=True, text=True).stdout.splitlines()
    ]
    offered = sorted({file for file, _, _ in listed})
    shipped = sorted(str(path) for path in FONTS.glob("*.ttf"))
    if offered != shipped:
        raise SystemExit(f"fontconfig offers {', '.join(offered)}, where it must offer fonts/'s {', '.join(shipped)}")
    return {(family, style) for _, family, style in listed}


def installer_background(of_mark, name, styles):
    """src/installer-background.svg for the app of this name, and its size: every colour named, and
    every text in a family and at a weight one of fonts/ has."""
    template = INSTALLER.read_text()
    colours = {**of_mark, **SVG_COLOURS}
    named = "$" + ", $".join(colours)
    if HEX_COLOUR.search(template):
        raise SystemExit(f"{INSTALLER}: names each colour, as {named}, never writes one as #rrggbb")
    try:
        filled = string.Template(template).substitute(colours, app=escape(name))
    except KeyError as error:
        raise SystemExit(f"{INSTALLER}: ${error.args[0]} is neither $app nor one of {named}") from None
    except ValueError as error:
        raise SystemExit(f"{INSTALLER}: {error}") from None
    root = ET.fromstring(filled)
    width, height = root.get("width", ""), root.get("height", "")
    if not (width.isdigit() and height.isdigit()) or root.get("viewBox") != f"0 0 {width} {height}":
        raise SystemExit(f"{INSTALLER}: the width and height must be whole points, and the viewBox 0 0 width height")
    for text in root.iter(f"{{{SVG}}}text"):
        family, weight = text.get("font-family"), text.get("font-weight")
        if (family, WEIGHT_STYLES.get(weight)) not in styles:
            raise SystemExit(f"{INSTALLER}: {text.text!r} is in {family!r} at weight {weight!r}, which no font in fonts/ has")
    return filled, int(width), int(height)


def unfilter(kind, row, above, pixel):
    """A PNG row, of this many bytes to the pixel, as it was before its filter, given the row above it as it was."""
    if kind == 1:
        for i in range(pixel, len(row)):
            row[i] = (row[i] + row[i - pixel]) & 0xFF
    elif kind == 2:
        row = bytearray((value + up) & 0xFF for value, up in zip(row, above))
    elif kind == 3:
        for i in range(len(row)):
            row[i] = (row[i] + ((row[i - pixel] if i >= pixel else 0) + above[i]) // 2) & 0xFF
    elif kind == 4:
        for i in range(len(row)):
            left, up, up_left = (row[i - pixel] if i >= pixel else 0), above[i], (above[i - pixel] if i >= pixel else 0)
            guess = left + up - up_left
            nearest = min((abs(guess - left), 0, left), (abs(guess - up), 1, up), (abs(guess - up_left), 2, up_left))
            row[i] = (row[i] + nearest[2]) & 0xFF
    elif kind != 0:
        raise SystemExit(f"rsvg-convert wrote a PNG row with filter {kind}, which PNG does not have")
    return row


def decode_png(png):
    """The width, height, bytes to the pixel and pixels of a PNG rsvg-convert wrote: cairo writes an
    opaque picture as 8-bit RGB, and one with any transparency as 8-bit RGBA, neither interlaced."""
    if png[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("rsvg-convert wrote something other than a PNG")
    position, header, compressed = 8, None, bytearray()
    while position < len(png):
        length, kind = struct.unpack_from(">I4s", png, position)
        if kind == b"IHDR":
            header = struct.unpack_from(">IIBBBBB", png, position + 8)
        elif kind == b"IDAT":
            compressed += png[position + 8:position + 8 + length]
        position += 12 + length
    width, height, depth, colour_type, _, _, interlace = header
    if (depth, interlace) != (8, 0) or colour_type not in PNG_PIXEL_BYTES:
        raise SystemExit("rsvg-convert wrote a PNG that is not 8-bit RGB or RGBA, or is interlaced")
    pixel = PNG_PIXEL_BYTES[colour_type]
    raw = zlib.decompress(compressed)
    stride = pixel * width
    pixels, above = bytearray(), bytes(stride)
    for y in range(height):
        start = y * (stride + 1)
        above = unfilter(raw[start], bytearray(raw[start + 1:start + 1 + stride]), above, pixel)
        pixels += above
    return width, height, pixel, bytes(pixels)


def opaque_rgb(png):
    """The width, height and RGB rows of the installer background's PNG, which must be opaque throughout."""
    width, height, pixel, pixels = decode_png(png)
    if pixel != 3:
        raise SystemExit(f"{INSTALLER}: rsvg-convert wrote it with transparency, so it is not opaque throughout")
    return width, height, pixels


def write_tiff(images, path):
    """A TIFF of each of images, (pixels to the inch, width, height, RGB rows), in turn, each in one
    Deflate-compressed strip: the scales of one picture, of which macOS draws the one its screen takes."""
    tiff = bytearray(b"II*\x00\x00\x00\x00\x00")
    link = 4
    for density, width, height, rgb in images:
        strip = zlib.compress(rgb, 9)
        strip_at = len(tiff)
        tiff += strip + b"\x00" * (len(strip) % 2)
        bits_at = len(tiff)
        tiff += struct.pack("<3H", 8, 8, 8)
        resolution_at = len(tiff)
        tiff += struct.pack("<2I", density, 1)
        # Each tag, its type (3 short, 4 long, 5 rational), its count and its value, or where its values are.
        entries = (
            (256, 4, 1, width),
            (257, 4, 1, height),
            (258, 3, 3, bits_at),
            (259, 3, 1, 8),  # Deflate
            (262, 3, 1, 2),  # RGB
            (273, 4, 1, strip_at),
            (277, 3, 1, 3),  # samples to the pixel
            (278, 4, 1, height),  # rows to the strip
            (279, 4, 1, len(strip)),
            (282, 5, 1, resolution_at),
            (283, 5, 1, resolution_at),
            (284, 3, 1, 1),  # each pixel's samples together
            (296, 3, 1, 2),  # resolution in inches
        )
        struct.pack_into("<I", tiff, link, len(tiff))
        tiff += struct.pack("<H", len(entries))
        for tag, kind, count, value in entries:
            tiff += struct.pack("<HHI", tag, kind, count)
            tiff += struct.pack("<HH", value, 0) if kind == 3 and count == 1 else struct.pack("<I", value)
        link = len(tiff)
        tiff += struct.pack("<I", 0)
    path.write_bytes(tiff)


def render(svg_path, width, height, png_path):
    subprocess.run(["rsvg-convert", "-w", str(width), "-h", str(height), "-o", str(png_path), str(svg_path)], check=True)


def write_ico(payloads, path):
    header_size = 6 + 16 * len(payloads)
    offset = header_size
    entries = []
    for size, payload in payloads:
        dimension = 0 if size == 256 else size
        entries.append(struct.pack("<BBBBHHII", dimension, dimension, 0, 0, 1, 32, len(payload), offset))
        offset += len(payload)
    path.write_bytes(struct.pack("<HHH", 0, 1, len(payloads)) + b"".join(entries) + b"".join(p for _, p in payloads))


def run_length(plane):
    """A plane of an ICNS image, run-length encoded: a byte n below 128 before n + 1 bytes as they are,
    and one from 128 before a byte to repeat n - 125 times."""
    encoded, literal, position = bytearray(), bytearray(), 0
    while position < len(plane):
        value = plane[position]
        run = 1
        while run < 130 and plane[position + run:position + run + 1] == bytes((value,)):
            run += 1
        if run >= 3:
            if literal:
                encoded += bytes((len(literal) - 1,)) + literal
                literal.clear()
            encoded += bytes((run + 125, value))
            position += run
        else:
            literal.append(value)
            position += 1
            if len(literal) == 128:
                encoded += b"\x7f" + literal
                literal.clear()
    if literal:
        encoded += bytes((len(literal) - 1,)) + literal
    return bytes(encoded)


def icns_argb(png):
    """An ICNS ARGB image of a PNG with transparency: its alpha, red, green and blue planes in turn,
    each run-length encoded, the colours not multiplied by the alpha."""
    _, _, pixel, pixels = decode_png(png)
    if pixel != 4:
        raise SystemExit(f"{SOURCE}: rsvg-convert wrote the app icon without transparency, which its margin has")
    return b"ARGB" + b"".join(run_length(pixels[channel::4]) for channel in (3, 0, 1, 2))


def write_icns(slots, path):
    chunks = b"".join(kind.encode("ascii") + struct.pack(">I", 8 + len(payload)) + payload for kind, payload in slots)
    path.write_bytes(b"icns" + struct.pack(">I", 8 + len(chunks)) + chunks)


def main():
    root = mark()
    of_mark = mark_colours(root)
    colours = palette(of_mark)
    names = apps()
    styles = font_styles()
    for directory in (FAVICONS, APP_ICON, SWIFT, INSTALLER_BACKGROUND):
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir()

    write_swift(of_mark, colours, SWIFT / "Brand.swift")
    write_swift_mark(root, SWIFT / "Mark.swift")

    with tempfile.TemporaryDirectory() as scratch:
        scratch = pathlib.Path(scratch)
        rendered = {}

        def png(svg_path, size):
            key = (svg_path, size)
            if key not in rendered:
                out = scratch / f"{svg_path.stem}-{size}.png"
                render(svg_path, size, size, out)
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
        write_icns(
            [(kind, icns_argb(png(app_svg, size))) for kind, size in ICNS_ARGB_SLOTS]
            + [(kind, png(app_svg, size)) for kind, size in ICNS_PNG_SLOTS],
            APP_ICON / "icon.icns",
        )

        for key, name in names.items():
            filled, width, height = installer_background(of_mark, name, styles)
            background_svg = scratch / f"installer-background-{key}.svg"
            background_svg.write_text(filled)
            images = []
            for scale in INSTALLER_SCALES:
                out = scratch / f"installer-background-{key}@{scale}x.png"
                render(background_svg, scale * width, scale * height, out)
                images.append((72 * scale, *opaque_rgb(out.read_bytes())))
            write_tiff(images, INSTALLER_BACKGROUND / f"{key}.tiff")


main()
