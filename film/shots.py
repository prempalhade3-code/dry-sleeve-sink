# usage: blender -b --python film/shots.py -- <first> <last> [step] [scale%] [outdir]
import sys,time,pickle;sys.path.insert(0,'film');from lib import *;import lib
A=sys.argv[sys.argv.index('--')+1:];F0,F1=int(A[0]),int(A[1]);ST=int(A[2]) if len(A)>2 else 1;PC=int(A[3]) if len(A)>3 else 100;OUT=A[4] if len(A)>4 else 'film/fr'
os.makedirs(OUT,exist_ok=True);os.makedirs('film/cam',exist_ok=True)
DT=1/24;rnd=random.Random(3);ANCH={}
def noise(t,s):return math.sin(t*1.3+s)*.5+math.sin(t*2.17+s*2.1)*.3+math.sin(t*3.71+s*.7)*.2
def setcam(c,l,t,lens,fo=None,fs=None,roll=0,shake=0,k=0):
    l=V(l);t=V(t);t=t+V((noise(k*.055,1),noise(k*.055,5),noise(k*.055,9)))*shake
    look(c,l,t,roll);c.data.lens=lens
    if fs:c.data.dof.use_dof=True;c.data.dof.aperture_fstop=fs;c.data.dof.focus_distance=((V(fo) if fo is not None else t)-l).length
    else:c.data.dof.use_dof=False
def idle(M_,k,kind='wash',kB=None,t=0,head=(0,0,0),**fc):
    r=M_['rig'];apply_pose(r,M_['P'],kind,kB,t);r.location.x+=M_.get('dx',0)
    rotworld(r,'neck02',Q((1,0,0),head[0]*.4+.010*noise(k*.07,2)));rotworld(r,'head',Q((0,0,1),head[1])@Q((1,0,0),head[0]*.6+.012*noise(k*.06,3))@Q((0,1,0),head[2]+.010*noise(k*.05,7)))
    face(r,**fc)
    if M_.get('hair'):attach_hair(r,M_['hair'])
