#!/bin/bash
# download the release files and unpack them where the scripts expect them
# usage: ./restore.sh [simulation-frames|geometry-meshes|render-frames ...]   (default: all)
# needs gh, zstd and ffmpeg
set -e
cd "$(dirname "$0")"
[ $# -gt 0 ] || set -- simulation-frames geometry-meshes render-frames
mkdir -p .archives
for n in "$@"; do
  gh release download v1.0 --pattern "$n*" --dir .archives --skip-existing
  case $n in
    render-frames)   # lossless rgb video, 270 frames per file
      mkdir -p film/render_final
      for k in 1 2 3 4; do
        ffmpeg -v error -y -i .archives/render-frames-$k.mkv -pix_fmt rgb24 -start_number $(((k-1)*270)) film/render_final/%04d.png
      done ;;
    *) zstd -dc ".archives/$n.tar.zst" | tar xf - ;;
  esac
done
echo done
