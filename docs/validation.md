# validation

## against theory

| test | result |
|---|---|
| oblique stream on a plate, momentum along the surface | within 2.5% of theory at five angles |
| still water, pressure gradient | within 3% of hydrostatic |
| oscillating droplet, period | within about 5% of Rayleigh's formula, after calibration |

Known weakness: the share of water flowing backward on a tilted stream is too low. At 60 degrees theory gives about 20% and the solver gives 10%, because the backward film is thinner than the particles resolve.

Raw output: `results/f_*.txt` (final settings), `results/v_*.txt` (earlier settings), `results/dr_*.txt` (droplet calibration).

## robustness of the ranking

The optimised basin had the least sleeve water in every check below.

| check | classic (mL) | optimised (mL) |
|---|---:|---:|
| hands misplaced by 15 and 30 mm, flow of 4 and 8 L/min | 25.5 | 8.4 |
| particle spacing 4 mm | 22.1 | 3.5 |

- At 2, 2.5, 3 and 4 mm spacing the reduction against the classic basin was 62 to 84%. The two finest gave 62 and 63%.
- With the drain moved 90 mm to one side, the reduction was 75%.
- In the final comparison at least 95% of the water touched the hands in every run of both basins.

Sources: [robust.json](../results/robust.json), [res.json](../results/res.json), [drain.json](../results/drain.json).

## what remains uncertain

- Real films on skin are thinner than the particles. Run-up and fine mist are approximate.
- Impact damping was tuned so that a stream on a flat plate barely splatters. Real splash depends on surface finish and soap.
- The three conventional sinks are representative shapes, not measurements of particular products.
