#!/bin/bash
# pauses only this film's render when unplugged or nearly empty; resumes on mains with some charge. Reports shot milestones.
last=$(ls film/render_final | grep -c '^[0-9]')
while P=$(pgrep -f "Blender -b --python film/shots.py -- "); [ -n "$P" ]; do
  B=$(pmset -g batt); pct=$(echo "$B" | grep -oE '[0-9]+%' | tr -d %); ac=0; echo "$B" | grep -q "AC Power" && ac=1
  s=$(ps -o stat= -p $P | cut -c1)
  if [ "$s" = T ]; then
    if [ $ac = 1 ] && [ $pct -ge ${RES:-14} ]; then kill -CONT $P; echo "$(date +%T) resumed at $pct%"; fi
  elif [ $ac = 0 ] || [ $pct -le 6 ]; then kill -STOP $P; echo "$(date +%T) paused: ac=$ac battery $pct%"; fi
  n=$(ls film/render_final | grep -c '^[0-9]')
  for m in 92 178 250 312 460 532 664 826 892 970 1018; do [ $last -lt $m ] && [ $n -ge $m ] && echo "$(date +%T) frames 0-$m done, battery $pct%"; done
  last=$n; sleep 10
done
echo "$(date +%T) render process ended, $(ls film/render_final | grep -c '^[0-9]') of 1080 frames"
