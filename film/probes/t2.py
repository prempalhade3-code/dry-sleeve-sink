import sys;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);cycles(40,1280,720);bathroom('classic');man('classic')
c=cam((0,0,0),(0,1,0),35)
for i,(l,t,f,a) in enumerate([((.30,.58,1.38),(-.02,-.1,1.20),24,3.5),((1.25,.30,1.25),(0,.1,1.03),35,4),((.36,.55,1.24),(0,.12,.9),40,4)]):
    look(c,l,t);c.data.lens=f;c.data.dof.use_dof=True;c.data.dof.aperture_fstop=a;c.data.dof.focus_distance=(V((0,.12,.95))-V(l)).length;C().render.filepath=f'{R}/film/test/t2_{i}.png';bpy.ops.render.render(write_still=True)
