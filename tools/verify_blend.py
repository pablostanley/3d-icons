"""Blender structural/animation validation; pass ids after --."""
import sys,json,math
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,VIEWS

def rig():
    sc=bpy.context.scene
    lights={o.name:(list(o.location),list(o.rotation_euler),o.data.type,o.data.energy,tuple(o.data.color),o.data.shape,o.data.size,o.data.size_y) for o in sc.objects if o.type=='LIGHT'}
    cams={o.name:(list(o.location),list(o.rotation_euler),o.data.type) for o in sc.objects if o.type=='CAMERA'}
    w=sc.world;world=(w.name,[(n.type,[(s.name,str(s.default_value)) for s in n.inputs if hasattr(s,'default_value')]) for n in w.node_tree.nodes])
    return lights,cams,world

bpy.ops.wm.open_mainfile(filepath=str(ROOT/'3d/blend/home.blend'));reference=rig()
for id in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'3d/blend'/f'{id}.blend'));sc=bpy.context.scene
    assert rig()==reference,'Rig changed'
    assert sc.name==id and sc.frame_start==0 and sc.render.fps==30
    assert sc.render.engine=='CYCLES'
    assert sc.cycles.samples==96 and abs(sc.cycles.adaptive_threshold-.01)<1e-6 and sc.cycles.max_bounces==8
    assert sc.cycles.denoiser=='OPENIMAGEDENOISE' and sc.cycles.use_denoising
    assert sc.render.film_transparent and sc.render.resolution_x==sc.render.resolution_y==1024 and sc.render.resolution_percentage==100
    assert sc.view_settings.view_transform=='Standard' and sc.view_settings.look=='None'
    assert sc.world.name=='w'
    roots=[o for o in sc.objects if o.type=='EMPTY' and not o.parent];assert len(roots)==1 and roots[0].name==id
    maxkey=0
    for o in sc.objects:
        if o.type=='MESH':
            assert o.name.startswith(id+'-') and len(o.data.materials)==1
            assert len(o.modifiers)==1 and o.modifiers[0].name=='Smoother' and o.modifiers[0].type=='SUBSURF'
            assert o.modifiers[0].levels==0 and o.modifiers[0].render_levels==1
            assert o.parent and (o.parent.name==id or o.parent.name.endswith('-pivot'))
        if o.animation_data and o.animation_data.action:
            ac=o.animation_data.action;assert ac.name==o.name+'Action'
            for layer in ac.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for c in bag.fcurves:
                            assert c.extrapolation=='CONSTANT'
                            frames=[int(k.co.x) for k in c.keyframe_points];assert frames==list(range(frames[-1]+1));maxkey=max(maxkey,frames[-1])
    assert 55<=maxkey<=80
    assert sc.frame_end==maxkey+15
    def pose(f):
        sc.frame_set(f);bpy.context.view_layer.update()
        return [v for o in sc.objects if o.type in {'MESH','EMPTY'} for row in o.matrix_world for v in row]
    first=pose(0)
    for f in [maxkey,sc.frame_end]:assert max(abs(a-b) for a,b in zip(first,pose(f)))<1e-6,'Rest pose mismatch'
    print('VERIFIED BLEND',id,'keys 0–'+str(maxkey),'scene 0–'+str(sc.frame_end),flush=True)
    # Motion must stay inside every camera without changing the still framing.
    import numpy as np
    meshes=[o for o in sc.objects if o.type=='MESH']
    vertices={o.name:np.array([(*v.co,1) for v in o.data.vertices],dtype=np.float64) for o in meshes}
    minimum=1.0
    for frame in range(sc.frame_end+1):
        sc.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
        pts=np.concatenate([vertices[o.name]@np.array(o.matrix_world).T for o in meshes])
        for name in VIEWS.values():
            cam=bpy.data.objects[name];matrix=cam.calc_matrix_camera(dg,x=1024,y=1024)@cam.matrix_world.inverted()
            clip=pts@np.array(matrix).T;uv=clip[:,:2]/clip[:,3:4]*.5+.5
            margin=float(min(uv.min(),1-uv.max()));minimum=min(minimum,margin)
            assert margin>.015,(id,frame,name,margin)
    print('MOTION MARGIN',id,round(minimum*100,2),'percent',flush=True)
