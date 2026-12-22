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
# ---- S1 the droplet
def s1():
    cycles(8,bounces=6,thr=.06);bathroom('classic');m=man('classic');bpy.data.objects['wallF'].visible_camera=False;idle(m,0);setwet(m,extra=[])
    fl=pickle.load(open('film/sim/flights.pkl','rb'))[45385][:,1:4];me=bpy.data.meshes.new('drop');import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1);bm.to_mesh(me);bm.free();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));d=link(bpy.data.objects.new('drop',me));me.materials.append(glassw())
    b=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',b);b=b.reshape(-1,3).copy();c=cam((0,0,1),(0,1,1),60);area((-.35,.42,1.25),(-.14,.2,.95),1.6,.18,(1,.95,.9))
    co=m['wash_co'];up=V((0,0,1));end=V(fl[-1]);i=np.argmin(((co-np.array(end))**2).sum(1));hit=V(co[i]);n=len(fl)
    def pos(u):x=min(max(u,0),1)*(n-1);i=min(int(x),n-2);a=x-i;P=V(fl[i])*(1-a)+V(fl[i+1])*a;return P+(hit-end)*u**4+V((0,0,H0))
    hitk=78
    def f(k):
        u=.16+.84*(k/hitk)**.95;p=pos(u);tq=k*DT/11.;R=.0021;w=math.sqrt(8*.072/(1000*R**3));amp=.17*math.exp(-k*.006)*math.cos(w*tq*1.0)+.05*math.sin(w*1.94*tq);ax=V((.3,.5,.8)).normalized();ct=b@np.array(ax);rr=R*(1+amp*.5*(3*ct**2-1)+.03*np.sin(3.3*w*tq)*.5*(5*ct**3-3*ct));vel=(pos(min(u+.02,1))-pos(u-.02)).normalized()
        me.vertices.foreach_set('co',(b*rr[:,None]).astype(np.float32).ravel());me.update();d.location=p;d.hide_render=k>=hitk
        s=sm(0,hitk,k);side=V((-.20,.95,.16)).normalized();off=(side*(.030+.036*s)-vel*(.012+.012*s)+V((0,0,.006))) ;cp=p+off
        if k>=hitk:
            g=(k-hitk+1);p=hit+V((0,0,H0));cp=p+side*(.066+.03*sm(hitk,93,k))-(pos(1)-pos(.96)).normalized()*.024+V((0,0,.006));setwet(m,extra=[hit]*1,gain=14*min(1,g/7),sig=.0040+.0075*(1-math.exp(-g/6)))
            # crown of secondary droplets
            r_=random.Random(5);X=[];nr=(p-V((p.x*.9,p.y-.05,p.z-.02))).normalized()
            for q in range(46):
                v=(side*r_.uniform(.2,.9)+V((r_.uniform(-1,1),r_.uniform(-1,1),r_.uniform(-.6,1)))*.75)*.42;tt=g/24/9;X.append(p+v*tt-V((0,0,4.9*tt*tt))-V((0,0,H0)))
            Rr=np.array([r_.uniform(.00012,.0006) for _ in X]);wmesh(blobs(X,Rr*max(0,1-g/34)),'crown')
        tg=p+vel*.0015*(1-s);setcam(c,cp,tg,46,p,20,roll=.10*(1-s),k=k,shake=.0006);ANCH['drop']=tuple(p);ANCH['cuff']=tuple(hit+V((0,0,H0)))
    return f
def blobs(X,Rr):
    import bmesh
    if not hasattr(blobs,'b'):bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);blobs.b=(np.array([tuple(v.co) for v in bm.verts],np.float32),np.array([[v.index for v in f.verts] for f in bm.faces],np.int32))
    v,t=blobs.b;X=np.array([tuple(q) for q in X],np.float32);return ((X[:,None]+v[None]*np.asarray(Rr,np.float32)[:,None,None]).reshape(-1,3),(t[None]+(np.arange(len(X))*len(v))[:,None,None]).reshape(-1,3).astype(np.int32))
# ---- S2 the problem
def s2a():
    cycles(7,bounces=6,thr=.06);bathroom('classic');m=man('classic');bpy.data.objects['wallF'].visible_camera=False;boxm('ext',(-1.7,.597,H0-.0185-.034),(1.7,1.7,H0-.0185+.0003),bpy.data.materials['marble'],0);S=Sim('classic',.0016);c=cam((0,0,1),(0,1,1),35);bpy.data.objects['wallF'].location.y+=1.15
    def f(k):
        fr=52+k*2.1;setwet(m,fr,gain=5);wmesh(surf2(S,int(fr),fr%1));idle(m,k,head=(-.02,0,0));t=sm(0,86,k)
        setcam(c,mix((.74,1.12,1.36),(.50,.88,1.26),t),mix((.0,.05,1.13),(.0,.10,1.06),t),27,(0,.06,1.05),3.2,shake=.004,k=k)
    return f
