import sys;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(40,1280,720);bathroom('classic');rig=man('classic');h=hair();attach_hair(rig,h);water(sys.argv[-1])
c=cam((0,0,0),(0,1,0),35)
for i,(l,t,f) in enumerate([((.36,.60,1.20),(0,.12,.91),40),((.30,.58,1.55),(-.02,-.05,1.25),20)]):
    look(c,l,t);c.data.lens=f;C().render.filepath=f'{R}/film/test/t5_{i}.png';bpy.ops.render.render(write_still=True)
