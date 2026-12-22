import sys;sys.path.insert(0,'film');from lib import *
bpy.ops.wm.read_factory_settings(use_empty=True);man('classic')
for n in('high-poly','eyelashes01','short02'):
    o=bpy.data.objects[n]
    for s in o.material_slots:
        print('OUT',n,s.material.name,s.material.surface_render_method,[(q.type,q.name,q.image.name if q.type=='TEX_IMAGE' and q.image else '') for q in s.material.node_tree.nodes])
        for l in s.material.node_tree.links:print('OUT   ',l.from_node.name,l.from_socket.name,'->',l.to_node.name,l.to_socket.name)
m=bpy.data.objects['Human'].material_slots[0].material
for q in m.node_tree.nodes:
    if q.type in('GROUP','BSDF_PRINCIPLED'):print('OUT',q.name,[(i.name,(round(i.default_value,3) if isinstance(i.default_value,float) else [round(x,2) for x in i.default_value]) if hasattr(i,'default_value') and not isinstance(i.default_value,str) else '',i.is_linked) for i in q.inputs][:40])
