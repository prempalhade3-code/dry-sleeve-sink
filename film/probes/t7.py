import sys,time;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(14,1920,1080,6,.05);bathroom('classic');rig=man('classic');h=hair();attach_hair(rig,h);bpy.data.objects['wallF'].visible_camera=False
S=Sim('classic',.0016)
c=cam((.42,1.30,1.72),(-.02,.02,1.14),34,4,(0,.05,1.1));s=C().cycles;s.use_light_tree=False
for i,(cfg) in enumerate([dict(),dict(samples=14),dict(samples=8)]):
    for k,v in cfg.items():setattr(s,k,v)
    wmesh(S.surf(160+i));t1=time.time();C().render.filepath=f'{R}/film/test/t7_{i}.png';bpy.ops.render.render(write_still=True);print('OUT',cfg,time.time()-t1,flush=True)
