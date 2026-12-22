# film pipeline

45 s, 1080 frames, 24 fps, 1920x1080. Rendered on an Apple M2 with 8 GB of memory.

```
char.py -> pose.py -> simrun.py -> prep.py -> shots.py -> compose.sh
character  arm sdf    1.6 mm sph   impacts    cycles      labels, sound, encode
```

## stages

| stage | script | output |
|---|---|---|
| character | [char.py](../film/char.py) | `blend/char.blend`, from MakeHuman assets |
| posture | [pose.py](../film/pose.py) | `blend/man_*.blend`, arm signed-distance field |
| water | [simrun.py](../film/simrun.py) | particle frames at 96 fps |
| preparation | [prep.py](../film/prep.py) | sleeve impacts, trajectories, search and morph meshes |
| droplet | [pick.py](../film/pick.py) | free-flight paths for the opening shot |
| rendering | [shots.py](../film/shots.py), [lib.py](../film/lib.py) | frames and one camera matrix per frame |
| labels | [overlay.py](../film/overlay.py) | text and dimensions projected from 3D anchors |
| narration | [narrate.py](../film/narrate.py) | `vo/*.wav` from [script.json](../film/script.json) |
| score | [score.py](../film/score.py) | `mix.wav`, synthesised music and effects |
| master | [compose.sh](../film/compose.sh) | final mp4 |

