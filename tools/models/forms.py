"""Baked, bevelled solids shared by the procedural models."""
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

def fuse(parts,name,color,voxel=.02,budget=6000):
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
    if len(o.data.vertices)>budget:
        # Thin out flat areas so downloads stay as light as the original set.
        d=o.modifiers.new('Lighten','DECIMATE');d.ratio=budget/len(o.data.vertices);bpy.ops.object.modifier_apply(modifier=d.name)
    for p in o.data.polygons:p.use_smooth=True
    o.data.materials.clear();o.data.materials.append(material(color))
    m=o.modifiers.new('Smoother','SUBSURF');m.levels=0;m.render_levels=1
    return o


def coin(name,color,parent):
    """A thick toy coin like play: soft shoulder, shallow face and a quiet tonal ring."""
    from common import lathe
    lathe(name,[(.001,.25),(.62,.25),(.79,.235),(.90,.17),(.95,.06),(.95,-.06),(.90,-.17),
                (.80,-.235),(.74,-.235),(.69,-.215),(.62,-.205),(.30,-.205),(.001,-.205)],color,parent,96,'Y')
    ring=color+'-ring'
    if ring not in bpy.data.materials:
        m=material(color).copy();m.name=ring
        c=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value
        c[:]=tuple(v*.84+.16 for v in c[:3])+(1,)
        m.diffuse_color=tuple(c)
    ring_points=[(.70*math.cos(t),-.215,.70*math.sin(t)) for t in [i*math.tau/96 for i in range(96)]]
    tube(name+'-ring',ring_points,.024,ring,parent,16,closed=True)

def slab(name,points,x,width,color,parent,radius=.05,voxel=.018,budget=3000):
    """Extrude a side silhouette of (y, z) points along X, with soft edges."""
    import bmesh
    verts=[(s,y,z) for s in (x-width/2,x+width/2) for y,z in points]
    n=len(points)
    faces=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,verts,faces,color,parent)
    bpy.context.view_layer.objects.active=o
    o.modifiers.clear()
    b=o.modifiers.new('Baked rounding','BEVEL');b.width=radius;b.segments=5;b.limit_method='ANGLE';b.angle_limit=math.radians(12)
    bpy.ops.object.modifier_apply(modifier=b.name)
    return fuse([o],name,color,voxel,budget)

def wisp(name,points,radii,color,parent,voxel=.014):
    """A tapered curl: overlapping balls along a path, fused smooth."""
    from common import sphere
    balls=[sphere(f'{name}-{i}',tuple(p),(r,r,r),color,parent) for i,(p,r) in enumerate(zip(points,radii))]
    return fuse(balls,name,color,voxel)
