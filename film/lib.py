import bpy,os,sys,json,math,numpy as np,random
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
R=os.path.abspath('.');GEO=json.load(open('film/geo.json'));H0=.85
C=lambda:bpy.context.scene
def link(o,col=None):(col or C().collection).objects.link(o);return o
def look(o,l,t,roll=0):
    o.location=l;q=(V(t)-V(l)).to_track_quat('-Z','Y');o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Q((0,0,1),roll);return o
def mat(n,col=(.8,.8,.8),rough=.4,metal=0,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for a,v in k.items():b.inputs[a.replace('_',' ')].default_value=v
    return m
def nd(m,t,**k):
    n=m.node_tree.nodes.new(t)
    for a,v in k.items():
        if a[0]=='i' and a[1:].isdigit():n.inputs[int(a[1:])].default_value=v
        elif a in n.inputs:n.inputs[a].default_value=v
        else:setattr(n,a,v)
    return n
def lk(m,a,b):m.node_tree.links.new(a,b)
def bs(m):return m.node_tree.nodes['Principled BSDF']
def emis(n,col,s=1,alpha=1):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;o=t.nodes.new('ShaderNodeOutputMaterial')
    if alpha<1:
        x=t.nodes.new('ShaderNodeMixShader');x.inputs[0].default_value=alpha;tr=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(tr.outputs[0],x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
    else:t.links.new(e.outputs[0],o.inputs[0])
    return m
def fmesh(path,name,m=None):
    d=open(path,'rb').read();nv,ni=np.frombuffer(d,np.int32,2);p=np.frombuffer(d,np.float32,nv*3,8).reshape(-1,3);nr=np.frombuffer(d,np.float32,nv*3,8+nv*12).reshape(-1,3);i=np.frombuffer(d,np.int32,ni,8+nv*24)
    me=bpy.data.meshes.new(name);me.vertices.add(nv);me.vertices.foreach_set('co',p.ravel());me.loops.add(ni);me.loops.foreach_set('vertex_index',i);k=ni//4;me.polygons.add(k);me.polygons.foreach_set('loop_start',np.arange(k)*4);me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',np.ones(k,bool));me.normals_split_custom_set_from_vertices(nr)
    o=link(bpy.data.objects.new(name,me))
    if m:me.materials.append(m)
    return o
def porcelain():
    m=mat('porcelain',(.86,.87,.86),.07,0,Coat_Weight=.6,Coat_Roughness=.02,Subsurface_Weight=.04,Subsurface_Scale=.01);return m
def chrome():return mat('chrome',(.86,.87,.88),.045,1)
def glassw():
    m=mat('water',(1,1,1),0,0,Transmission_Weight=1,IOR=1.333);p=nd(m,'ShaderNodeLightPath');t=nd(m,'ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.97,.985,.985,1);x=nd(m,'ShaderNodeMixShader');a=nd(m,'ShaderNodeMath',operation='MAXIMUM')
    lk(m,p.outputs['Is Shadow Ray'],a.inputs[0]);lk(m,p.outputs['Is Diffuse Ray'],a.inputs[1]);lk(m,a.outputs[0],x.inputs[0]);lk(m,bs(m).outputs[0],x.inputs[1]);lk(m,t.outputs[0],x.inputs[2]);lk(m,x.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]);return m
def sink(n,z=0):
    a=fmesh(f'film/sim/{n}.body',n+'_body',bpy.data.materials.get('porcelain') or porcelain());b=fmesh(f'film/sim/{n}.spout',n+'_spout',bpy.data.materials.get('chrome') or chrome())
    g=GEO[n]
    bpy.ops.mesh.primitive_cylinder_add(radius=.021,depth=.004,vertices=64,location=(0,g['yc']+DR.get(n,0),-g['D']+.0035+z));d=bpy.context.view_layer.objects.active;d.name=n+'_drain';d.data.materials.append(bpy.data.materials['chrome'])
    w=d.modifiers.new('b','BEVEL');w.width=.0015;w.segments=3
    for o in(a,b):o.location.z=z
    return a,b,d
DR={'classic':0,'optimal':.18*.205,'reject':-.0556*.1643}
def area(l,t,e,s,col=(1,1,1),sy=None,vis=False):
    d=bpy.data.lights.new('area','AREA');d.energy=e;d.size=s;d.color=col
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=link(bpy.data.objects.new('area',d));look(o,l,t);o.visible_camera=vis;return o
def world(col=(.02,.025,.03),s=1):
    w=bpy.data.worlds.new('w');C().world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=s;return w
def cam(l,t,lens=50,f=None,fo=None,roll=0):
    c=link(bpy.data.objects.new('cam',bpy.data.cameras.new('cam')));look(c,l,t,roll);c.data.lens=lens;c.data.clip_start=.005;C().camera=c
    if f:c.data.dof.use_dof=True;c.data.dof.aperture_fstop=f;c.data.dof.focus_distance=(V(fo or t)-V(l)).length
    return c
def cycles(samples=48,w=1920,h=1080,bounces=8,thr=.03):
    s=C();s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    c=s.cycles;c.device='GPU';c.samples=samples;c.adaptive_threshold=thr;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True;c.denoising_quality='BALANCED';c.max_bounces=bounces;c.transmission_bounces=bounces;c.glossy_bounces=4;c.diffuse_bounces=3;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=3;c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST';c.transparent_max_bounces=12;c.blur_glossy=.5
    s.render.use_persistent_data=True;r=s.render;r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100;r.fps=24;r.image_settings.file_format='PNG'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
HH={}
def OB(n):return HH[n]
def man(n,dx=0,hairn=9000,lod=1):
    global HH
    f=os.path.abspath(f'film/blend/man_{n}.blend')
    with bpy.data.libraries.load(f,link=False) as(a,b):names=list(a.objects);b.objects=list(a.objects)
    HH={k:o for k,o in zip(names,b.objects)}
    for o in b.objects:link(o)
    su=HH['male_elegantsuit01']
    for k,m in list(HH['Human'].modifiers.items()) if hasattr(HH['Human'].modifiers,'items') else []:pass
    m=su.modifiers.new('sub0','SUBSURF');m.levels=m.render_levels=2
    bpy.context.view_layer.objects.active=su
    for q in list(su.modifiers):
        if q.type=='SUBSURF' and q.name!='sub0':su.modifiers.remove(q)
    with bpy.context.temp_override(object=su,active_object=su):
        bpy.ops.object.modifier_move_to_index(modifier='sub0',index=0);bpy.ops.object.modifier_apply(modifier='sub0')
    b_=HH['Human'];q=b_.modifiers.new('subd','SUBSURF');q.levels=q.render_levels=1
    dress();skin();fix(HH);P=json.load(open(f'film/sim/{n}.pose.json'));rig=HH['Human.rig'];rig.rotation_mode='XYZ'
    M_=dict(HH);M_.update(rig=rig,P=P,n=n,suit=su,body=HH['Human'])
    apply_pose(rig,P,'wash');M_['wash_co']=suitco(M_)
    if hairn:M_['hair']=hair(hairn);attach_hair(rig,M_['hair'])
    if dx:shiftx(M_,dx)
    return M_
def suitco(M_):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=M_['suit'].evaluated_get(dg);me=e.to_mesh();a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);a=a.reshape(-1,3);w=np.array(M_['suit'].matrix_world);e.to_mesh_clear();return (a@w[:3,:3].T+w[:3,3])-np.array([0,0,H0])
def shiftx(M_,dx):M_['dx']=dx;M_['rig'].location.x+=dx;M_['hair'] and attach_hair(M_['rig'],M_['hair'])
def setwet(M_,upto=1e9,gain=8.,n=None,extra=None,sig=.0085):
    me=M_['suit'].data;H=np.load(f"film/sim/{n or M_['n']}.hits.npy") if extra is None else np.zeros((0,5));H=H[H[:,0]<=upto][:,1:4];co=M_['wash_co'];w=np.zeros(len(co))
    if extra is not None:H=np.array(extra,float).reshape(-1,3)
    near=M_.get('near')
    if near is None:
        vg={g.index for g in M_['suit'].vertex_groups if g.name.startswith(('lowerarm','wrist','upperarm02'))};near=M_['near']=np.array([v.index for v in me.vertices if any(g.group in vg and g.weight>.3 for g in v.groups) and co[v.index,2]<.40])
    if len(H):
        H=np.concatenate([co[near][((co[near][None]-h[:,None])**2).sum(2).argmin(1)] for h in np.array_split(H,max(1,len(H)//100))])
        d=((co[near][:,None]-H[None])**2).sum(2);w[near]=1-np.exp(-gain*.35*np.exp(-d/(2*sig**2)).sum(1))
    a=me.attributes.get('wet') or me.attributes.new('wet','FLOAT','POINT');a.data.foreach_set('value',w.astype(np.float32));me.update()
def tex(m):return [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
def dress():
    # suit: mid-grey wool with weave and folds; wetness mask is an attribute 'wet'
    o=OB('male_elegantsuit01');m=o.material_slots[0].material;b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    src=b.inputs['Base Color'].links[0].from_socket
    ms=nd(m,'ShaderNodeSeparateColor',mode='HSV');lk(m,src,ms.inputs[0])
    g=nd(m,'ShaderNodeGamma');lk(m,src,g.inputs[0]);g.inputs[1].default_value=.62
    tint=nd(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');tint.inputs[0].default_value=1;tint.inputs[7].default_value=(.50,.60,.80,1);lk(m,g.outputs[0],tint.inputs[6])
    wet=nd(m,'ShaderNodeAttribute',attribute_name='wet');dk=nd(m,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');dk.inputs[7].default_value=(.10,.115,.15,1);lk(m,wet.outputs[2],dk.inputs[0]);lk(m,tint.outputs[2],dk.inputs[6]);lk(m,dk.outputs[2],b.inputs['Base Color'])
    tc=nd(m,'ShaderNodeTexCoord');wv=nd(m,'ShaderNodeTexNoise',Scale=900.,Detail=3.);lk(m,tc.outputs[3],wv.inputs[0]);bp=nd(m,'ShaderNodeBump',Strength=.25,Distance=.0006);lk(m,wv.outputs[0],bp.inputs['Height'])
    ol=b.inputs['Normal'].links
    if ol:lk(m,ol[0].from_socket,bp.inputs['Normal'])
    lk(m,bp.outputs[0],b.inputs['Normal'])
    mr=nd(m,'ShaderNodeMapRange');mr.inputs[3].default_value=.85;mr.inputs[4].default_value=.28;lk(m,wet.outputs[2],mr.inputs[0]);lk(m,mr.outputs[0],b.inputs['Roughness']);b.inputs['Sheen Weight'].default_value=.06;b.inputs['Specular IOR Level'].default_value=.3
def boxm(n,lo,hi,m,bev=.004,seg=3):
    c=[(a+b)/2 for a,b in zip(lo,hi)];bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.view_layer.objects.active;o.name=n;o.scale=[b-a for a,b in zip(lo,hi)]
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.transform_apply(location=False,scale=True,rotation=False);o.data.materials.append(m)
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.harden_normals=False
        for p in o.data.polygons:p.use_smooth=True
        w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def cyl(n,l,r,h,m,rot=(0,0,0),v=64,bev=.002,r2=None):
    if r2 is None:bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,vertices=v,location=l,rotation=rot)
    else:bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,vertices=v,location=l,rotation=rot)
    o=bpy.context.view_layer.objects.active;o.name=n;o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE'
    return o
def torus(n,l,R_,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_,minor_radius=r,major_segments=96,minor_segments=20,location=l,rotation=rot);o=bpy.context.view_layer.objects.active;o.name=n;o.data.materials.append(m);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
def tiles(n,col,col2,w=.07,h=.21,axis='XZ',rough=.12):
    m=mat(n,col,rough,Coat_Weight=.5,Coat_Roughness=.05);t=nd(m,'ShaderNodeNewGeometry');s=nd(m,'ShaderNodeSeparateXYZ');lk(m,t.outputs[0],s.inputs[0]);c=nd(m,'ShaderNodeCombineXYZ')
    a={'X':0,'Y':1,'Z':2};lk(m,s.outputs[a[axis[0]]],c.inputs[0]);lk(m,s.outputs[a[axis[1]]],c.inputs[1])
    b=nd(m,'ShaderNodeTexBrick',offset=0.,squash=1.);lk(m,c.outputs[0],b.inputs[0]);b.inputs['Scale'].default_value=1;b.inputs['Brick Width'].default_value=w;b.inputs['Row Height'].default_value=h;b.inputs['Mortar Size'].default_value=.0022;b.inputs['Mortar Smooth'].default_value=.35
    b.inputs[1].default_value=(*col,1);b.inputs[2].default_value=(*col2,1);b.inputs[3].default_value=(.45,.44,.41,1);lk(m,b.outputs[0],bs(m).inputs['Base Color'])
    nz=nd(m,'ShaderNodeTexNoise',Scale=9.,Detail=2.);lk(m,c.outputs[0],nz.inputs[0]);bp1=nd(m,'ShaderNodeBump',Strength=.25,Distance=.004);lk(m,nz.outputs[0],bp1.inputs['Height']);bp=nd(m,'ShaderNodeBump',Strength=1.,Distance=.002,invert=True);lk(m,b.outputs[1],bp.inputs['Height']);lk(m,bp1.outputs[0],bp.inputs['Normal']);lk(m,bp.outputs[0],bs(m).inputs['Normal']);return m
def marble(n,base=(.82,.80,.77),vein=(.32,.30,.29),sc=2.2):
    m=mat(n,base,.13,Coat_Weight=.3);g=nd(m,'ShaderNodeNewGeometry');z=nd(m,'ShaderNodeTexNoise',Scale=sc,Detail=9.,Roughness=.62,Distortion=1.4);lk(m,g.outputs[0],z.inputs[0]);r=nd(m,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.46;e.elements[0].color=(*base,1);e.elements[1].position=.54;e.elements[1].color=(*base,1);q=e.elements.new(.5);q.color=(*vein,1);lk(m,z.outputs[0],r.inputs[0]);z2=nd(m,'ShaderNodeTexNoise',Scale=sc*.6,Detail=3.);lk(m,g.outputs[0],z2.inputs[0]);mx=nd(m,'ShaderNodeMix',data_type='RGBA');mx.inputs[6].default_value=(*base,1);lk(m,z2.outputs[0],mx.inputs[0]);lk(m,r.outputs[0],mx.inputs[7]);lk(m,mx.outputs[2],bs(m).inputs['Base Color']);return m
def wood(n,c1=(.055,.030,.016),c2=(.16,.085,.042)):
    m=mat(n,c1,.38);g=nd(m,'ShaderNodeNewGeometry');mp=nd(m,'ShaderNodeMapping');mp.inputs[3].default_value=(14,14,1.1);lk(m,g.outputs[0],mp.inputs[0]);z=nd(m,'ShaderNodeTexNoise',Scale=2.4,Detail=8.,Distortion=.6);lk(m,mp.outputs[0],z.inputs[0]);r=nd(m,'ShaderNodeValToRGB');r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].color=(*c2,1);r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.68;lk(m,z.outputs[0],r.inputs[0]);lk(m,r.outputs[0],bs(m).inputs['Base Color']);return m
def bathroom(n,towel=False):
    g=GEO[n];a=g['a']+g['m'];yb=2*(g['b']+g['m']);z=H0-.0185
    porcelain();chrome();mb=marble('marble');wd=wood('oak');br=mat('brass',(.80,.56,.26),.18,1);wl=tiles('tileg',(.018,.095,.075),(.03,.15,.115));wy=tiles('tilegy',(.018,.095,.075),(.03,.15,.115),axis='YZ')
    pl=mat('plaster',(.62,.52,.42),.9);nz=nd(pl,'ShaderNodeTexNoise',Scale=14.,Detail=8.);bp=nd(pl,'ShaderNodeBump',Strength=.25,Distance=.01);lk(pl,nz.outputs[0],bp.inputs['Height']);lk(pl,bp.outputs[0],bs(pl).inputs['Normal'])
    fl=marble('floor',(.30,.29,.28),(.6,.58,.55),1.4);dk=mat('dark',(.03,.03,.03),.4);wh=mat('white',(.8,.78,.74),.5)
    sink(n,H0)
    # counter ring
    xi,y0,y1=a-.03,.03,yb-.03;X,YF,YB=.95,-.004,.60;import bmesh;bm=bmesh.new()
    o=[bm.verts.new(p) for p in((-X,YF,z),(X,YF,z),(X,YB,z),(-X,YB,z))];i=[bm.verts.new(p) for p in((-xi,y0,z),(xi,y0,z),(xi,y1,z),(-xi,y1,z))]
    for k in range(4):bm.faces.new((o[k],o[(k+1)%4],i[(k+1)%4],i[k]))
    me=bpy.data.meshes.new('ct');bm.to_mesh(me);ct=link(bpy.data.objects.new('counter',me));me.materials.append(mb);s=ct.modifiers.new('s','SOLIDIFY');s.thickness=.034;s.offset=-1;b=ct.modifiers.new('b','BEVEL');b.width=.003;b.segments=3
    for k in range(4):
        x0=-.93+k*.465;boxm('door',(x0+.003,.018,.12),(x0+.462,.036,z-.05),wd,.003);cyl('knob',(x0+(.40 if k%2==0 else .065),.008,z-.12),.011,.022,br,(math.pi/2,0,0))
    boxm('carc',(-.93,.04,.1),(-.29,.6,z-.04),wd,0);boxm('carc',(.29,.04,.1),(.93,.6,z-.04),wd,0)
    boxm('floor',(-3,-3.2,-.05),(3,.7,0),fl,0);boxm('ceil',(-3,-3.2,2.7),(3,.7,2.75),wh,0)
    for nme,lo,hi,m in(('wallF',(-3,.62,0),(3,.7,2.7),wl),('wallB',(-3,-2.45,0),(3,-2.35,1.32),wl),('wallB2',(-3,-2.47,1.32),(3,-2.37,2.7),pl),('wallL',(-1.75,-3,0),(-1.7,.7,1.32),wy),('wallL2',(-1.77,-3,1.32),(-1.72,.7,2.7),pl),('wallR',(1.7,-3,0),(1.75,.7,1.32),wy),('wallR2',(1.72,-3,1.32),(1.77,.7,2.7),pl)):boxm(nme,lo,hi,m,0)
    boxm('rail',(-3,-2.36,1.31),(3,-2.33,1.345),br,.004);boxm('railL',(-1.71,-3,1.31),(-1.68,.7,1.345),br,.004);boxm('railR',(1.68,-3,1.31),(1.71,.7,1.345),br,.004)
    # sconces, picture, shelf props
    gl=emis('glow',(1,.66,.34),14)
    for x in(-1.05,1.05):
        cyl('sc',(x,-2.28,1.86),.05,.22,gl,bev=.02);cyl('sb',(x,-2.31,1.70),.03,.06,br);l=bpy.data.lights.new('p','POINT');l.energy=26;l.color=(1,.70,.42);l.shadow_soft_size=.06;q=link(bpy.data.objects.new('p',l));q.location=(x,-2.12,1.86)
    boxm('frame',(-.33,-2.37,1.52),(.33,-2.34,2.32),br,.006);boxm('art',(-.30,-2.345,1.55),(.30,-2.335,2.29),mat('paper',(.75,.70,.60),.7),0)
    for k,(x,zz,r,c) in enumerate(((-.05,2.02,.13,(.55,.10,.05)),(.08,1.80,.10,(.03,.16,.16)))):cyl('blob',(x,-2.333+k*.001,zz),r,.004,mat('ink%d'%k,c,.7),(math.pi/2,0,0),bev=0)
    # towel ring, deliberately empty
    torus('ring',(-.62,-2.27,1.13),.085,.0055,br,(math.pi/2,0,0));cyl('rm',(-.62,-2.31,1.215),.018,.09,br,(math.pi/2,0,0))
    # soap, cup, plant on the counter
    so=mat('soap',(.35,.16,.05),.05,Transmission_Weight=.75,IOR=1.4);cyl('bottle',(.42,.44,z+.07),.034,.14,so,bev=.012);cyl('neck',(.42,.44,z+.155),.012,.03,dk);cyl('pump',(.42,.44,z+.185),.004,.04,br);boxm('noz',(.375,.434,z+.198),(.43,.446,z+.208),br,.003)
    cyl('cup',(-.46,.46,z+.05),.036,.10,mat('cer',(.72,.60,.50),.35),r2=.040);
    for k,cc in enumerate(((.7,.1,.06),(.05,.25,.35))):
        c=cyl('tb',(-.46+.012*(k*2-1),.46,z+.12),.0042,.19,mat('tb%d'%k,cc,.3),(.18*(k*2-1),.12,0));
    area((0,.45,2.45),(0,-.1,.9),46,.9,(1,.90,.78),.35);area((-1.3,-.4,2.3),(0,.05,1.1),20,.6,(.72,.86,1));area((1.45,-1.6,2.0),(0,-.1,1.3),26,.5,(1,.72,.45));world((.05,.055,.06),1)
def apply_pose(rig,P,kA,kB=None,t=0):
    A=P[kA];B=P[kB or kA]
    rig.location=V(A['loc']).lerp(V(B['loc']),t)
    for n,a in A['bones'].items():
        b=B['bones'][n];p=rig.pose.bones[n];p.rotation_mode='QUATERNION';qa=Q(a[:4]);qb=Q(b[:4]);p.rotation_quaternion=qa.slerp(qb,t) if qa.dot(qb)>=0 else qa.slerp(-qb,t);p.location=V(a[4:]).lerp(V(b[4:]),t)
def rotworld(rig,n,q):
    bpy.context.view_layer.update();W=rig.matrix_world;pb=rig.pose.bones[n];p=W@pb.head;pb.matrix=W.inverted()@(M.Translation(p)@q.to_matrix().to_4x4()@M.Translation(-p)@(W@pb.matrix));bpy.context.view_layer.update()
def face(rig,blink=0,brow=0,frown=0,smile=0,eyes=None):
    X=Q((1,0,0),1)
    for s in 'LR':
        sg=1 if s=='R' else -1
        if blink:rotworld(rig,'orbicularis03.'+s,Q((1,0,0),-.62*blink));rotworld(rig,'orbicularis04.'+s,Q((1,0,0),.12*blink))
        if brow:
            for b in('oculi01.','oculi02.'):rotworld(rig,b+s,Q((1,0,0),.10*brow))
        if smile or frown:rotworld(rig,'risorius03.'+s,Q((0,1,0),-sg*(.10*smile-.10*frown)))
        if eyes is not None:
            W=rig.matrix_world;pb=rig.pose.bones['eye.'+s];d0=(W@pb.tail-W@pb.head).normalized();rotworld(rig,'eye.'+s,d0.rotation_difference((V(eyes)-W@pb.head).normalized()))
def hair(n=9000,col=(.028,.018,.012)):
    # real strands grown off the hair cap, combed along the cap's flow
    cap=OB('short02');me=cap.data;random.seed(4);import bisect
    ps=[p for p in me.polygons];acc=[];t=0
    for p in ps:t+=p.area;acc.append(t)
    top=max(v.co.z for v in me.vertices);cy=sum(v.co.y for v in me.vertices)/len(me.vertices);lo=min(v.co.z for v in me.vertices);sc=(top-lo)
    from mathutils.bvhtree import BVHTree
    bt=BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in ps]);PT=[];L=6
    crown=V((.012,cy+.035,top+.01))
    for _ in range(n):
        p=ps[bisect.bisect(acc,random.random()*t)%len(ps)];vs=[me.vertices[i].co for i in p.vertices];w=[random.random() for _ in vs];s=sum(w);q=sum((v*(k/s) for v,k in zip(vs,w)),V())
        c,nn,_,_=bt.find_nearest(q)
        if (q-V((0,cy,lo+sc*.45))).dot(nn)<0 or (q.z<lo+.34*sc and q.y<cy+.02):continue
        ln=random.uniform(.020,.036);pts=[];x=q-nn*.002;lift=random.uniform(.0005,.0035);dv=None
        for k in range(L):
            pts.append(x);f=(x-crown);f=f-nn*f.dot(nn)
            if x.y<cy-.03:f=f.normalized()+V((.75,0,.25))
            f=(f-nn*f.dot(nn)).normalized()+V((random.uniform(-.13,.13),random.uniform(-.13,.13),random.uniform(-.13,.13)));dv=f if dv is None else dv*.5+f*.5
            y=x+dv.normalized()*ln/(L-1);c,n2,_,_=bt.find_nearest(y);nn=n2 if n2 and n2.dot(nn)>0 else nn;x=(c if c else y)+nn*lift*min(1,(k+1)/2.5)
        PT.append(pts)
    cu=bpy.data.hair_curves.new('hair');cu.add_curves([L]*len(PT));cu.position_data.foreach_set('vector',np.array([[tuple(a) for a in p] for p in PT],np.float32).ravel())
    r=cu.attributes.new('radius','FLOAT','POINT');r.data.foreach_set('value',np.tile(np.linspace(.00011,.00003,L),len(PT)).astype(np.float32))
    o=link(bpy.data.objects.new('hair',cu));m=bpy.data.materials.new('hairm');m.use_nodes=True;t_=m.node_tree;h=t_.nodes.new('ShaderNodeBsdfHairPrincipled');h.inputs['Color'].default_value=(*col,1);h.inputs['Roughness'].default_value=.32;h.inputs['Random Roughness'].default_value=.3;lk(m,h.outputs[0],t_.nodes['Material Output'].inputs[0]);cu.materials.append(m)
    o['cap']=1;return o
def attach_hair(rig,o):
    # cap is rigid with the head bone: follow the bone relative to rest
    bpy.context.view_layer.update();pb=rig.pose.bones['head'];o.matrix_world=rig.matrix_world@pb.matrix@rig.data.bones['head'].matrix_local.inverted()
def skin():
    for s in OB('Human').material_slots:
        m=s.material
        if not m:continue
        for b in [n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']:
            tc=nd(m,'ShaderNodeTexCoord');z=nd(m,'ShaderNodeTexNoise',Scale=520.,Detail=3.);lk(m,tc.outputs[3],z.inputs[0]);z2=nd(m,'ShaderNodeTexVoronoi',Scale=260.);lk(m,tc.outputs[3],z2.inputs[0]);bp=nd(m,'ShaderNodeBump',Strength=.22,Distance=.0005);ad=nd(m,'ShaderNodeMath',operation='ADD');lk(m,z.outputs[0],ad.inputs[0]);lk(m,z2.outputs[0],ad.inputs[1]);lk(m,ad.outputs[0],bp.inputs['Height']);ol=b.inputs['Normal'].links
            if ol:lk(m,ol[0].from_socket,bp.inputs['Normal'])
            lk(m,bp.outputs[0],b.inputs['Normal'])

def fix(h):
    m=h['short02'].material_slots[0].material;b=bs(m);l=b.inputs['Base Color'].links[0];m.node_tree.links.remove(l);b.inputs['Base Color'].default_value=(.012,.008,.006,1);b.inputs['Roughness'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.1
    o=h['short02'];
    e=h['high-poly'].material_slots[0].material;t=tex(e)[0];t.image=bpy.data.images.load(R+'/film/assets_mh/eyes/materials/brownlight_eye.png');b=bs(e);b.inputs['Roughness'].default_value=.06;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.0
    g=nd(e,'ShaderNodeGamma');g.inputs[1].default_value=.95;src=b.inputs['Base Color'].links[0].from_socket;lk(e,src,g.inputs[0]);lk(e,g.outputs[0],b.inputs['Base Color'])
    m=h['eyelashes01'].material_slots[0].material;b=bs(m);m.node_tree.links.remove(b.inputs['Base Color'].links[0]);b.inputs['Base Color'].default_value=(.01,.007,.005,1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0
    for s in h['Human'].material_slots:
        m=s.material
        for n in m.node_tree.nodes if m else []:
            if n.type=='GROUP' and 'SSS strength' in n.inputs:
                n.inputs['SSS strength'].default_value=.10;n.inputs['Roughness'].default_value=.5;n.inputs['colorMixIn'].default_value=(.55,.27,.13,1);n.inputs['colorMixInStrength'].default_value=.20;n.inputs['Pore strength'].default_value=.45;n.inputs['Clearcoat'].default_value=.06
def water(path,name='water',m=None,z=H0):
    d=np.load(path);v=d['v'];t=d['t'];o=bpy.data.objects.get(name);me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(len(t))*3);me.polygons.foreach_set('use_smooth',np.ones(len(t),bool));me.update(calc_edges=True)
    m=m or bpy.data.materials.get('water') or glassw();me.materials.append(m)
    if o:
        old=o.data;o.data=me;bpy.data.meshes.remove(old)
    else:o=link(bpy.data.objects.new(name,me));o.location.z=z
    return o
sys.path.insert(0,R+'/film/pylib')
class Sim:
    def __init__(s,n,dx):
        fp=f'film/sim/{n}.fr';s.d=np.memmap(fp,np.int32,'r',shape=(os.path.getsize(fp)//4,));s.o=[];i=0;s.dx=dx;s.fate=None;s.n=n
        while i<len(s.d):
            k=int(s.d[i])
            if k<0:s.fate=np.fromfile(fp,np.uint8,offset=(i+2)*4)[:int(s.d[i+1])];break
            s.o.append((i+1,k));i+=1+8*k
    def raw(s,f):a,k=s.o[min(max(int(f),0),len(s.o)-1)];r=np.array(s.d[a:a+8*k]).reshape(k,8);return r.view(np.float32)[:,:7],r[:,7]
    def surf(s,f,rr=1.45,sub=0.):
        # sub-frame time: advect by velocity so slow motion is smooth
        import pysplashsurf as ps
        P,_=s.raw(f);X=P[:,:3]+P[:,3:6]*(sub/96.);X=X.astype(np.float32)
        if len(X)<30:return None
        o=ps.reconstruction_pipeline(X,particle_radius=s.dx/2*rr,smoothing_length=2.0,cube_size=.66,iso_surface_threshold=.6,mesh_smoothing_iters=16,mesh_smoothing_weights=True,mesh_cleanup=True,decimate_barnacles=True)
        m=o[0] if isinstance(o,tuple) else o;q=m.mesh;return np.asarray(q.vertices,np.float32),np.asarray(q.triangles,np.int32)
def wmesh(d,name='water',m=None,z=H0,loc=None):
    if d is None:d=(np.zeros((3,3),np.float32),np.array([[0,1,2]],np.int32))
    v,t=d;o=bpy.data.objects.get(name);me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(t.size);me.loops.foreach_set('vertex_index',t.ravel());me.polygons.add(len(t));me.polygons.foreach_set('loop_start',np.arange(len(t))*3);me.polygons.foreach_set('use_smooth',np.ones(len(t),bool));me.update(calc_edges=True)
    me.materials.append(m or bpy.data.materials.get('water') or glassw())
    if o:old=o.data;o.data=me;bpy.data.meshes.remove(old)
    else:o=link(bpy.data.objects.new(name,me));o.location=loc or (0,0,z)
    return o
DES=json.load(open('film/designs.json'))
def _sp(n):
    d=dict(a=.23,b=.17,m=.045,D=.15,n=2.3,p=2,q=3,yd=0,lip=0,fd=0);d.update({k:v for k,v in DES[n].items() if k in d});return d
def Fcav(P,d):
    k=np.maximum(-P[:,2]/d['D'],0);cy=d['m']+d['b']+d['yd']*d['b']*k;s=(np.abs(P[:,0]/d['a'])**d['n']+np.abs((P[:,1]-cy)/d['b'])**d['n']+1e-9)**(1/d['n']);s=s/(1-d['lip']*np.exp(-(k/.14)**2));return s**d['q']+k**d['p']-1
def cavity(P,d):
    e=5e-4;f=Fcav(P,d);g=np.stack([(Fcav(P+np.eye(3)[i]*e,d)-Fcav(P-np.eye(3)[i]*e,d))/(2*e) for i in range(3)],1);G=np.linalg.norm(g,axis=1);return f/np.maximum(G,1.5),g/np.maximum(G,1e-6)[:,None]
def _rec(X,r,sm,it,cube=.66):
    import pysplashsurf as ps
    o=ps.reconstruction_pipeline(X.astype(np.float32),particle_radius=float(r),smoothing_length=sm,cube_size=cube,iso_surface_threshold=.6,mesh_smoothing_iters=it,mesh_smoothing_weights=True,mesh_cleanup=True,decimate_barnacles=True);m=o[0] if isinstance(o,tuple) else o;q=m.mesh;return np.asarray(q.vertices,np.float32),np.asarray(q.triangles,np.int32)
def surf2(S,f,sub=0.,keep=None):
    P,_=S.raw(f);X=P[:,:3]+P[:,3:6]*(sub/96.)
    if keep is not None:X=X[keep(X)]
    if len(X)<40:return None
    d=_sp(S.n);c,g=cavity(X.astype(np.float64),d);film=(c>-.0034)&(X[:,2]<-.004);out=[]
    if film.sum()>40:
        Y=X[film]+g[film]*np.clip(-.0002-c[film],0,.0011)[:,None];out.append(_rec(Y,S.dx/2*2.5,2.0,30,.5))
    if (~film).sum()>40:out.append(_rec(X[~film],S.dx/2*1.45,2.,16))
    if len(out)==1:return out[0]
    return np.concatenate([out[0][0],out[1][0]]),np.concatenate([out[0][1],out[1][1]+len(out[0][0])])
_BV={}
def bowl(n):
    if n not in _BV:
        d=open(f'film/sim/{n}.body','rb').read();nv,ni=np.frombuffer(d,np.int32,2);p=np.frombuffer(d,np.float32,nv*3,8).reshape(-1,3);nr=np.frombuffer(d,np.float32,nv*3,8+nv*12).reshape(-1,3);q=np.frombuffer(d,np.int32,ni,8+nv*24).reshape(-1,4)
        c,_=cavity(p.astype(float),_sp(n));ok=(c>-.0015)&(c<.0012)&(p[:,2]<-.0015);f=q[ok[q].all(1)];u,inv=np.unique(f,return_inverse=True);_BV[n]=(p[u].copy(),nr[u].copy(),inv.reshape(-1,4))
    return _BV[n]
def _blur(a,s):
    r=int(3*s+.5);k=np.exp(-.5*(np.arange(-r,r+1)/s)**2);k/=k.sum()
    for ax in range(3):
        o=np.zeros_like(a);n=a.shape[ax]
        for i,w in enumerate(k):
            j=i-r;sl=[slice(None)]*3;sr=[slice(None)]*3
            if j>=0:sl[ax]=slice(j,None);sr[ax]=slice(0,n-j)
            else:sl[ax]=slice(0,n+j);sr[ax]=slice(-j,None)
            o[tuple(sl)]+=w*a[tuple(sr)]
        a=o
    return a
def filmsheet(n,X,dx,sig=.0032,gain=1.15,mn=.00009):
    p,nr,q=bowl(n);vx=.0018;lo=p.min(0)-.012;N=((p.max(0)+.012-lo)/vx).astype(int)+2;i=((X-lo)/vx).round().astype(int);ok=((i>=0)&(i<N)).all(1);i=i[ok]
    g=np.bincount(i[:,0]*N[1]*N[2]+i[:,1]*N[2]+i[:,2],minlength=int(np.prod(N))).astype(np.float32).reshape(N)*(dx**3/vx**3);g=_blur(g,sig/vx)
    u=(p-lo)/vx;b=u.astype(int);t=u-b;h=0
    for a in range(8):
        o=np.array([a&1,a>>1&1,a>>2]);w=np.prod(np.where(o,t,1-t),1);h=h+w*g[tuple((b+o).T)]
    h=h*sig*math.sqrt(2*math.pi)*gain;f=q[(h[q]>mn).all(1)];us,inv=np.unique(f,return_inverse=True);inv=inv.reshape(-1,4);v=p[us]+nr[us]*(h[us]-mn*.8)[:,None]
    return v.astype(np.float32),np.concatenate([inv[:,[0,1,2]],inv[:,[0,2,3]]]).astype(np.int32)
def surf2(S,f,sub=0.,keep=None):
    P,_=S.raw(f);X=P[:,:3]+P[:,3:6]*(sub/96.)
    if keep is not None:X=X[keep(X)]
    if len(X)<40:return None
    d=_sp(S.n);c,g=cavity(X.astype(np.float64),d);film=(c>-.0105)&(X[:,2]<-.006)&((P if keep is None else P[keep(P[:,:3]+P[:,3:6]*(sub/96.))])[:,3:6]*g).sum(1).__gt__(-.55);out=[]
    if film.sum()>40:out.append(filmsheet(S.n,X[film]-g[film]*c[film][:,None],S.dx))
    if (~film).sum()>40:out.append(_rec(X[~film],S.dx/2*1.45,2.,16))
    if len(out)==1:return out[0]
    return np.concatenate([out[0][0],out[1][0]]),np.concatenate([out[0][1],out[1][1]+len(out[0][0])])
_AR={}
def armd(n,X):
    if n not in _AR:
        d=open(f'film/sim/{n}.arm','rb').read();N=np.frombuffer(d,np.int32,3);b=np.frombuffer(d,np.float32,4,12);_AR[n]=(N,b,np.frombuffer(d,np.float32,int(np.prod(N)),28).reshape(N[::-1]))
    N,b,F=_AR[n];i=np.round((X-b[:3])/b[3]).astype(int);ok=((i>=0)&(i<N)).all(1);o=np.full(len(X),.05,np.float32);j=i[ok];o[ok]=F[j[:,2],j[:,1],j[:,0]];return o
def surf2(S,f,sub=0.,mist=.10,arms=True,rr=1.45):
    P,ID=S.raw(f);X=(P[:,:3]+P[:,3:6]*(sub/96.)).astype(np.float64)
    if len(X)<40:return None
    d=_sp(S.n);c,g=cavity(X,d);o=np.array(GEO[S.n]['o']);j=np.array(GEO[S.n]['j'])
    inb=(X[:,2]<-.012)&(c<0);hand=armd(S.n,X)<.0065
    r=X-o;tt=np.clip((r*j).sum(1),0,None);jet=(np.linalg.norm(r-tt[:,None]*j,axis=1)<.012)&(tt<.14)
    rnd=((ID.astype(np.int64)*2654435761)%1000)/1000.
    film=inb&~hand&~jet&((c>-.0105)|(rnd>mist));out=[]
    if film.sum()>40:out.append(filmsheet(S.n,X[film]-g[film]*c[film][:,None],S.dx,sig=.0045))
    if (~film).sum()>40:out.append(_rec(X[~film],S.dx/2*rr,2.,16))
    if len(out)==1:return out[0]
    return np.concatenate([out[0][0],out[1][0]]),np.concatenate([out[0][1],out[1][1]+len(out[0][0])])

# ---------- simulation-world kit
def attr(m,n):return nd(m,'ShaderNodeAttribute',attribute_name=n)
def pmat(s=1.0):
    m=bpy.data.materials.get('pcl')
    if m:return m
    m=bpy.data.materials.new('pcl');m.use_nodes=True;t=m.node_tree;t.nodes.clear();a=attr(m,'col');e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=s;d=t.nodes.new('ShaderNodeBsdfDiffuse');x=t.nodes.new('ShaderNodeAddShader');o=t.nodes.new('ShaderNodeOutputMaterial');lk(m,a.outputs[0],e.inputs[0]);lk(m,a.outputs[0],d.inputs[0]);lk(m,e.outputs[0],x.inputs[0]);lk(m,d.outputs[0],x.inputs[1]);lk(m,x.outputs[0],o.inputs[0]);return m
def points(X,col,r,name='pts',loc=(0,0,H0),m=None):
    o=bpy.data.objects.get(name);p=bpy.data.pointclouds.new(name);n=len(X);p.resize(n)
    def at(k,t,v,f):
        a=p.attributes.get(k) or p.attributes.new(k,t,'POINT');a.data.foreach_set(f,np.asarray(v,np.float32).ravel())
    at('position','FLOAT_VECTOR',X,'vector');at('radius','FLOAT',np.broadcast_to(r,(n,)),'value');at('col','FLOAT_COLOR',np.c_[col,np.ones(n)],'color');p.materials.append(m or pmat());p.update_tag()
    if o:old=o.data;o.data=p;bpy.data.pointclouds.remove(old)
    else:o=link(bpy.data.objects.new(name,p));o.location=loc
    return o
STOPS=np.array([[0,.01,.05,.35],[.45,.0,.30,.95],[.9,.05,.85,.90],[1.3,1.,.72,.12],[1.9,1.,.16,.03]])
def speedcol(v):s=np.linalg.norm(v,axis=1);return np.stack([np.interp(s,STOPS[:,0],STOPS[:,k]) for k in(1,2,3)],1)
def line(P,r,m,name='ln',cyc=False,loc=(0,0,0)):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=1
    for p in P if isinstance(P[0][0],(list,tuple,np.ndarray,V)) else [P]:
        s=c.splines.new('POLY');s.points.add(len(p)-1);s.points.foreach_set('co',np.c_[np.array([tuple(q) for q in p]),np.ones(len(p))].astype(np.float32).ravel());s.use_cyclic_u=cyc
    c.materials.append(m);o=link(bpy.data.objects.new(name,c));o.location=loc;return o
def kill(prefix):
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix)]:
        d=o.data;t=o.type;bpy.data.objects.remove(o)
        if d and d.users==0:{'MESH':bpy.data.meshes,'CURVE':bpy.data.curves,'POINTCLOUD':bpy.data.pointclouds,'FONT':bpy.data.curves}.get(t,bpy.data.meshes).remove(d)
def holo(col=(.10,.55,.9),s=.9,wet=False,base=.035):
    m=bpy.data.materials.new('holo');m.use_nodes=True;t=m.node_tree;t.nodes.clear();lw=t.nodes.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;pw=nd(m,'ShaderNodeMath',operation='POWER');pw.inputs[1].default_value=2.2;lk(m,lw.outputs[1],pw.inputs[0]);ad=nd(m,'ShaderNodeMath',operation='MULTIPLY_ADD');ad.inputs[1].default_value=.8;ad.inputs[2].default_value=base;lk(m,pw.outputs[0],ad.inputs[0])
    e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s;tr=t.nodes.new('ShaderNodeBsdfTransparent');x=t.nodes.new('ShaderNodeMixShader');fac=ad.outputs[0]
    if wet:
        a=attr(m,'wet');mc=nd(m,'ShaderNodeMix',data_type='RGBA');mc.inputs[6].default_value=(*col,1);mc.inputs[7].default_value=(1,.10,.03,1);lk(m,a.outputs[2],mc.inputs[0]);lk(m,mc.outputs[2],e.inputs[0]);mx=nd(m,'ShaderNodeMath',operation='MAXIMUM');ml=nd(m,'ShaderNodeMath',operation='MULTIPLY');ml.inputs[1].default_value=.8;lk(m,a.outputs[2],ml.inputs[0]);lk(m,ml.outputs[0],mx.inputs[0]);lk(m,fac,mx.inputs[1]);fac=mx.outputs[0]
    lk(m,fac,x.inputs[0]);lk(m,tr.outputs[0],x.inputs[1]);lk(m,e.outputs[0],x.inputs[2]);o=t.nodes.new('ShaderNodeOutputMaterial');lk(m,x.outputs[0],o.inputs[0]);return m
def holoman(M_,**k):
    a=holo(wet=True,**k);b=holo(**k)
    for n,o in M_.items():
        if isinstance(o,bpy.types.Object) and o.type=='MESH':
            if n in('Human','male_elegantsuit01','shoes03','suit','body'):
                for s in o.material_slots:s.material=a if n in('male_elegantsuit01','suit') else b
            else:o.hide_render=True
    if M_.get('hair'):M_['hair'].hide_render=True
def stage(floor=True,grid=.5):
    world((.012,.018,.028),1);m=mat('stagef',(.006,.009,.014),.22);g=nd(m,'ShaderNodeNewGeometry');s=nd(m,'ShaderNodeSeparateXYZ');lk(m,g.outputs[0],s.inputs[0]);mx=None
    for ax in(0,1):
        a=nd(m,'ShaderNodeMath',operation='MULTIPLY');a.inputs[1].default_value=10;lk(m,s.outputs[ax],a.inputs[0]);f=nd(m,'ShaderNodeMath',operation='PINGPONG');f.inputs[1].default_value=.5;lk(m,a.outputs[0],f.inputs[0]);l=nd(m,'ShaderNodeMath',operation='LESS_THAN');l.inputs[1].default_value=.008;lk(m,f.outputs[0],l.inputs[0])
        if mx is None:mx=l
        else:q=nd(m,'ShaderNodeMath',operation='MAXIMUM');lk(m,mx.outputs[0],q.inputs[0]);lk(m,l.outputs[0],q.inputs[1]);mx=q
    ln=nd(m,'ShaderNodeVectorMath',operation='LENGTH');lk(m,g.outputs[0],ln.inputs[0]);mr=nd(m,'ShaderNodeMapRange');mr.inputs[1].default_value=.8;mr.inputs[2].default_value=4.;mr.inputs[3].default_value=grid;mr.inputs[4].default_value=0;lk(m,ln.outputs['Value'],mr.inputs[0]);ml=nd(m,'ShaderNodeMath',operation='MULTIPLY');lk(m,mx.outputs[0],ml.inputs[0]);lk(m,mr.outputs[0],ml.inputs[1]);bs(m).inputs['Emission Color'].default_value=(.05,.40,.65,1);lk(m,ml.outputs[0],bs(m).inputs['Emission Strength'])
    if floor is not False:bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,floor if floor is not True else 0));o=bpy.context.view_layer.objects.active;o.name='stagef';o.data.materials.append(m);return o
def capmat():
    m=bpy.data.materials.get('cap2')
    if m:return m
    m=emis('cap2',(1.,.36,.06),1.5);g=nd(m,'ShaderNodeNewGeometry');s=nd(m,'ShaderNodeSeparateXYZ');lk(m,g.outputs[0],s.inputs[0]);a=nd(m,'ShaderNodeMath',operation='ADD');lk(m,s.outputs[1],a.inputs[0]);lk(m,s.outputs[2],a.inputs[1]);b=nd(m,'ShaderNodeMath',operation='MULTIPLY');b.inputs[1].default_value=260;lk(m,a.outputs[0],b.inputs[0]);p=nd(m,'ShaderNodeMath',operation='PINGPONG');p.inputs[1].default_value=.5;lk(m,b.outputs[0],p.inputs[0]);r=nd(m,'ShaderNodeMapRange');r.inputs[1].default_value=.18;r.inputs[2].default_value=.24;r.inputs[3].default_value=2.4;r.inputs[4].default_value=.75;lk(m,p.outputs[0],r.inputs[0]);lk(m,r.outputs[0],[n for n in m.node_tree.nodes if n.type=='EMISSION'][0].inputs[1]);return m
def halfsink(path,name='half',z=H0,m=None,spout=True,x0=0.):
    import bmesh
    kill(name);o=fmesh(path+'.body',name+'b',m or bpy.data.materials.get('porcelain') or porcelain());bm=bmesh.new();bm.from_mesh(o.data)
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(x0,0,0),plane_no=(1,0,0),clear_outer=True);ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)];f=bmesh.ops.triangle_fill(bm,use_beauty=False,edges=ed,normal=(1,0,0));
    for q in f['geom']:
        if isinstance(q,bmesh.types.BMFace):q.material_index=1;q.smooth=False
    bm.to_mesh(o.data);bm.free();o.data.materials.append(capmat());o.location.z=z
    if spout:s=fmesh(path+'.spout',name+'s',bpy.data.materials.get('chrome') or chrome());s.location.z=z
    return o
FONT='/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/Inter.woff2'
def text(t,size,m,ext=.01,bev=.001,name='txt'):
    c=bpy.data.curves.new(name,'FONT');c.body=t;c.size=size;c.extrude=ext;c.bevel_depth=bev;c.align_x='CENTER';c.align_y='CENTER';c.font=bpy.data.fonts.load(FONT,check_existing=True);c.materials.append(m);return link(bpy.data.objects.new(name,c))
def sm(a,b,x):t=min(max((x-a)/(b-a),0),1);return t*t*(3-2*t)
def mix(a,b,t):return V(a)*(1-t)+V(b)*t