def drips(m,k,seed=2,n=14,vis=1):
    # drops leaving the fingertips under gravity
    r=m['rig'];W=r.matrix_world;X=[];R=[];g=random.Random(seed);tips=[W@r.pose.bones[f'finger{i}-3.{s}'].tail for i in(2,3,4,5) for s in'LR']
    for i in range(n):
        T=g.uniform(14,30);ph=g.uniform(0,T);tt=((k+ph)%T)/24;p=tips[i%len(tips)]-V((0,0,.003));grow=min(tt/.25,1);z=0 if tt<.25 else 4.9*(tt-.25)**2;X.append(p-V((0,0,z+H0)));R.append(.0023*grow**.5*(1 if i<n*vis else 0))
    return blobs(X,R)
def s2b():
    cycles(7,bounces=6,thr=.06);bathroom('classic');m=man('classic');bpy.data.objects['wallF'].visible_camera=False;setwet(m,gain=16);c=cam((0,0,1),(0,1,1),35);area((.40,.75,1.98),(0,-.1,1.55),4.5,.28,(1,.93,.85))
    def f(k):
        t=sm(0,15,k);e=1-t;lookup=sm(16,27,k);bl=max(0,1-abs(k-44)/2.6)+max(0,1-abs(k-24)/2.4);cl=mix((.20,.95,1.52),(.13,.80,1.58),sm(0,72,k))
        idle(m,k,'wash','raise',t,head=(-.38*(1-lookup)*t+.03*sm(50,60,k),.10*(1-lookup),.05*sm(50,62,k)),blink=min(bl,1),brow=.9*sm(48,56,k),frown=1.2*sm(28,40,k),eyes=cl if k>20 else None);wmesh(drips(m,k,vis=min(1,t+.2)))
        setcam(c,cl,mix((0,-.05,1.36),(0,-.05,1.435),sm(8,60,k)),mix((25,0,0),(29.5,0,0),sm(8,72,k))[0],(0,-.03,1.45),3.5,shake=.003,k=k)
    return f
