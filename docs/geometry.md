# geometry

Lengths are measured from the front edge of the basin (y) and from the rim plane (z).

| dimension | classic | optimised | effect |
|---|---:|---:|---|
| outlet height above rim | 110 mm | 138 mm | keeps hands above the rim, away from the floor |
| stream position from front edge | 190 mm | 163 mm | leaves more bowl beyond the hands |
| stream angle | 10 deg toward user | 16 deg away from user | sends water toward the rear wall |
| outlet bore | 12 mm | 14 mm | 0.65 m/s instead of 0.88 m/s at 6 L/min |
| bowl depth | 150 mm | 187 mm | splash has further to climb |
| bowl length, front to back | 340 mm | 410 mm | thrown water lands inside |
| wall exponents (q, p) | 3.0, 2.0 | 4.80, 4.55 | steeper walls, flatter floor |
| plan exponent | 2.3 | 3.0 | fuller corners |
| drain offset | centred | 37 mm to rear | sits below the water leaving the fingertips |
| inward lip | none | 10 mm | effect within run-to-run noise |
| front dip | none | 5 mm | effect within run-to-run noise |

Rim height is 850 mm for all sinks except the raised vessel (940 mm), so the gain does not come from lowering the basin.

## surface equation

At depth fraction `t` and normalised plan radius `s`:

```
s^q + t^p = 1
```

The plan radius uses a superellipse with exponent `n`. Slope and curvature are continuous from wall to floor.

## ablation

Score when one group of parameters is moved from classic to optimised (lower is better).

| change | score | sleeve water (mL) |
|---|---:|---:|
| none | 122.7 | 26.5 |
| rim shape | 115.4 | 22.9 |
| outlet bore | 93.2 | 20.8 |
| bowl shape | 73.2 | 16.5 |
| bowl size | 69.0 | 12.1 |
| outlet position | 147.0 | 17.6 |
| stream angle | 164.1 | 48.1 |
| all except bowl size | 69.5 | 16.7 |
| all | 27.4 | 5.5 |

Tilting the stream or moving the outlet makes a shallow bowl worse. Both only pay off with the deeper bowl. Source: [results/ablate.json](../results/ablate.json).
