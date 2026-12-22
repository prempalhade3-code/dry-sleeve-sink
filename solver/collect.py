"""Gather every number the page shows into site/results.json."""
import json,numpy as np,struct,base64,glob,os
D=json.load(open('solver/designs.json'));O=['classic','vessel','flat','optimal'];J=lambda f:json.load(open(f))