# ---- S3 reality dissolves into the solver
def reveal(m,vals,rad,ins='transparent',swap=False,edge=2.5):
    t=m.node_tree;o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]
    if not o.inputs[0].links:return
    src=o.inputs[0].links[0].from_socket;g=nd(m,'ShaderNodeNewGeometry');d=nd(m,'ShaderNodeVectorMath',operation='DISTANCE');d.inputs[1].default_value=(0,.17,.93);lk(m,g.outputs[0],d.inputs[0]);v=nd(m,'ShaderNodeValue');vals.append(v);wb=nd(m,'ShaderNodeTexNoise',Scale=7.);lk(m,g.outputs[0],wb.inputs[0]);ad=nd(m,'ShaderNodeMath',operation='MULTIPLY_ADD');ad.inputs[1].default_value=.12;lk(m,wb.outputs[0],ad.inputs[0]);lk(m,d.outputs['Value'],ad.inputs[2]);D=ad.outputs[0]
    gt=nd(m,'ShaderNodeMath',operation='GREATER_THAN');lk(m,D,gt.inputs[0]);lk(m,v.outputs[0],gt.inputs[1]);x=nd(m,'ShaderNodeMixShader');lk(m,gt.outputs[0],x.inputs[0])
    if ins=='holo':
        lw=nd(m,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;pw=nd(m,'ShaderNodeMath',operation='POWER');pw.inputs[1].default_value=2.2;lk(m,lw.outputs[1],pw.inputs[0]);e=nd(m,'ShaderNodeEmission');e.inputs[0].default_value=(.1,.55,.9,1);tr=nd(m,'ShaderNodeBsdfTransparent');q=nd(m,'ShaderNodeMixShader');ma=nd(m,'ShaderNodeMath',operation='ADD');ma.inputs[1].default_value=.03;lk(m,pw.outputs[0],ma.inputs[0]);lk(m,ma.outputs[0],q.inputs[0]);lk(m,tr.outputs[0],q.inputs[1]);lk(m,e.outputs[0],q.inputs[2]);inside=q.outputs[0]
    else:inside=nd(m,'ShaderNodeBsdfTransparent').outputs[0]
    if swap:lk(m,src,x.inputs[1]);lk(m,inside,x.inputs[2])
    else:lk(m,inside,x.inputs[1]);lk(m,src,x.inputs[2])
    if edge:
        s=nd(m,'ShaderNodeMath',operation='SUBTRACT');lk(m,D,s.inputs[0]);lk(m,v.outputs[0],s.inputs[1]);a=nd(m,'ShaderNodeMath',operation='ABSOLUTE');lk(m,s.outputs[0],a.inputs[0]);l=nd(m,'ShaderNodeMath',operation='LESS_THAN');l.inputs[1].default_value=.0045;lk(m,a.outputs[0],l.inputs[0]);e2=nd(m,'ShaderNodeEmission');e2.inputs[0].default_value=(.10,.85,1,1);e2.inputs[1].default_value=edge;y=nd(m,'ShaderNodeMixShader');lk(m,l.outputs[0],y.inputs[0]);lk(m,x.outputs[0],y.inputs[1]);lk(m,e2.outputs[0],y.inputs[2]);lk(m,y.outputs[0],o.inputs[0])
    else:lk(m,x.outputs[0],o.inputs[0])
BOX=[(-.30,-.02,-.17),(.30,-.02,-.17),(.30,.45,-.17),(-.30,.45,-.17),(-.30,-.02,.30),(.30,-.02,.30),(.30,.45,.30),(-.30,.45,.30)]
def dombox(m):return line([[BOX[a],BOX[b]] for a,b in((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7))],.0008,m,'dom',loc=(0,0,H0))
def s3():
    cycles(7,bounces=6,thr=.06);bathroom('classic');m=man('classic');bpy.data.objects['wallF'].visible_camera=False;setwet(m,170,gain=5);S=Sim('classic',.0016);P,_=S.raw(170);wmesh(surf2(S,170));points(P[:,:3],speedcol(P[:,3:6]),.0010);dl=dombox(emis('dome',(.1,.6,.9),1.5));vals=[]
    man_m={s.material.name for o in m.values() if isinstance(o,bpy.types.Object) and o.type=='MESH' for s in o.material_slots if s.material}
    for a in list(bpy.data.materials):
        if not a.use_nodes or a.name in('porcelain','chrome','dome') or a.users==0:continue
        reveal(a,vals,0,'holo' if a.name in man_m else 'transparent',swap=a.name=='pcl',edge=0 if a.name in('pcl','water','hairm') or a.name in man_m else 3.)
    w=C().world.node_tree;lp=w.nodes.new('ShaderNodeLightPath');b=w.nodes['Background'];b2=w.nodes.new('ShaderNodeBackground');b2.inputs[0].default_value=(.006,.010,.018,1);x=w.nodes.new('ShaderNodeMixShader');w.links.new(lp.outputs[0],x.inputs[0]);w.links.new(b.outputs[0],x.inputs[1]);w.links.new(b2.outputs[0],x.inputs[2]);w.links.new(x.outputs[0],w.nodes['World Output'].inputs[0]);C().cycles.transparent_max_bounces=24
    c=cam((0,0,1),(0,1,1),35);area((.5,1.2,1.9),(0,0,1.35),9,.5,(1,.93,.85))
    for l in[o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='POINT']:l['e']=l.data.energy
    def f(k):
        R=.02+3.6*max(0,(k-14)/47)**2.1;[setattr(v.outputs[0],'default_value',R if k>10 else -1) for v in vals];dl.hide_render=k<26
        for l in bpy.data.objects:
            if l.type=='LIGHT' and l.data.type=='POINT':l.data.energy=l['e']*(1-sm(35,58,k))
        a=math.radians(62-118*sm(0,64,k)*.62);rr=.86-.10*sm(0,60,k);setcam(c,(rr*math.cos(a),.17+rr*math.sin(a),1.30-.08*sm(0,60,k)),(0,.12,.965),34,(0,.17,.95),6 if k<40 else 11)
    return f
# ---- S4 the culprit
def s4():
    cycles(8,bounces=4,thr=.06);stage(.45);porcelain();chrome();halfsink('film/sim/classic');m=man('classic',hairn=0);holoman(m);S=Sim('classic',.0016);dombox(emis('dome',(.1,.5,.8),.7));area((1.2,.9,2.0),(0,.2,.8),30,.7,(.85,.93,1));area((.6,-1.2,1.4),(0,.2,.8),14,.5,(.4,.7,1));area((-.8,1.4,1.2),(0,.2,.85),14,.4,(1,.75,.5))
    T=[np.array(t,float) for t in np.load('film/sim/classic.tracks.npy',allow_pickle=True)];sel=[t for t in T if t[-1,0]>110 and t[-1,3]>.05 and t[:,1].max()<.05];rnd.shuffle(sel);sel=sel[:95];rm=emis('trk',(1,.055,.012),1.5);c=cam((0,0,1),(0,1,1),35)
    F,fate=S.o,S.fate;red=np.zeros(len(fate),bool);red[(fate==2)|(fate==3)]=True
    def f(k):
        fr=100+k*1.18;P,ID=S.raw(int(fr));X=P[:,:3]+P[:,3:6]*((fr%1)/96);col=speedcol(P[:,3:6]);t=sm(62,80,k);r_=red[ID];keep=(X[:,0]<.04)|r_;col=col*(1-.80*t*(~r_))[:,None];col[r_]=col[r_]*(1-t)+np.array([1,.055,.012])*t*1.4
        rad=np.where(r_,.0010+.0016*t,.0010);points(X[keep],col[keep],rad[keep]);kill('trk')
        L=[[tuple(p[1:4]) for p in q[(q[:,0]<=fr)&(q[:,0]>fr-34)]] for q in sel] if t>0 else [];L=[l for l in L if len(l)>1]
        if L:line(L,.00055*t,rm,'trk',loc=(0,0,H0))
        setwet(m,fr if t>0 else 0,gain=7)
        u=k/148;a=math.radians(4+26*sm(0,1,u));rr=1.02-.16*sm(0,1,u);setcam(c,(rr*math.cos(a),.17+rr*math.sin(a)*1.0,1.02+.10*u),(0,.155,.925+.02*u),42,shake=.002,k=k)
        ANCH.update(rimF=(0,.045,H0),rimB=(0,.385,H0),bot=(0,.215,H0-.15),out=(0,.19,H0+.11),cuffL=(-.09,.06,H0+.15),hand=(0,.18,H0-.01),wall=(0,.375,H0-.05))
    return f
# ---- S5 the search
def s5a():
    cycles(7,bounces=4,thr=.06);world((.010,.016,.026),1);G=json.load(open('film/grid.json'));m=mat('gs',(.8,.8,.8),.14,Coat_Weight=.5);oi=nd(m,'ShaderNodeObjectInfo');lk(m,oi.outputs['Color'],bs(m).inputs['Base Color']);lk(m,oi.outputs['Color'],bs(m).inputs['Emission Color']);bs(m).inputs['Emission Strength'].default_value=.10
    J=np.array([g['J'] if g['J'] is not None else np.nan for g in G],float);best=int(np.nanargmin(J));lo,hi=np.nanpercentile(J,[2,85]);ords=list(range(330));ords.remove(best);mid=7*22+11;ords.insert(mid,best);obs=[];mc=chrome()
    st=np.array([[0,.05,.85,.62],[.25,.10,.45,.85],[.55,.62,.62,.66],[1,.85,.16,.06]])
    for i,g in enumerate(ords):
        x=(i%22-10.5)*.78;y=(i//22-7)*.74;b=fmesh(f'film/sim/grid/{g}.body','g',m);s=fmesh(f'film/sim/grid/{g}.spout','gs',mc);v=J[g];u=np.clip((math.log(v)-math.log(lo))/(math.log(hi)-math.log(lo)),0,1) if v==v else None
        cc=[np.interp(u,st[:,0],st[:,j]) for j in(1,2,3)] if u is not None else (.02,.02,.025)
        for o in(b,s):o.color=(*cc,1);obs.append((o,x,y,g==best,i))
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.55));bpy.context.view_layer.objects.active.data.materials.append(mat('fl',(.008,.011,.017),.2));area((0,3,7),(0,0,0),900,6,(.85,.93,1));area((-9,-6,4),(0,0,0),500,3,(.4,.65,1));sp=area((.4,0,2.6),(.39,.0,0),0,.5,(1,.95,.85));c=cam((0,0,1),(0,1,1),28)
    def f(k):
        for o,x,y,b,i in obs:
            d=math.hypot(x-.39,y+1)*2.1;t=sm(d-1,d+9,k*1.35+1);w=.16*math.sin(max(0,k*.22-d*.35))*math.exp(-max(0,k*1.35-d)/22) if t>0 else 0;up=.42*sm(44,60,k) if b else 0;s=max(t*(1+.35*math.sin(t*3.14)),.001);o.scale=(s,)*3;o.location=(x,y-.2,w+up);o.rotation_mode='XYZ';o.rotation_euler=(0,0,(1-t)*2.2+(sm(44,72,k)*1.2 if b else 0))
        sp.data.energy=60*sm(46,58,k);t=sm(0,72,k);setcam(c,mix((-3.4,5.6,1.15),(.9,1.75,1.35),t),mix((1.4,-1.8,-.3),(.39,.0,.25*sm(40,60,k)),sm(5,60,k)),mix((24,0,0),(36,0,0),t)[0],(.39,.0,.3) if k>36 else (0,.6,0),5.6 if k<36 else 4,roll=.10*(1-t))
        ANCH['best']=(.39,.0,.42*sm(44,60,k))
    return f
