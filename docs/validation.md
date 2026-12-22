# validation

## against theory

| test | result |
|---|---|
| oblique stream on a plate, momentum along the surface | within 2.5% of theory at five angles |
| still water, pressure gradient | within 3% of hydrostatic |
| oscillating droplet, period | within about 5% of Rayleigh's formula, after calibration |

Known weakness: the share of water flowing backward on a tilted stream is too low. At 60 degrees theory gives about 20% and the solver gives 10%, because the backward film is thinner than the particles resolve.

Raw output: `results/f_*.txt` (final settings), `results/v_*.txt` (earlier settings), `results/dr_*.txt` (droplet calibration).

