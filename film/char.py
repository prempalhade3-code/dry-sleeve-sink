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
S=dict(subdiv_levels=1)
add('eyes/high-poly/high-poly.mhclo','Eyes',**S);add('eyebrows/eyebrow010/eyebrow010.mhclo','Eyebrows',**S);add('eyelashes/eyelashes01/eyelashes01.mhclo','Eyelashes',**S)
add('teeth/teeth_base/teeth_base.mhclo','Teeth',**S);add('hair/short02/short02.mhclo','Hair',**S)
add('clothes/male_elegantsuit01/male_elegantsuit01.mhclo','Clothes',**S);add('clothes/shoes03/shoes03.mhclo','Clothes',**S)
HS.set_character_skin(f'{A}/skins/middleage_caucasian_male/middleage_caucasian_male.mhmat',b,skin_type='ENHANCED_SSS')
bpy.context.view_layer.update()
for o in bpy.data.objects:print('OBJ',o.name,o.type,[round(x,3) for x in o.dimensions],[ (q.type,q.name) for q in o.modifiers],[s.name for s in o.material_slots])
for n in ['upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','finger3-3.L','head','eye.L']:
    q=rig.pose.bones[n];print('B',n,[round(x,3) for x in q.head],[round(x,3) for x in q.tail])
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('film/blend/char.blend'))
