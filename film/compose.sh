#!/bin/bash
# labels + sound + encode: film/render_final/0000-1079.png -> film/final -> mp4
# usage: film/compose.sh out.mp4
set -e
PY=film/venv/bin/python; mkdir -p film/final
for a in 0 270 540 810; do
  $PY film/overlay.py film/render_final film/final $(seq -f %04g $a $((a+269))) &
done
wait
n=$(ls film/final | grep -cE '^[0-9]{4}\.png$'); [ "$n" = 1080 ] || { echo "only $n frames"; exit 1; }
# two-pass loudness normalisation to -14 LUFS
M=$(ffmpeg -hide_banner -i film/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | grep "\"$1\"" | grep -oE -- '-?[0-9.]+' | tail -1; }
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i film/final/%04d.png -i film/mix.wav -frames:v 1080 -t 45 \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 15 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):linear=true,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart "${1:-out.mp4}"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -show_entries format=duration,size -of compact "${1:-out.mp4}"
