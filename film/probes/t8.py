import sys,time;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(12,1280,720,6,.05);bathroom('classic');rig=man('classic');C().cycles.use_light_tree=False
S=Sim('classic',.0016);c=cam((.30,.62,1.30),(0,.17,.86),32,5,(0,.15,.9))
t1=time.time();d=surf2(S,170,rr=1.6);print('OUT',time.time()-t1,len(d[0]));wmesh(d);C().render.filepath=f'{R}/film/test/t8.png';bpy.ops.render.render(write_still=True);print('OUT',time.time()-t1,flush=True)
