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

