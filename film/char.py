import bpy,sys,os,importlib
from mathutils import Vector
A=os.path.abspath('film/assets_mh')
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable('bl_ext.blender_org.mpfb',default_set=False)
P='bl_ext.blender_org.mpfb.services.'
HS=importlib.import_module(P+'humanservice').HumanService
TS=importlib.import_module(P+'targetservice').TargetService
m=TS.get_default_macro_info_dict()
m.update(gender=1.0,age=.62,muscle=.58,weight=.52,height=.52,proportions=.75);m['race']=dict(asian=.35,caucasian=.5,african=.15)
b=HS.create_human(macro_detail_dict=m,scale=.1)
rig=HS.add_builtin_rig(b,'default')
def add(p,t,**k):
    o=HS.add_mhclo_asset(f'{A}/{p}',b,asset_type=t,**k);o.name=p.split('/')[1];return o
