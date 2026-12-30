#!/usr/bin/env bash
# generate.sh — write the favicons from src/mark.svg (generate.py) in the pinned
# renderer, so a laptop and CI write the same bytes. The renderer
# (renderer/Dockerfile) is built once for each change of what it is made from,
# and pulled from ghcr.io/xynolog/ci-brand.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd -P)"

source "$ROOT/build-tools/container-runtime.sh"
RUNTIME="$(detect_container_runtime)"
# -B: bytecode in build-tools would be a change CI finds.
RENDERER="$(python3 -B "$ROOT/build-tools/ci-images.py" --root "$ROOT" built renderer)"
"$RUNTIME" run --rm --platform linux/amd64 \
  --volume "$ROOT:/brand" \
  "$RENDERER" python3 /brand/generate.py /brand