def rig_light(e=1,c0=(0,.1,1)):
    area((1.3,1.5,2.5),c0,70*e,.9,(1,.95,.9));area((-1.6,.9,1.9),c0,30*e,.8,(.45,.7,1));area((-.9,-1.6,2.2),c0,55*e,.5,(.5,.8,1));area((1.4,-1.3,2.0),c0,45*e,.4,(1,.72,.45))
def pedestal(n,x=0):
    g=GEO[n];a=g['a']+g['m'];yb=2*(g['b']+g['m']);d=mat('ped',(.018,.021,.027),.30,Coat_Weight=.3);xi=a-.012
    for lo,hi in(((-xi,.012,.0),(xi,.03,H0-.02)),((-xi,yb-.03,0),(xi,yb-.012,H0-.02)),((-xi,.012,0),(-xi+.018,yb-.012,H0-.02)),((xi-.018,.012,0),(xi,yb-.012,H0-.02))):boxm('ped',(lo[0]+x,lo[1],lo[2]),(hi[0]+x,hi[1],hi[2]),d,.002)
def s5b():
    cycles(7,bounces=6,thr=.06);stage(True,.35);porcelain();chrome();sink('reject',H0);pedestal('reject');m=man('reject');setwet(m,extra=[]);rig_light();S=Sim('reject',.0018);c=cam((0,0,1),(0,1,1),35)
    red=mat('stamp',(.75,.015,.01),.28,Coat_Weight=.6);bs(red).inputs['Emission Color'].default_value=(1,.03,.01,1);bs(red).inputs['Emission Strength'].default_value=.55;tx=text('DISQUALIFIED',.115,red,.012,.0015,'stampt');bw,bh=.90,.19;fr=[]
    for lo,hi in(((-bw/2,-bh/2,-.012),(bw/2,-bh/2+.012,.012)),((-bw/2,bh/2-.012,-.012),(bw/2,bh/2,.012)),((-bw/2,-bh/2,-.012),(-bw/2+.012,bh/2,.012)),((bw/2-.012,-bh/2,-.012),(bw/2,bh/2,.012))):fr.append(boxm('stampf',lo,hi,red,.002))
    em=bpy.data.objects.new('stamp',None);link(em)
    for o in(tx,*fr):o.parent=em
    def f(k):
        fr_=36+k*.9;P,_=S.raw(int(fr_));wmesh(S.surf(int(fr_),1.55,fr_%1));up=sm(62,78,k);sh=max(0,1-(k-99)/9)*(k>=99);cl=mix((1.02,.52,1.17),(.50,1.22,1.42),sm(44,80,k));bl=max(0,1-abs(k-72)/2.5)+max(0,1-abs(k-116)/2.5)
        idle(m,k,head=(.62*up,-.10*up,.07*sm(84,94,k)),blink=min(1,bl),brow=.8*sm(82,92,k),frown=.9*up,eyes=cl if k>66 else None)
        setcam(c,cl+V((math.sin(k*9.1),0,math.cos(k*7.7)))*.006*sh,mix((0,.17,.95-.0002*k),(0,.04,1.27),sm(46,80,k)),mix((44,0,0),(31,0,0),sm(46,80,k))[0],mix((0,.18,.93),(0,-.03,1.42),sm(56,76,k)),4)
        bpy.context.view_layer.update();t=(k-94)/5;em.hide_render=k<94
        for o in(tx,*fr):o.hide_render=k<94
        z=max(1,1+1.8*(1-min(t,1))**2);q=c.rotation_quaternion;em.rotation_mode='QUATERNION';em.rotation_quaternion=q@Q((0,0,1),.13+.02*sh*math.sin(k*5));em.location=c.location+q@V((0,-.085,-.72));em.scale=(z*.62,)*3
        ANCH.update(stream=(0,.19,H0+.02),hands=(0,.27,H0-.03))
    return f
