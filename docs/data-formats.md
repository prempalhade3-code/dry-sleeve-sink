# data formats

All binary files are little endian.

## particle frames (`*.frames`, `*.fr`)

```
repeat per frame:
  int32    n
  n times: float32 x, y, z, vx, vy, vz, p
           int32   id
int32      -1
int32      m
uint8[m]   fate code of particle id 0..m-1
```

SI units. The origin is the front edge of the basin at rim height: x lateral, y away from the user, z up. Fate codes are listed in [method](method.md).

## meshes (`*.body`, `*.spout`)

```
int32          nv, ni
float32[nv*3]  positions
float32[nv*3]  normals
int32[ni]      quad indices
```

## fields (`*.field`)

```
int32    ny, nz
float32  y0, z0
float32[ny*nz]  sample count, sum of vy, sum of vz, sum of pressure
```

3 mm cells on the centre plane. Divide each sum by the count.

## rendered frames (`render-frames-1.mkv` to `-4.mkv`)

Lossless RGB H.264 (`libx264rgb`, qp 0), 270 frames per file at 24 fps. Decoding gives the original pixels exactly. `restore.sh` writes them back to `film/render_final/NNNN.png`.

## search.jsonl

One design per line.

| key | meaning |
|---|---|
| `phase` | `lhs` or `gen1` to `gen9` |
| `seed` | random seed |
| `cfg` | the 12 geometry parameters |
| `J` | score, `null` if a user could not reach |
| `r` | solver output for body heights 1.50, 1.67 and 1.85 m |

Solver output, in mL per 20 s: `runback` and `splashsleeve` (sleeves), `front` (toward the user), `deck` (counter), `drain`. `hit` is the fraction of water that touched the hands.

## camera files (`film/cam/NNNN.json`)

`M` is the 4x4 world-to-clip matrix. `A` holds the named 3D anchors used by the labels.
