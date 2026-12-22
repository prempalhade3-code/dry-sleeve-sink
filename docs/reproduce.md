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

