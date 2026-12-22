# dry-sleeve-sink

A computational study of why washing your hands wets your sleeves, the washbasin geometry that reduces it, and the 45-second 3D film made from the results.

[![cutaway of the classic basin, water heading for the sleeves in red](video/cutaway.gif)](video/preview-720p.mp4)

In simulation, the optimised basin puts **64% less water on the sleeves** than a classic oval basin (95% interval 60 to 68%). It is a computational result. No physical sink has been built.

## results

Mean water per 20-second wash at 6 L/min, over five user heights from 1.50 to 1.90 m and three random seeds (15 runs per sink).

| basin | on sleeves (mL) | thrown out of the bowl (mL) |
|---|---:|---:|
| classic oval | 22.7 | 284.7 |
| raised vessel | 82.6 | 431.7 |
| flat, shallow | 22.4 | 325.9 |
| **optimised** | **8.1** | **113.8** |

- About 99% of the sleeve water in the classic basin arrives as splash. About 1% runs up the forearm.
- 330 designs were tried. 322 could be reached by all three simulated users and were scored.
- Part of the gain comes from a bigger bowl. Held to the classic basin's depth and length, the new shape cuts sleeve water by 37%.

## film

| file | description |
|---|---|
| [video/dry-sleeve-sink.mp4](video/dry-sleeve-sink.mp4) | master, 1920x1080, 24 fps, 45 s, H.264, 96 MB |
| [video/preview-720p.mp4](video/preview-720p.mp4) | 8 MB preview that plays on GitHub |
| [video/stills](video/stills) | one still per shot |

| | |
|---|---|
| ![geometry morph](video/stills/07-geometry.jpg) | ![side by side](video/stills/09-side-by-side.jpg) |
| ![search field](video/stills/05-search.jpg) | ![result](video/stills/10-result.jpg) |

All 1,080 frames are path traced in Blender Cycles. Water positions come from the solver. Text, dimensions and callouts are projected through each frame's camera matrix, so they stay locked to the geometry.

## how it works

1. **solver** ([solver/sph.cpp](solver/sph.cpp)): weakly compressible delta-SPH in C++17 with surface tension, wetting and signed-distance walls.
2. **geometry** ([solver/geom.h](solver/geom.h)): a 12-parameter sink and spout, plus a posed two-arm figure for a given body height.
3. **search** ([solver/search.py](solver/search.py)): 150 Latin hypercube samples, then 9 generations of CMA-ES with 20 designs each. Every design is run for three body heights.
4. **verification** ([solver/verify.py](solver/verify.py)): fresh seeds, finer resolution, misplaced hands, other flow rates, a moved drain and an ablation.
5. **film** ([film/](film)): the character is posed at each sink, exported back to the solver as a signed-distance field, simulated at 1.6 mm, then rendered.

Details are in [docs/](docs):
[method](docs/method.md),
[geometry](docs/geometry.md),
[validation](docs/validation.md),
[film pipeline](docs/film-pipeline.md),
[data formats](docs/data-formats.md),
[reproduce](docs/reproduce.md).

## layout

```
solver/    c++ solver, search, verification, page build scripts
results/   search log, verification runs, validation output
site/      interactive viewer (three.js) with the 2 mm flow data
film/      blender scene code, character, sound, compositing
video/     finished film, preview, stills
docs/      method, validation and pipeline notes
```

Raw particle frames, meshes and rendered frames are too large for git. They are attached to the [v1.0 release](../../releases/tag/v1.0), and `./restore.sh` puts them back in place.

## quick start

```bash
./solver/build.sh run
./solver/run $(python3 -c "import json;print(*[f'{k}={v}' for k,v in json.load(open('solver/designs.json'))['optimal'].items()])") stature=1.7 dx=4
```

This prints one JSON line. `runback` + `splashsleeve` is the sleeve water in mL per 20 s. To open the interactive viewer:

```bash
python3 -m http.server -d site 8000
```

## limitations

- Simulation only. The next step is a prototype and absorbent cuffs weighed before and after a wash.
- Each run covers about two seconds of flow and is scaled to 20 s. Use the millilitres to compare sinks, not as absolute values.
- Hands are held still. Rubbing and shaking would add water that no basin shape controls.
- The optimised basin is 70 mm longer front to back than the classic one.
- The film's own runs use one posture and one seed per sink. There the reduction was about 45%. The 64% shown on screen is the study mean.

## credits

Written with Claude Opus 5.6 (Claude Code). Character assets come from the [MakeHuman](https://static.makehumancommunity.org/) system asset pack (CC0), assembled with the MPFB extension for Blender. Water surfaces use [pysplashsurf](https://github.com/InteractiveComputerGraphics/splashsurf). Narration is synthesised with [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M).
