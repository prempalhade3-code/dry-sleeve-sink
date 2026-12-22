import sys;sys.path.insert(0,'film');from lib import *
n=sys.argv[-1];bpy.ops.wm.read_factory_settings(use_empty=True);cycles(40,960,720)
porcelain();chrome();sink(n,H0);man(n);world((.5,.55,.6),.5);area((1.5,1.5,2.4),(0,0,1.2),40,.8);area((-1.5,.5,2.2),(0,0,1.2),20,1)
c=cam((.75,1.0,1.75),(0,.06,1.12),35)
for i,(l,t,f) in enumerate([((.55,1.25,1.72),(0,.0,1.2),35),((.42,.62,1.22),(0,.14,.9),45),((-1.6,.25,1.15),(0,.05,1.0),40)]):
    look(c,l,t);c.data.lens=f;C().render.filepath=f'{R}/film/test/t1_{n}_{i}.png';bpy.ops.render.render(write_still=True)
