import bpy, json, math
import numpy as np
from mathutils import Vector
out = []
for obj in bpy.context.scene.objects:
    if obj.type != 'MESH' or obj.name in {'摄影棚地面','粉灰无缝摄影棚'}: continue
    mesh = obj.data
    mesh.calc_loop_triangles()
    verts = [round(x,4) for v in mesh.vertices for x in (obj.matrix_world @ v.co)]
    faces = [i for tri in mesh.loop_triangles for i in tri.vertices]
    mat = obj.active_material
    node = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if mat and mat.use_nodes else None
    color = list(node.inputs['Base Color'].default_value[:3]) if node else [0.72,0.61,0.51]
    part={'p':verts,'i':faces,'c':[round(x,4) for x in color]}
    tex = next((n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image),None) if mat and mat.use_nodes else None
    if tex and mesh.uv_layers.active:
        w,h=tex.size
        pixels=np.empty(w*h*4,dtype=np.float32);tex.pixels.foreach_get(pixels);pixels=pixels.reshape((h,w,4))
        accum=np.zeros((len(mesh.vertices),3),dtype=np.float64);counts=np.zeros(len(mesh.vertices),dtype=np.int32)
        for loop in mesh.loops:
            uv=mesh.uv_layers.active.data[loop.index].uv
            x=min(w-1,max(0,int((uv.x%1)*w)));y=min(h-1,max(0,int((uv.y%1)*h)))
            accum[loop.vertex_index]+=pixels[y,x,:3];counts[loop.vertex_index]+=1
        accum/=np.maximum(counts[:,None],1)
        part['vc']=[round(float(v),3) for v in accum.flat]
    out.append(part)
hair=[]
for obj in bpy.context.scene.objects:
    if obj.type != 'CURVES': continue
    data=obj.data
    pos=data.attributes['position'].data
    colors=data.attributes.get('纤维色')
    for curve_index in range(0,len(data.curves),5):
        curve=data.curves[curve_index]
        points=list(curve.points)
        if len(points)<2: continue
        c=list(colors.data[curve_index].color[:3]) if colors else [0.6,0.5,0.4]
        p0=obj.matrix_world @ points[0].position
        p1=obj.matrix_world @ points[-1].position
        hair.extend(round(v,4) for v in (*p0,*p1,*c))
with open(r'E:\项目\个人网站\mikel-site\rabbit\rabbit.json','w',encoding='utf8') as f: json.dump({'meshes':out,'hair':hair},f,separators=(',',':'))
print('EXPORTED',len(out),len(hair)//9)
