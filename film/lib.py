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