# ---- S6 the answer
def s6():
    cycles(8,bounces=5,thr=.06);stage(.42,.45);bs(bpy.data.materials['stagef']).inputs['Specular IOR Level'].default_value=0;porcelain();chrome();area((1.2,.9,2.0),(0,.2,.8),34,.7,(.9,.95,1));area((.7,-1.1,1.4),(0,.2,.8),18,.5,(.35,.65,1));area((-.8,1.4,1.2),(0,.2,.85),18,.4,(1,.75,.5));c=cam((0,0,1),(0,1,1),35);S=Sim('optimal',.0016);m=man('optimal',hairn=0);holoman(m);st={'i':-1};fm=emis('flowl',(.1,.8,1),1.2)
    mans=[o for o in m.values() if isinstance(o,bpy.types.Object) and o.type=='MESH' and not o.hide_render]
    def f(k):
        i=int(round(47*sm(6,46,k)))
        if i!=st['i']:halfsink(f'film/sim/morph/{i}' if i<47 else 'film/sim/optimal');st['i']=i
        t=sm(6,46,k);mt=[a+(b-a)*t for a,b in zip((.17,.15,.045+.17,-10),(.205,.187,.25,16))];ANCH.update(rimF=(0,.045,H0),rimB=(0,.045+2*mt[0],H0),botz=(0,mt[2]+.18*.205*t,H0-mt[1]),outl=(0,.19+(.163-.19)*t,H0+.11+(.138-.11)*t),ang=mt[3],D=mt[1]*1000,B=2*mt[0]*1000)
        w=k>=96
        for o in mans:o.hide_render=not w or 'NOMAN' in os.environ
        if w:
            fr=(k-96)*4.08+8;P,ID=S.raw(int(fr));X=P[:,:3]+P[:,3:6]*((fr%1)/96);kp=X[:,0]<.05;points(X[kp],speedcol(P[kp,3:6]),.00105);setwet(m,fr,gain=7)
        else:points(np.array([[9,9,9]]),np.array([[0,0,0]]),.001)
        u=k/162;a=math.radians(-34+38*sm(0,60,k)+22*sm(88,162,k));rr=.98-.06*sm(0,60,k)+.02*sm(90,162,k);setcam(c,(rr*math.cos(a),.22+rr*math.sin(a),1.12-.10*sm(0,60,k)+.10*sm(90,162,k)),(0,.225,.86+.05*sm(90,120,k)),36,shake=.0015,k=k)
    return f
