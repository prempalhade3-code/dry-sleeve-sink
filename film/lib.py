import bpy,os,sys,json,math,numpy as np,random
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
R=os.path.abspath('.');GEO=json.load(open('film/geo.json'));H0=.85
C=lambda:bpy.context.scene
def link(o,col=None):(col or C().collection).objects.link(o);return o
