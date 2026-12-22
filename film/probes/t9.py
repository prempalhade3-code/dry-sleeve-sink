import sys;sys.path.insert(0,'film');from lib import *
p=bpy.data.pointclouds.new('p');print('OUT',[a for a in dir(p) if not a.startswith('_')][-30:]);print('OUT',[a for a in dir(p.points) if not a.startswith('_')])
import glob;print('OUT',glob.glob('/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/*Inter*'),glob.glob('/Applications/Blender.app/Contents/Resources/5.3/datafiles/fonts/*Mono*'))
