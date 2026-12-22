"""Gather every number the page shows into site/results.json."""
import json,numpy as np,struct,base64,glob,os
D=json.load(open('solver/designs.json'));O=['classic','vessel','flat','optimal'];J=lambda f:json.load(open(f))
sl=lambda r:r['runback']+r['splashsleeve'];es=lambda r:r['front']+r['deck']
M=[r for r in J('results/main.json') if r['ok']];out=dict(designs=D,ext='.bin',view=dict(dx=.002,fps=75,stature=1.6))
A=[r for r in M if r['st']>=1.5]
