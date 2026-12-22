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
