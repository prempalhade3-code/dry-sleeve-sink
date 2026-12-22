import sys,time;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(28,1920,1080);bathroom('classic');rig=man('classic');h=hair();attach_hair(rig,h)
S=Sim('classic',.0016);print('OUT',len(S.o),S.fate is not None and np.bincount(S.fate))
c=cam((.30,.60,1.42),(-.02,.02,1.12),20,3.2,(0,.1,.95))
for i in(150,151,152):
    t=time.time();wmesh(S.surf(i));t1=time.time();C().render.filepath=f'{R}/film/test/t6_{i}.png';bpy.ops.render.render(write_still=True);print('OUT',i,t1-t,time.time()-t1,flush=True)
