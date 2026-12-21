# brand

Xynolog's mark, colours and typefaces, every icon made from the mark, and the
desktop apps' installer backgrounds. The website, the desktop apps and the
Browser image pin this repository as a git submodule at `brand/` and use its
files where they are. None of them keeps a copy.

| Path | What it is | Written by |
|---|---|---|
| `src/mark.svg` | The mark: selection corners around a point, on the dark tile. The one drawing every icon comes from, and the source of blue, cyan and ink | Hand |
| `src/palette.toml` | Every other colour the apps use: each annotation motivation's colour in the app and on a picture, each state's, and the themes a window can take, in the order they are offered. A theme gives, on a light background, a dark one or both, the window's background, the sidebar's, the text, the accent, which is also what succeeds, and what shows on the accent. Each names a colour (the mark's, white, black, the text colour, or the platform's yellow, orange, red or grey), never a value, but for a theme, which may write its own as `#rrggbb`, naming the source of a scheme published elsewhere; a theme may leave the background, sidebar or text to the platform | Hand |
| `src/installer-background.svg` | The macOS installer's background, 760 × 560 points: a template, in which `$app` stands for an app's name and `$blue`, `$cyan`, `$ink`, `$white` and `$black` for the colours, which it never writes as values. Each text names its `font-family` and `font-weight`, and a font in `fonts/` must have that family at that weight | Hand |
| `src/apps.toml` | The desktop apps, each keyed in lowercase letters, by the name it gives itself. Each app's own tests fail when the name it is built with and its entry here differ | Hand |
| `favicons/` | `favicon.svg`, `favicon.ico`, PNGs from 16 to 128 px, `apple-touch-icon.png` (square tile), the Android icons and `site.webmanifest` | `generate.sh` |
| `app-icon/` | The desktop app icon on Apple's 824-in-1024 grid: `app-icon.svg`, `icon.png` (1024 px), `icon.icns` and `icon.ico` | `generate.sh` |
| `swift/` | The colours and the menu bar's mark for Swift: `Brand.swift`, a `public enum Brand` of `NSColor`s (`blue`, `cyan`, `ink`, each motivation's `app` and `picture` colours under `Motivation`, and each state under `Status`), the themes as `Brand.ThemeName`, each of whose `theme` is a `Brand.Theme`, and the states as SwiftUI `Color`s; and `Mark.swift`, whose `Brand.markTemplate(side:)` draws what the mark draws on its tile, without the tile or its colours, as a template `NSImage` cropped to the drawing, for a menu bar. It holds nothing else, so a SwiftPM target can take it as its `path` | `generate.sh` |
| `installer-background/` | Each app's installer background, `mac.tiff` and so on by its key in `src/apps.toml`: one TIFF holding the picture at 1x, at 72 pixels to the inch, and at 2x, at 144, of which macOS draws the one its screen takes | `generate.sh` |
| `fonts/` | Orbitron, the wordmark's typeface, as `Orbitron[wght].ttf`, and Inter, every other text's, as `InterVariable.ttf`, each with its SIL Open Font License | Upstream |

All of it except `fonts/` is Xynolog's, all rights reserved (`LICENSE`).

## The name Xynolog

Xynolog takes its name from two Greek words in a fragment of Heraclitus,
ξυνός (*xynos*, “shared”) and λόγος (*logos*, “account”). Together they
give ξυνὸς λόγος (*xynos logos*), “a shared account”.

Sextus Empiricus preserves the fragment in *Adversus mathematicos* VII.133.
In the [Greek text of Heraclitus, DK 22 B2][heraclitus], the two words
appear in the forms λόγου and ξυνοῦ.

> τοῦ λόγου δ’ ἐόντος ξυνοῦ ζώουσιν οἱ πολλοὶ ὡς ἰδίαν ἔχοντες φρόνησιν.

Charles H. Kahn translates the passage in [*The Art and Thought of
Heraclitus*][kahn] (Cambridge University Press, 1979), fragment III.

> Although the account is shared, most men live as though their thinking
> were a private possession.

The name expresses the purpose of the technology.

We read the same sources, yet much of what we discover remains private to
the reader, the application or the conversation in which it was discovered.

Xynolog gives that understanding a shared and enduring form. People and
machines contribute to a common account, each observation anchored to its
source, each assertion attributed to its author. The account accumulates
across participants and survives the tools that produced it.

From that account, we build the structures through which knowledge can be
explored, questioned and extended.

**Xynolog**<br>
*ξυνὸς λόγος — a shared account.*

**Make meaning together.**

[heraclitus]: https://beta.perseus.tufts.edu/urn%3Acts%3AgreekLit%3Atlg0626.tlg002.1st1K-grc1%3A2/
[kahn]: https://www.cambridge.org/core/books/abs/art-and-thought-of-heraclitus/fragments/44488798B2CD9EC24B996AB1ADF4BC84

## Changing the mark, the colours or an installer

Edit `src/mark.svg`, keeping its `0 0 64 64` viewBox, its `<title>`, its
`<rect id="tile">` with a `#rrggbb` fill (ink), and its `edge` gradient's two
stops, cyan then blue, each with a `#rrggbb` stop-color. What it draws on the
tile is `<path>`s and `<circle>`s, so that `generate.py` can write it as Swift:
each path a line with `fill="none"`, round ends and corners, and a `d` of `M`,
`L`, `H` and `V` only, and each circle filled. To change any other colour, edit
`src/palette.toml`. To change the installer's background, edit
`src/installer-background.svg`; to name an app again, or add one, edit
`src/apps.toml`. Then write the derivatives again:

```bash
./generate.sh
```

It runs `generate.py` with `rsvg-convert` in `renderer/Dockerfile`'s image, under
Apple `container`, Docker or Podman (`build-tools/container-runtime.sh`). That
image is a Debian one pinned by digest, with packages from the Debian snapshot it
was built from. It is built once for each change of what it is made from, and
pulled from `ghcr.io/xynolog/ci-brand` (`ci-images.json`,
`build-tools/ci-images.py`).
Text is drawn in `fonts/` alone: fontconfig is shown `fonts/` and refuses the
fonts the image's packages bring, and `generate.py` stops if it offers any other
font, or a text asks for a family or weight no font in `fonts/` has, rather than
let another font stand in. It writes `favicons/`, `app-icon/`, `swift/` and
`installer-background/` whole. Commit them with the source; CI writes them
again and fails if any byte in the repository differs. A consumer takes the
new artwork by moving its `brand` pin.
