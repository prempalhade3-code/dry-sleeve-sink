import sys;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(40,1280,720);bathroom('classic');area((.35,.55,1.95),(0,-.1,1.5),6,.25,(1,.93,.85));rig=man('classic');P=json.load(open('film/sim/classic.pose.json'));h=hair()
c=cam((.10,.60,1.52),(0,-.1,1.42),30)
apply_pose(rig,P,'raise');face(rig,eyes=c.location,brow=.5,frown=1);attach_hair(rig,h)
for i,(l,t,f) in enumerate([((.10,.62,1.62),(0,-.1,1.40),20),((.10,.60,1.60),(0,-.1,1.56),50)]):
    look(c,l,t);c.data.lens=f;C().render.filepath=f'{R}/film/test/t3_{i}.png';bpy.ops.render.render(write_still=True)
