# brand

Xynolog's mark, colours and typeface, and every icon made from the mark. The
website, the desktop apps and the Browser image pin this repository as a git
submodule at `brand/` and use its files where they are. None of them keeps a
copy.

| Path | What it is | Written by |
|---|---|---|
| `src/mark.svg` | The mark: selection corners around a point, on the dark tile. The one drawing every icon comes from, and the source of blue, cyan and ink | Hand |
| `src/palette.toml` | Every other colour the apps use by name: the accent and what shows on it, each annotation motivation's colour in the app and on a picture, and each state's. Each names a colour (the mark's, white, black, the text colour, or the platform's yellow, orange, red or grey), never a value | Hand |
| `favicons/` | `favicon.svg`, `favicon.ico`, PNGs from 16 to 128 px, `apple-touch-icon.png` (square tile), the Android icons and `site.webmanifest` | `generate.sh` |
| `app-icon/` | The desktop app icon on Apple's 824-in-1024 grid: `app-icon.svg`, `icon.png` (1024 px), `icon.icns` and `icon.ico` | `generate.sh` |
| `swift/` | The colours for Swift: `Brand.swift`, a `public enum Brand` of `NSColor`s (`blue`, `cyan`, `ink`, `accent`, `onAccent`, each motivation's `app` and `picture` colours under `Motivation`, and each state under `Status`), and the accent and states as SwiftUI `Color`s. It holds nothing else, so a SwiftPM target can take it as its `path` | `generate.sh` |
| `fonts/` | Orbitron and its SIL Open Font License | Upstream |

All of it except `fonts/` is Xynolog's, all rights reserved (`LICENSE`).

## Changing the mark or the colours

Edit `src/mark.svg`, keeping its `0 0 64 64` viewBox, its `<rect id="tile">`
with a `#rrggbb` fill (ink), and its `edge` gradient's two stops, cyan then
blue, each with a `#rrggbb` stop-color. To change any other colour, edit
`src/palette.toml`. Then write the derivatives again:

```bash
./generate.sh
```

It runs `generate.py` with `rsvg-convert` in a Debian image pinned by digest,
whose packages come from the Debian snapshot that image was built from, under
Apple `container`, Docker or Podman (`build-tools/container-runtime.sh`).
It writes `favicons/`, `app-icon/` and `swift/` whole. Commit them with the
source; CI writes them again and fails if any byte in the repository differs.
A consumer takes the new artwork by moving its `brand` pin.
