# reproduce

Developed on macOS 26 (Apple silicon) with Blender 5.3.1, FFmpeg 9.1, Python 3.12 and clang. Run every command from the repository root.

## setup

```bash
python3.12 -m venv film/venv
film/venv/bin/pip install -r requirements.txt
film/venv/bin/pip install --target film/pylib pysplashsurf==0.15.0.0
./solver/build.sh run mesh fmesh film validate drop
```

The character script also needs the MPFB extension, installed from Blender's extension platform.

## study

```bash
film/venv/bin/python solver/search.py          # resumes from results/search.jsonl
film/venv/bin/python solver/verify.py main     # also: pick, robust, res, ablate, drain
./solver/render.sh optimal 2 90 75             # high-resolution frames
```

`search.py` appends to `results/search.jsonl`. Move the existing file away for a clean search.

## film

Use the finished frames (needs `gh`, `zstd` and `ffmpeg`):

```bash
./restore.sh render-frames
film/compose.sh out.mp4
```

Or render them again:

```bash
./restore.sh simulation-frames geometry-meshes
film/bl.sh film/shots.py 0 1080 1 100 film/render_final
film/compose.sh out.mp4
```

`shots.py` takes first frame, last frame, step, resolution percentage and output folder, and skips frames that already exist. Expect 3 to 30 s per frame on an M2.
