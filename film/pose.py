# Poses the character at a sink using the study's posture targets; saves film/blend/man_<sink>.blend and an arm SDF for the solver
import bpy,os,sys,json,math,numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from mathutils.bvhtree import BVHTree
sink=sys.argv[sys.argv.index('--')+1];sdf='sdf' in sys.argv
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('film/blend/char.blend'))
G=json.load(open('film/geo.json'))[sink];H0=G['Hrim']
rig=bpy.data.objects['Human.rig'];body=bpy.data.objects['Human'];suit=bpy.data.objects['male_elegantsuit01']
up=lambda:bpy.context.view_layer.update()
rb=lambda n:rig.data.bones[n]
# --- push the sleeves up 80 mm above the wrist crease (rest pose), as in the study
CUFF=.078
for s in 'LR':
    W=rb('wrist.'+s).head_local.copy();E=rb('lowerarm01.'+s).head_local.copy();ax=(E-W);L=ax.length;ax/=L
    g=[suit.vertex_groups[n+s].index for n in('lowerarm02.',)]+[suit.vertex_groups['lowerarm01.'+s].index]
    sg=1 if s=='L' else -1;lo=9
    zone=[v for v in suit.data.vertices if v.co.x*sg>.3 and (v.co-E).dot(-ax)>-.02 and v.co.z>.9]
    for v in zone:lo=min(lo,(v.co-W).dot(ax))
    for v in zone:
        t=(v.co-W).dot(ax);f=min(max((t-lo)/(L*.98-lo),0),1);n=lo+(CUFF-lo)*(1-f)+t-lo-(0)
        n=CUFF+(L*.98-CUFF)*f if t<L*.98 else t
        r=v.co-(W+ax*t);k=1+.10*math.exp(-((f)/.3)**2)*0+.05*(1-f)
        fold=.0028*math.sin(n*210+3*math.atan2(r.y,r.z))*min(1,max(0,(n-CUFF-.015)/.03))*(1-f*.6)
        v.co=W+ax*n+r*(k)+r.normalized()*fold
        if t<L*.5:
            for q in list(v.groups):
                if q.group not in g:suit.vertex_groups[q.group].remove([v.index])
            suit.vertex_groups['lowerarm02.'+s].add([v.index],1.0 if f<.4 else .5,'REPLACE')
    # unhide the forearm skin the sleeve no longer covers
    dg=body.vertex_groups['Delete.male_elegantsuit01']
    dg.remove([v.index for v in body.data.vertices if v.co.x*sg>.3 and -.02<(v.co-W).dot(ax)<CUFF+.10 and ((v.co-W)-ax*(v.co-W).dot(ax)).length<.09])
suit.data.update()
for m in body.modifiers:
    if m.type=='SUBSURF':m.levels=m.render_levels=1
SC=1.035
rig.rotation_euler=(0,0,math.pi);rig.scale=(SC,)*3;up()
def pb(n):return rig.pose.bones[n]
def rotw(n,q,piv=None): # rotate bone in world space about its head
    W=rig.matrix_world;p=W@pb(n).head if piv is None else piv
    m=M.Translation(p)@q.to_matrix().to_4x4()@M.Translation(-p)@(W@pb(n).matrix);pb(n).matrix=W.inverted()@m;up()
wh=lambda n:rig.matrix_world@pb(n).head
POSES={};up3=V((0,0,1))
def store(k):POSES[k]=dict(loc=list(rig.location),bones={p.name:[*p.matrix_basis.to_quaternion(),*p.matrix_basis.to_translation()] for p in rig.pose.bones})
