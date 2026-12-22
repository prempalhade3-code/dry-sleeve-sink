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

## shots

| frames | function | content |
|---|---|---|
| 0-91 | `s1` | one droplet on its simulated path, 11x slow motion |
| 92-177 | `s2a` | washing at the classic basin |
| 178-249 | `s2b` | wet cuffs |
| 250-311 | `s3` | the room dissolves into the solver domain |
| 312-459 | `s4` | section cut, sleeve-bound paths in red |
| 460-531 | `s5a` | every design of the search, coloured by score |
| 532-663 | `s5b` | the rejected design |
| 664-825 | `s6` | classic to optimised morph, then the flow |
| 826-891 | `s7a` | both basins side by side |
| 892-969 | `s7b` | measuring cylinders, 22.7 and 8.1 mL |
| 970-1017 | `s8a` | the optimised basin in use |
| 1018-1079 | `s8b` | the empty towel ring |

## notes

- **water in the realistic shots.** At this resolution the solver breaks bowl water into finer mist than a real tap. `surf2` merges about 90% of the fine in-bowl mist into the wall film. The engineering shots show the particles unmodified.
- **wet sleeves.** Patches are placed at the recorded impact points. The same rule is used for both basins.
- **playback speed.** The classic section plays about 3.4x slower than real time and the optimised section close to real time.
- **memory.** One render process at a time on 8 GB. A second one runs out of GPU memory.
- **frame 760.** The figure is faded in by rendering frames 760-773 with and without it. See [fade.py](../film/fade.py).