# ---- S7 the proof
def s7a():
    cycles(7,bounces=6,thr=.06);stage(True,.35);porcelain();chrome();X0=.46;Ms=[];Ss=[]
    for n,x in(('classic',X0),('optimal',-X0)):     # +x is screen left from the mirror side
        for o in sink(n,H0):o.location.x+=x
        pedestal(n,x);m=man(n,hairn=6000);shiftx(m,x);Ms.append(m);Ss.append(Sim(n,.0016))
    rig_light(1.5);area((0,1.9,2.3),(0,0,1.1),45,1.2,(1,.96,.92));c=cam((0,0,1),(0,1,1),35)
    def f(k):
        fr=60+k*2.4
        for m,s,x in zip(Ms,Ss,(X0,-X0)):setwet(m,fr*1.2,gain=11);wmesh(surf2(s,int(fr),fr%1),'water'+s.n,loc=(x,0,H0));idle(m,k,head=(0,0,0))
        t=sm(0,66,k);setcam(c,mix((.25,2.35,1.78),(-.05,1.72,1.58),t),mix((0,.0,1.13),(0,.06,1.06),t),33,(0,.08,1.05),5,shake=.003,k=k);ANCH.update(L=(X0,.05,H0+.02),R=(-X0,.05,H0+.02))
    return f
