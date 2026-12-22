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
def setpose(kind):
    for p in rig.pose.bones:p.matrix_basis=M.Identity(4)
    rig.location=(0,0,0);up()
    lean=G['lean']+.10 if kind=='wash' else .03
    for n,f in [('spine05',.35),('spine04',.2),('spine03',.2),('spine02',.15),('spine01',.10)]:rotw(n,Q((1,0,0),-lean*f))
    for n in('neck01','neck02'):rotw(n,Q((1,0,0),-.06))
    rotw('head',Q((1,0,0),-.10 if kind=='wash' else .10))
    o=V(G['o']);j=V(G['j']);A=G['arm'];up3=V((0,0,1))
    # solver posture -> hand frames, stacked palm to palm
    c=(V(A[0]['H'])+V(A[1]['H']))/2+up3*H0
    d=[(V(A[k]['u'])*.55+V(A[k]['hu'])*.45+V((0,.22,.30))).normalized() for k in(0,1)]
    n=d[0].cross(d[1]);n=n if n.z>0 else -n;n.normalize()
    sh=[wh('upperarm01.'+s) for s in 'RL'] # +x is the character's right hand when he faces +y
    S=(sh[0]+sh[1])/2;tgt_y=(G['yc']-.200) if kind=='wash' else -.16+(.08 if sink=='reject' else 0)
    rig.location.y+=tgt_y-S.y;up()
    def frame(a,b):x=a.normalized();z=(b-x*b.dot(x)).normalized();return M((x,z.cross(x),z)).transposed()
    reach=[]
    if kind=='raise':n=V((0,0,1))
    for k,s in ((0,'R'),(1,'L')):
        s_='.'+s;sg=1 if k==0 else -1
        palm=n*(-1 if k==0 else 1)          # direction the palm faces
        W=c+n*(.0185 if k==0 else -.0185)-d[k]*.074
        if kind=='raise':
            W=V((sg*.150,.075,H0+.345));d[k]=V((-sg*.28,.80,-.42)).normalized();palm=V((-sg*.15,-.35,-1)).normalized()
        S=wh('upperarm01'+s_);E0=wh('lowerarm01'+s_);W0=wh('wrist'+s_);L1=(E0-S).length;L2=(W0-E0).length
        D=(W-S).length;reach.append((round(D,3),round(L1+L2,3)));D=min(D,.995*(L1+L2));e=(W-S).normalized();a=(L1*L1-L2*L2+D*D)/(2*D);h=math.sqrt(max(L1*L1-a*a,0))
        pole=V((sg*.9,-.35,-1)) if kind=='wash' else V((sg*.55,-.25,-1));pd=(pole-e*pole.dot(e)).normalized();E=S+e*a+pd*h
        rotw('upperarm01'+s_,(E0-S).rotation_difference(E-S));
        W0=wh('wrist'+s_);E1=wh('lowerarm01'+s_);rotw('lowerarm01'+s_,(W0-E1).rotation_difference(W-E1))
        def hand():
            w=wh('wrist'+s_);f=wh('finger3-1'+s_)-w;l=wh('finger2-1'+s_)-wh('finger5-1'+s_)   # toward index
            pn=f.cross(l)*(1 if s=='R' else -1);return f,pn
        # sign of the palm normal checked against the finger curl direction
        f,pn=hand();curl=(wh('finger3-3'+s_)-wh('finger3-1'+s_)).normalized();pn=pn if (curl-f.normalized()*curl.dot(f.normalized())).dot(pn)>0 else -pn
        R=frame(d[k],palm)@frame(f,pn).inverted();q=R.to_quaternion()
        ax=(wh('wrist'+s_)-wh('lowerarm01'+s_)).normalized();tw=2*math.atan2(V((q.x,q.y,q.z)).dot(ax),q.w)
        tw=(tw+math.pi)%(2*math.pi)-math.pi
        rotw('lowerarm01'+s_,Q(ax,tw*.3));rotw('lowerarm02'+s_,Q(ax,tw*.4))
        f2,pn2=hand();sgn=1 if (pn2.dot(pn2)>0) else 1
        f,pnx=hand();pn=pnx*(1 if hand()[1].dot(pnx)>0 else -1)
        # recompute sign the same way
        curl=(wh('finger3-3'+s_)-wh('finger3-1'+s_)).normalized();pn=pn if (curl-f.normalized()*curl.dot(f.normalized())).dot(pn)>0 else -pn
        rotw('wrist'+s_,(frame(d[k],palm)@frame(f,pn).inverted()).to_quaternion())
        lat=d[k].cross(palm).normalized()
        for fi in range(2,6):
            for jn,a in((1,.02 if k else .05),(2,.10),(3,.10)):rotw(f'finger{fi}-{jn}{s_}',Q(lat,a*(1+.12*(fi-2))))
        cx=wh('finger3-1'+s_)
        # close fingers together
        for fi,a in((2,-.05),(4,.05),(5,.10)):
            t=(wh('finger3-1'+s_)-wh(f'finger{fi}-1{s_}')).normalized();rotw(f'finger{fi}-1{s_}',Q(d[k].cross(t).normalized(),.11 if fi!=5 else .19))
        rotw('finger1-1'+s_,Q(d[k].cross((cx-wh('finger1-1'+s_)).normalized()).normalized(),.25))
    store(kind);return reach,lean,c,A
