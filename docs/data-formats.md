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

