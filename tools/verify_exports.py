"""Reimport each animated export and confirm motion and the final rest pose."""
import sys
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parents[1]
for id in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f'3d/blend/{id}.blend'))
    end=bpy.context.scene.frame_end
    for fmt in ['glb','fbx','usdz']:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene;sc.render.fps=30
        path=str(ROOT/f'3d/{fmt}/{id}.{fmt}')
        if fmt=='glb':bpy.ops.import_scene.gltf(filepath=path)
        elif fmt=='fbx':bpy.ops.import_scene.fbx(filepath=path)
        else:bpy.ops.wm.usd_import(filepath=path)
        meshes=[o for o in sc.objects if o.type=='MESH'];assert meshes
        def pose(f):
            sc.frame_set(f);bpy.context.view_layer.update()
            return [v for o in meshes for row in o.matrix_world for v in row]
        start=1 if fmt=='fbx' else 0
        first=pose(start);middle=pose(start+12);last=pose(start+end)
        assert max(abs(a-b) for a,b in zip(first,middle))>.001,(id,fmt,'animation absent')
        assert max(abs(a-b) for a,b in zip(first,last))<1e-4,(id,fmt,'does not return to rest')
        print('VERIFIED EXPORT',id,fmt,'animated; returns to rest',flush=True)
