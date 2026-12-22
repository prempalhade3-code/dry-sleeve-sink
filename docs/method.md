# method

## fluid model

Weakly compressible smoothed-particle hydrodynamics with density diffusion (delta-SPH), in [solver/sph.cpp](../solver/sph.cpp).

| item | value |
|---|---|
| kernel | Wendland C2, h = 1.2 dx, support 2h |
| equation of state | linear, numerical sound speed 20 m/s |
| artificial viscosity | alpha = 0.05 |
| density diffusion | delta = 0.1 |
| surface tension | pairwise cohesion force, scaled to 0.072 N/m |
| contact angle | about 53 degrees on skin, 37 degrees on glaze |
| walls | signed-distance fields with half-space kernel integrals |
| impact damping | quadratic, beta = 3 |

The cohesion scale was calibrated against the period of an oscillating droplet. See [validation](validation.md).

## the user

`solvePose` in [solver/geom.h](../solver/geom.h) places a shoulder, elbow and wrist for a given body height and solves the posture that puts both hands under the stream while clearing the rim. Cuffs start 80 mm above the wrist crease. A design that a user cannot reach into is rejected.

## where the water goes

Each particle is removed and counted when it meets one of these conditions.

| code | fate |
|---:|---|
| 0 | still in the basin |
| 1 | drained |
| 2 | reached a sleeve by running along the arm |
| 3 | reached a sleeve as splash |
| 4 | left over the front edge, toward the user |
| 5 | landed on the counter |

A particle counts as run-up if it touched the arm within the last 0.15 s before reaching the cuff.

## objective

For each of three body heights (1.50, 1.67 and 1.85 m), in mL per 20 s:

```
j = sleeve + 0.3 front + 0.15 counter
    + 200 max(0, lean - 0.60)
    + 400 max(0, 0.90 - wetted fraction)

score = mean(j) + 0.5 max(j)
```

The last term matters. An earlier search was discarded because its winner kept sleeves dry partly by missing the hands. That design is kept as `reject` in [film/designs.json](../film/designs.json) and appears in the film.

## search

- 150 Latin hypercube samples over 12 parameters.
- CMA-ES started from the best seven samples, 9 generations of 20.
- 4 mm particle spacing, three simulations per design.
- 330 designs in total. 8 were unreachable for at least one user.

Every design, its score and its raw outputs are in [results/search.jsonl](../results/search.jsonl), one per line. The final geometry is line 302 (generation 8, score 17.5, the lowest of the search) with its dimensions rounded.

## final comparison

Four sinks, heights from 1.50 to 1.90 m, three seeds that played no part in the search, 3 mm spacing. Heights of 1.25 m were also run: at an 850 mm rim a child that tall cannot reach under the three standard-height spouts.
