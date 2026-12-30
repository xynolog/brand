# brand

Xynolog's mark, colours and wordmark typeface, and every icon made from the
mark. The website, the desktop apps and the Browser image pin this repository
as a git submodule and use its files where they are. None of them keeps a copy.

| Path | What it is | Written by |
|---|---|---|
| `src/mark.svg` | The mark: selection corners around a point, on the dark tile. The one drawing every icon comes from, and the source of blue, cyan and ink | Hand |
| `src/palette.toml` | Every other colour the apps use: each annotation motivation's colour in the app and on a picture, each state's, and the themes a window can take, in the order they are offered. A theme gives, on a light background, a dark one or both, the window's background, the sidebar's, the text, the accent, which is also what succeeds, and what shows on the accent. Each names a colour (the mark's, white, black, the text colour, or the platform's yellow, orange, red or grey), never a value, but for a theme, which may write its own as `#rrggbb`, naming the source of a scheme published elsewhere; a theme may leave the background, sidebar or text to the platform | Hand |
| `favicons/` | `favicon.svg`, `favicon.ico`, PNGs from 16 to 128 px, `apple-touch-icon.png` (square tile), the Android icons and `site.webmanifest` | `generate.sh` |
| `app-icon/` | The desktop app icon on Apple's 824-in-1024 grid: `app-icon.svg`, `icon.png` (1024 px), `icon.icns` and `icon.ico` | `generate.sh` |
| `swift/` | The colours and the menu bar's mark for Swift: `Brand.swift`, a `public enum Brand` of `NSColor`s (`blue`, `cyan`, `ink`, each motivation's `app` and `picture` colours under `Motivation`, and each state under `Status`), the themes as `Brand.ThemeName`, each of whose `theme` is a `Brand.Theme`, and the states as SwiftUI `Color`s; and `Mark.swift`, whose `Brand.markTemplate(side:)` draws what the mark draws on its tile, without the tile or its colours, as a template `NSImage` cropped to the drawing, for a menu bar. It holds nothing else, so a SwiftPM target can take it as its `path` | `generate.sh` |
| `fonts/` | Orbitron, the wordmark's typeface, as `Orbitron[wght].ttf`, with its SIL Open Font License | Upstream |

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

## Changing the mark or the colours

Edit `src/mark.svg`, keeping its `0 0 64 64` viewBox, its `<title>`, its
`<rect id="tile">` with a `#rrggbb` fill (ink), and its `edge` gradient's two
stops, cyan then blue, each with a `#rrggbb` stop-color. What it draws on the
tile is `<path>`s and `<circle>`s, so that `generate.py` can write it as Swift:
each path a line with `fill="none"`, round ends and corners, and a `d` of `M`,
`L`, `H` and `V` only, and each circle filled. To change any other colour, edit
`src/palette.toml`. Then write the derivatives again:

```bash
./generate.sh
```

It runs `generate.py` with `rsvg-convert` in `renderer/Dockerfile`'s image, under
Apple `container`, Docker or Podman (`build-tools/container-runtime.sh`). That
image is a Debian one pinned by digest, with packages from the Debian snapshot it
was built from. It is built once for each change of what it is made from, and
pulled from `ghcr.io/xynolog/ci-brand` (`ci-images.json`,
`build-tools/ci-images.py`). `generate.py` writes `favicons/`, `app-icon/` and
`swift/` whole. Commit them with the source; CI writes them again and fails if
any byte in the repository differs. A consumer takes the new artwork by moving
its pin of this repository.
