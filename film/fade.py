"""Fade the figure in at frames 760-773.

Render those frames twice, once normally and once with NOMAN=1 set (figure hidden), then blend.
usage: fade.py <dir without figure> <dir with figure> <output dir>
"""
import os, sys
from PIL import Image

without, with_, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
for i in range(760, 774):
    t = (i - 759) / 15
    t = t * t * (3 - 2 * t)
    a = Image.open(f'{without}/{i:04d}.png').convert('RGB')
    b = Image.open(f'{with_}/{i:04d}.png').convert('RGB')
    Image.blend(a, b, t).save(f'{out}/{i:04d}.png')