setpose('raise')
reach,lean,c,A=setpose('wash')
json.dump(POSES,open(f'film/sim/{sink}.pose.json','w'))
print('REACH',reach,'lean',lean);
print('WR',[[round(x,3) for x in wh('wrist'+q)-up3*H0] for q in('.R','.L')],'EL',[[round(x,3) for x in wh('lowerarm01'+q)-up3*H0] for q in('.R','.L')],'SOLVER W',A[0]['W'],A[1]['W'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'film/blend/man_{sink}.blend'))
if sdf:
    dg=bpy.context.evaluated_depsgraph_get()
    for m in body.modifiers:
        if m.name.startswith('Delete.'):m.show_viewport=False
    up();dg.update()
    def tree(ob):
        e=ob.evaluated_get(dg);me=e.to_mesh();mw=ob.matrix_world;v=[mw@q.co-up3*H0 for q in me.vertices];p=[tuple(q.vertices) for q in me.polygons];t=BVHTree.FromPolygons(v,p);co=np.array([tuple(q) for q in v]);e.to_mesh_clear();return t,co
    tb,cb=tree(body);ts,cs=tree(suit)
    dx=.0035;lo=np.array([-.26,.0,-.16]);hi=np.array([.26,.36,.34]);N=((hi-lo)/dx).astype(int)+1
    F=np.full(N[::-1],.05,np.float32);near=cb[(cb>lo-.05).all(1)&(cb<hi+.05).all(1)];near=np.r_[near,cs[(cs>lo-.05).all(1)&(cs<hi+.05).all(1)]]
    # only evaluate cells close to the arms
    occ=np.zeros(((N//10)+2)[::-1],bool);ci=((near-lo)/dx/10).astype(int)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for cc in(-1,0,1):
                i=np.clip(ci+[a,b,cc],0,N//10+1);occ[i[:,2],i[:,1],i[:,0]]=True
    K=np.argwhere(np.repeat(np.repeat(np.repeat(occ,10,0),10,1),10,2)[:N[2],:N[1],:N[0]]);print('cells',len(K),N)
    fb,fs=tb.find_nearest,ts.find_nearest
    for kz,ky,kx in K:
        p=V((lo[0]+kx*dx,lo[1]+ky*dx,lo[2]+kz*dx));q,nn,_,r=fb(p,.05);b=.05 if q is None else (r if (p-q).dot(nn)>0 else -r)
        q,nn,_,r=fs(p,.03);b2=.05 if q is None else r-.0015
        F[kz,ky,kx]=min(b,b2)
    with open(f'film/sim/{sink}.arm','wb') as f:np.array(N,np.int32).tofile(f);np.array([*lo,dx],np.float32).tofile(f);F.tofile(f)
    print('SDF',F.min(),(F<0).mean())
