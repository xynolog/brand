# brand

Xynolog's mark, its favicons and GitHub avatar, and the wordmark's typeface. The
website pins this repository as a git submodule at `brand/` and uses its files
where they are. It keeps no copy.

| Path | What it is | Written by |
|---|---|---|
| `src/mark.svg` | The letters ξλ on a dark tile, drawn as paths so no font is needed | Hand |
| `favicons/` | `favicon.svg`, `favicon.ico`, PNGs from 16 to 128 px, `apple-touch-icon.png` (square tile), the Android icons and `site.webmanifest` | `generate.sh` |
| `avatar/avatar.png` | 1024 × 1024 PNG for the GitHub organization profile. The tile fills the square so GitHub can crop it. | `generate.sh` |
| `fonts/` | Orbitron, the wordmark's typeface, as `Orbitron[wght].ttf`, with its SIL Open Font License | Upstream |

All of it except `fonts/` is Xynolog's, all rights reserved (`LICENSE`).

The former corner-and-dot mark now belongs to [Xynoros](https://github.com/Xynoros/brand).

## The name Xynolog

Xynolog takes its name from two Greek words in a fragment of Heraclitus,
ξυνός (*xynos*, “shared”) and λόγος (*logos*, “account”). Together they
give ξυνὸς λόγος (*xynos logos*), “a shared account”. The mark pairs the
initials of these two words, ξ and λ.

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

## Changing the mark

Edit `src/mark.svg`, keeping its `0 0 64 64` viewBox, its `<title>`, and its
`<rect id="tile">` with a `#rrggbb` fill and rounded corners. Then write the
favicons and avatar again:

```bash
./generate.sh
```

It runs `generate.py` with `rsvg-convert` in `renderer/Dockerfile`'s image, under
Apple `container`, Docker or Podman (`build-tools/container-runtime.sh`). That
image is a Debian one pinned by digest, with packages from the Debian snapshot it
was built from. It is built once for each change of what it is made from, and
pulled from `ghcr.io/xynolog/ci-brand` (`ci-images.json`,
`build-tools/ci-images.py`). `generate.py` replaces `favicons/` and writes
`avatar/avatar.png`. Commit both
with the source; CI writes it again and fails if any byte in the repository
differs. The website takes the new artwork by moving its `brand` pin.
