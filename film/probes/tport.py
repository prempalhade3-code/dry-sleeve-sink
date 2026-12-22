import bpy,os,math,sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('film/blend/char.blend'))
s=bpy.context.scene
s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU';s.cycles.samples=48;s.cycles.use_denoising=True
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);w.node_tree.nodes['Background'].inputs[1].default_value=.4
def L(l,e,z):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=z;o=bpy.data.objects.new('a',d);o.location=l;o.rotation_euler=(Vector((0,0,1.4))-Vector(l)).to_track_quat('-Z','Y').to_euler();s.collection.objects.link(o)
L((1.5,-2,2.4),90,1);L((-2,.5,2),60,.6)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c
for n,l,t,f,r in [('a',(.35,-1.2,1.68),(0,0,1.58),70,(960,720)),('b',(1.2,-3.4,1.3),(0,0,.9),45,(600,900))]:
    c.location=l;c.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();c.data.lens=f
    s.render.resolution_x,s.render.resolution_y=r;s.render.filepath=os.path.abspath(f'film/test/port_{n}.png');bpy.ops.render.render(write_still=True)
