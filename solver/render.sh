#!/bin/bash
# render.sh name dx frames fps : high-resolution run, mesh and packed frames for the viewer
set -e
n=$1; A=$(python3 -c "import json;print(' '.join(f'{k}={v}' for k,v in json.load(open('solver/designs.json'))['$n'].items()))")
S=${5:-1.60}
./solver/mesh $A stature=$S out=site/$n.geo.bin >/dev/null
./solver/run $A stature=$S dx=$2 grid=3 T=$(python3 -c "print(1.2+$3/$4+.6)") f0=1.2 fps=$4 frames=results/$n.frames field=results/$n.field > results/$n.hi.json
python3 solver/pack.py results/$n.frames site/$n.flow.bin $3 $2
