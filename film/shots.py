# usage: blender -b --python film/shots.py -- <first> <last> [step] [scale%] [outdir]
import sys,time,pickle;sys.path.insert(0,'film');from lib import *;import lib
A=sys.argv[sys.argv.index('--')+1:];F0,F1=int(A[0]),int(A[1]);ST=int(A[2]) if len(A)>2 else 1;PC=int(A[3]) if len(A)>3 else 100;OUT=A[4] if len(A)>4 else 'film/fr'
os.makedirs(OUT,exist_ok=True);os.makedirs('film/cam',exist_ok=True)
DT=1/24;rnd=random.Random(3);ANCH={}