def s7b():
    cycles(8,bounces=8,thr=.06);stage(.0,.30);bs(bpy.data.materials['stagef']).inputs['Roughness'].default_value=.55;world((.02,.028,.04),1);gl=mat('glass',(1,1,1),0,0,Transmission_Weight=1,IOR=1.47);bs(gl).inputs['Roughness'].default_value=.0;wt=mat('w2',(.55,.86,1.),0,0,Transmission_Weight=1,IOR=1.333);rd=mat('w3',(1.,.42,.30),0,0,Transmission_Weight=1,IOR=1.333);r=.009;H=.125;ink=mat('ink',(.9,.9,.9),.5);bs(ink).inputs['Emission Color'].default_value=(1,1,1,1);bs(ink).inputs['Emission Strength'].default_value=.5
    ml=lambda v:v*1e-6/(math.pi*r*r);W=[]
    for x,mt_,v in((.030,rd,22.7),(-.030,wt,8.1)):
        import bmesh
        prof=[(0,.004),(r+.0012,.004),(r+.0012,H),(r+.0004,H+.001),(r,H),(r,.006),(0,.006)];me=bpy.data.meshes.new('tube');bm=bmesh.new();N=96;rg=[[bm.verts.new((x+p*math.cos(2*math.pi*j/N),p*math.sin(2*math.pi*j/N),z)) for j in range(N)] if p else [bm.verts.new((x,0,z))] for p,z in prof]
        for a,b in zip(rg,rg[1:]):
            for j in range(N):
                q=[a[j%len(a)],a[(j+1)%len(a)],b[(j+1)%len(b)],b[j%len(b)]];q=list(dict.fromkeys(q))
                if len(q)>2:bm.faces.new(q)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();[setattr(p,'use_smooth',True) for p in me.polygons];o=link(bpy.data.objects.new('tube',me));me.materials.append(gl);es=o.modifiers.new('e','EDGE_SPLIT');es.split_angle=.6
        cyl('foot',(x,0,.002),.021,.004,gl,bev=.001)
        for q in range(0,26):
            z=.006+ml(q);w=.0085 if q%5==0 else .0045;P=[(x+(r+.00135)*math.sin(a),(r+.00135)*math.cos(a),z) for a in np.linspace(-w/r*.5-.5,w/r*.5-.5,9)];line([P],.00011 if q%5 else .00017,ink,'tick')
            if q%5==0 and q:t=text(str(q),.0052,ink,.00005,0,'lab');a=-1.35;t.location=(x+(r+.0016)*math.sin(a+.12),(r+.0016)*math.cos(a+.12),z);t.rotation_euler=(math.pi/2,0,math.pi-(a+.12))
        cy=cyl('wat',(x,0,.006),r-.00004,1,mt_,bev=0);W.append((cy,x,v))
    area((.18,.22,.30),(0,0,.05),1.4,.16,(1,.95,.9));area((-.22,-.10,.22),(0,0,.05),1.6,.10,(.5,.8,1));area((.20,-.22,.18),(0,0,.05),1.2,.10,(1,.7,.45));area((.24,-.06,.07),(0,0,.06),.9,.02,(1,.75,.55),.22);area((-.24,-.06,.07),(0,0,.06),.9,.02,(.5,.8,1),.22);bs(rd).inputs['Emission Color'].default_value=(1,.10,.03,1);bs(rd).inputs['Emission Strength'].default_value=.55;bs(wt).inputs['Emission Color'].default_value=(.02,.6,1,1);bs(wt).inputs['Emission Strength'].default_value=.45;boxm('glowb',(-.5,-.62,-.02),(.5,-.60,.5),emis('gb',(.012,.035,.06),1),0);c=cam((0,0,1),(0,1,1),60)
    g=random.Random(1)
    def f(k):
        X=[];R=[]
        for cy,x,v in W:
            q=v*sm(0,52,k)**.9 if k else .01;h=max(ml(q),.0002);cy.scale=(1,1,h);cy.location=(x,0,.006+h/2);ANCH['lev%d'%(0 if x>0 else 1)]=(x,0,.006+h);ANCH['q%d'%(0 if x>0 else 1)]=q
            if k<50:
                for j in range(5 if x>0 else 2):
                    ph=((k*1.0+j*(5.2 if x>0 else 13))%26)/24;z=.17-4.9*(ph*.32)**2*1.0-.05*ph
                    if z>.008+h:X.append((x+.0012*math.sin(j*3),.001*math.cos(j*2),z-H0));R.append(.0019)
        wmesh(blobs(X or [(9,9,9)],R or [.001]));t=sm(0,78,k);a=math.radians(97-14*t);rr=.36-.03*t;setcam(c,(rr*math.cos(a),rr*math.sin(a),.085-.012*t),(0,0,.059),54,(0,.009,.06),9);ANCH['tubL']=(.030,0,0);ANCH['tubR']=(-.030,0,0)
    return f
