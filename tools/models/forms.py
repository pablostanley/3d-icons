"""Baked, bevelled solids shared by the phase-B models."""
import math
import bpy
from mathutils import Vector
from common import mesh,finish,material,tube

def soften(o,width=.10):
    # Bake edge rounding into the mesh; keep the set's single Smoother modifier.
    bpy.context.view_layer.objects.active=o
    smooth=o.modifiers.get('Smoother')
    if smooth:o.modifiers.remove(smooth)
    bevel=o.modifiers.new('Baked rounding','BEVEL');bevel.width=width;bevel.segments=4
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    m=o.modifiers.new('Smoother','SUBSURF');m.levels=0;m.render_levels=1
    return o

def box(name,loc,size,color,parent,bevel=.10):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object
    for v in o.data.vertices:v.co=Vector(tuple(v.co[i]*size[i]+loc[i] for i in range(3)))
    return soften(finish(o,name,color,parent),bevel)

def prism(name,points,depth,color,parent,axis='Y',bevel=.08):
    # points describe the silhouette in X/Z (or X/Y for axis Z).
    verts=[]
    for d in [-depth/2,depth/2]:
        verts.extend((x,d,z) if axis=='Y' else (x,z,d) for x,z in points)
    n=len(points);faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return soften(mesh(name,verts,faces,color,parent),bevel)

def frustum(name,z0,z1,bottom,top,color,parent,depth_ratio=1,bevel=.08):
    verts=[(x*w,y*w*depth_ratio,z) for z,w in [(z0,bottom/2),(z1,top/2)] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return soften(mesh(name,verts,faces,color,parent),bevel)

def badge(name,color,parent):
    from common import lathe
    body=lathe(name,[(.001,-.64),(.25,-.635),(.53,-.61),(.72,-.55),(.84,-.44),(.91,-.26),(.94,-.04),(.93,.18),(.87,.39),(.75,.52),(.54,.60),(.28,.63),(.001,.635)],color,parent,96,'Y')

    rim_color=color+'-rim'
    if rim_color not in bpy.data.materials:
        m=material(color).copy();m.name=rim_color
        node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        c=node.inputs['Base Color'].default_value
        c[:]=tuple(v*.82+.18 for v in c[:3])+(1,)
        m.diffuse_color=tuple(c)
    points=[(.77*math.cos(t),-.54,.77*math.sin(t)) for t in [i*math.tau/96 for i in range(96)]]
    tube(name+'-rim',points,.085,rim_color,parent,20,closed=True)
    return body


def fuse(parts,name,color,voxel=.02):
    """Bake overlapping puffy surfaces into a smooth continuous solid."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.modifiers.clear();o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    if len(parts)>1:bpy.ops.object.join()
    o=parts[0];o.name=name;o.data.name=name
    remesh=o.modifiers.new('Fuse','REMESH');remesh.mode='VOXEL';remesh.voxel_size=voxel;remesh.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    sm=o.modifiers.new('Soften','SMOOTH');sm.factor=.7;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
    o.data.materials.clear();o.data.materials.append(material(color))
    m=o.modifiers.new('Smoother','SUBSURF');m.levels=0;m.render_levels=1
    return o
