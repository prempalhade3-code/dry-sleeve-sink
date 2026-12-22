#!/bin/bash
# download the release archives and unpack them where the scripts expect them
# usage: ./restore.sh [simulation-frames|geometry-meshes|render-frames ...]   (default: all)
set -e
cd "$(dirname "$0")"
[ $# -gt 0 ] || set -- simulation-frames geometry-meshes render-frames
mkdir -p .archives
for n in "$@"; do
  gh release download v1.0 --pattern "$n*" --dir .archives --skip-existing
done
for f in .archives/*.tar.zst; do zstd -dc "$f" | tar xf -; done
for f in .archives/render-frames*.tar; do [ -f "$f" ] && tar xf "$f"; done
echo done
