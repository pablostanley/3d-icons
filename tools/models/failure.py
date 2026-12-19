"""Success's red sibling, with a soft raised X."""
import math
import bpy
from common import empty,tube,keyframes,interpolate
from models.forms import badge
META={'id':'failure','title':'Failure','tags':'error failed cancel close no wrong badge','look':'a thick puffy red badge with a big white X','move':'It pops up, shakes no and settles.'}
LAST=68

def build():
    root=empty('failure');badge('failure-badge','red',root)
    for i,ends in enumerate([[(-.32,-.69,-.32),(.32,-.69,.32)],[(-.32,-.69,.32),(.32,-.69,-.32)]]):
        # Matching crossing tubes make one fat, continuous-looking white mark.
        tube(f'failure-cross{i+1}',ends,.14,'white',root,24)
    # Fuse the two capsules so the X has a smooth center without crossing seams.
    parts=[o for o in bpy.context.scene.objects if o.name.startswith('failure-cross')]
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.modifiers.clear();o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mark=parts[0];mark.name='failure-cross'
    remesh=mark.modifiers.new('Fuse','REMESH');remesh.mode='VOXEL';remesh.voxel_size=.022;remesh.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    sm=mark.modifiers.new('Soften','SMOOTH');sm.factor=.7;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
    mark.data.materials.clear()
    from common import material
    mark.data.materials.append(material('white'))
    sm=mark.modifiers.new('Smoother','SUBSURF');sm.levels=0;sm.render_levels=1
    def pose(f):
        s=interpolate(f,[(0,1),(5,.80),(12,1.035),(20,.98),(27,1),(68,1)])
        z=interpolate(f,[(0,0),(5,-.12),(12,.035),(20,-.02),(27,0),(68,0)])
        t=max(0,f-21);env=max(0,1-t/42)**2
        shake=math.sin(t*.53)*.20*env if f>21 else 0
        return (shake*.34,0,z),(0,shake*.25,shake),(s,1,s)
    keyframes(root,LAST,pose);return root