# ---- S8 glory, briefly
def towelstand(x,y,z):
    br=bpy.data.materials['brass'];cyl('tsb',(x,y,z+.006),.045,.012,br);cyl('tsp',(x,y,z+.21),.0045,.41,br);torus('tsr',(x,y,z+.345),.072,.0042,br,(math.pi/2,0,.35))
def s8a():
    cycles(7,bounces=6,thr=.06);bathroom('optimal');m=man('optimal');bpy.data.objects['wallF'].visible_camera=False;setwet(m,gain=16);c=cam((0,0,1),(0,1,1),35);area((.40,.75,1.98),(0,-.1,1.55),4.5,.28,(1,.93,.85));S=Sim('optimal',.0016)
    def f(k):
        t=sm(2,18,k);cl=mix((.24,1.02,1.40),(.17,.86,1.50),sm(0,48,k));lk_=sm(20,32,k);idle(m,k,'wash','raise',t,head=(-.40*(1-lk_)*t+.05*lk_,-.05*lk_,-.05*lk_),smile=1.6*sm(26,38,k),brow=.5*sm(26,36,k),blink=max(0,1-abs(k-24)/2.4),eyes=cl if k>24 else None)
        wmesh(surf2(S,150+k*2) if t<.02 else drips(m,k,5,12,vis=t));setcam(c,cl,mix((0,-.02,1.28),(0,-.05,1.43),sm(4,40,k)),mix((26,0,0),(30,0,0),sm(4,48,k))[0],(0,-.03,1.42),3.5,shake=.003,k=k)
    return f
def s8b():
    cycles(7,bounces=6,thr=.06);bathroom('optimal');m=man('optimal');bpy.data.objects['wallF'].visible_camera=False;setwet(m,gain=16);area((.40,.75,1.98),(0,-.1,1.55),4.5,.28,(1,.93,.85));RX,RY=.285,.43;towelstand(RX,RY,H0-.0185);c=cam((0,0,1),(0,1,1),35);ring=V((RX,RY,H0-.0185+.345))
    def f(k):
        t=sm(4,15,k);h=sm(34,44,k);cl=V((.47,.98,1.21)).lerp(V((.45,.94,1.20)),k/62);bl=max(0,1-abs(k-30)/2.5)+max(0,1-abs(k-50)/2.5);ey=ring.lerp(cl,h)
        idle(m,k,'raise',head=(-.13*t*(1-h)+.02*h,-.42*t*(1-h)-.22*h,.04*h),smile=1.6*(1-sm(8,18,k)),frown=1.5*sm(12,24,k),brow=1.*sm(36,44,k),blink=min(1,bl),eyes=ey);wmesh(drips(m,k+7,5,14))
        setcam(c,cl,mix((.10,.05,1.355),(.13,.08,1.335),k/62),28,mix((0,-.03,1.45),ring,sm(8,18,k)*(1-sm(32,42,k))),2.2,shake=.002,k=k);ANCH['ring']=tuple(ring)
    return f
SH=[(0,92,s1),(92,178,s2a),(178,250,s2b),(250,312,s3),(312,460,s4),(460,532,s5a),(532,664,s5b),(664,826,s6),(826,892,s7a),(892,970,s7b),(970,1018,s8a),(1018,1080,s8b)]
if __name__=='__main__':
    for a,b,fn in SH:
        fr=[i for i in range(max(a,F0),min(b,F1)) if (i-F0)%ST==0 and not os.path.exists(f'{OUT}/{i:04d}.png')]
        if not fr:continue
        bpy.ops.wm.read_factory_settings(use_empty=True);lib._BV.clear();ANCH.clear();t0=time.time();f=fn();C().render.resolution_percentage=PC;C().cycles.use_light_tree=False;print('OUT',fn.__name__,'setup',round(time.time()-t0,1),flush=True)
        for i in fr:
            t1=time.time();f(i-a);bpy.context.view_layer.update();c=C().camera;dg=bpy.context.evaluated_depsgraph_get();Mx=c.calc_matrix_camera(dg,x=1920,y=1080)@c.matrix_world.inverted();json.dump(dict(M=[list(r) for r in Mx],A={k:(list(v) if hasattr(v,'__len__') else float(v)) for k,v in ANCH.items()}),open(f'film/cam/{i:04d}.json','w'))
            C().cycles.seed=i;C().render.filepath=f'{R}/{OUT}/tmp_{F0}.png';bpy.ops.render.render(write_still=True);os.replace(f'{OUT}/tmp_{F0}.png',f'{OUT}/{i:04d}.png');print('OUT',i,round(time.time()-t1,1),flush=True)
