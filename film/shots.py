# usage: blender -b --python film/shots.py -- <first> <last> [step] [scale%] [outdir]
import sys,time,pickle;sys.path.insert(0,'film');from lib import *;import lib
A=sys.argv[sys.argv.index('--')+1:];F0,F1=int(A[0]),int(A[1]);ST=int(A[2]) if len(A)>2 else 1;PC=int(A[3]) if len(A)>3 else 100;OUT=A[4] if len(A)>4 else 'film/fr'
os.makedirs(OUT,exist_ok=True);os.makedirs('film/cam',exist_ok=True)
DT=1/24;rnd=random.Random(3);ANCH={}
def noise(t,s):return math.sin(t*1.3+s)*.5+math.sin(t*2.17+s*2.1)*.3+math.sin(t*3.71+s*.7)*.2
