"""Run with Blender 5.3: blender -b --python tools/build_icon.py -- success."""
import argparse,importlib,json,sys,time,shutil
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT,VIEWS,fit_cameras

PREVIEW_DIR = Path('/private/tmp/claude-501/s/209561395558/scratchpad/preview')

def render_preview(id, started):
    """Render only the fitted front into scratch; never save or export the scene."""
    import numpy as np
    sc=bpy.context.scene;sc.frame_set(0);sc.camera=bpy.data.objects[VIEWS['front']]
    PREVIEW_DIR.mkdir(parents=True,exist_ok=True)
    dst=PREVIEW_DIR/f'{id}.png';sc.render.filepath=str(dst)
    bpy.ops.render.render(write_still=True)
    # Measure the saved 8-bit PNG with the same alpha > 0.5 gate as verify.py.
    im=bpy.data.images.load(str(dst),check_existing=False)
    pixels=np.empty(len(im.pixels),dtype=np.float32);im.pixels.foreach_get(pixels)
    fill=float(np.mean(pixels[3::4]>.5));bpy.data.images.remove(im)
    report={'id':id,'path':str(dst),'resolution':1024,'samples':96,
            'fill_percent':round(fill*100,4),'seconds':round(time.monotonic()-started,2)}
    (PREVIEW_DIR/f'{id}.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PREVIEW COMPLETE',json.dumps(report),flush=True)

def device(mode):
    sc=bpy.context.scene;sc.cycles.device='CPU'
    if mode!='cpu':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        try:
            prefs.compute_device_type='METAL';prefs.get_devices()
            gpu=[d for d in prefs.devices if d.type=='METAL']
            if not gpu:raise RuntimeError('No Metal device')
            for d in prefs.devices:d.use=d.type=='METAL'
            sc.cycles.device='GPU'
        except Exception:
            if mode=='metal':raise
    print('RENDER DEVICE',sc.cycles.device,flush=True)

def exports(id,root):
    sc=bpy.context.scene;sc.frame_set(0)
    bpy.ops.object.select_all(action='DESELECT')
    for o in sc.objects:
        if o==root or o.name.startswith(id+'-'):o.select_set(True)
    bpy.context.view_layer.objects.active=root
    for fmt in ['glb','fbx','usdz','stl']:(ROOT/'3d'/fmt).mkdir(parents=True,exist_ok=True)
    # Match heart: scene animation, material clearcoat/specular/sheen extensions,
    # no cameras/lights, sampled at the scene's 30 fps; constant channels optimized.
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'3d/glb'/f'{id}.glb'),export_format='GLB',use_selection=True,
        export_apply=True,export_animations=True,export_animation_mode='SCENE',export_anim_scene_split_object=False,
        export_frame_range=True,export_frame_step=1,export_force_sampling=True,export_cameras=False,export_lights=False)
    bpy.ops.export_scene.fbx(filepath=str(ROOT/'3d/fbx'/f'{id}.fbx'),use_selection=True,object_types={'MESH','EMPTY'},
        bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_step=1,bake_anim_simplify_factor=0,
        use_mesh_modifiers=True,add_leaf_bones=False)
    bpy.ops.wm.usd_export(filepath=str(ROOT/'3d/usdz'/f'{id}.usdz'),selected_objects_only=True,
        export_animation=True,export_materials=True,export_lights=False,export_cameras=False)
    for o in sc.objects:
        if o.type=='MESH' and o.select_get():o.modifiers['Smoother'].levels=1
    bpy.ops.wm.stl_export(filepath=str(ROOT/'3d/stl'/f'{id}.stl'),export_selected_objects=True,apply_modifiers=True,ascii_format=False)
    for o in sc.objects:
        if o.type=='MESH' and o.select_get():o.modifiers['Smoother'].levels=0

def main():
    p=argparse.ArgumentParser();p.add_argument('id');p.add_argument('--scratch',type=Path,default=Path('/private/tmp/puffy-build'))
    p.add_argument('--device',choices=['auto','cpu','metal'],default='auto');p.add_argument('--stage',choices=['all','stills','animation','export','draft'],default='all')
    p.add_argument('--views',nargs='+',choices=list(VIEWS),default=list(VIEWS));p.add_argument('--resume',action='store_true')
    p.add_argument('--preview',action='store_true',help='Only a 1024px front in external approval scratch; no scene saves, exports or publishing')
    argv=sys.argv[sys.argv.index('--')+1:]
    args=p.parse_args(argv);started=time.monotonic()
    import re
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',args.id):p.error('id must be lowercase letters/numbers separated by hyphens')
    if args.preview and any(arg.split('=')[0] in {'--stage','--views','--resume'} for arg in argv):
        p.error('--preview cannot be combined with --stage, --views or --resume')
    mod=importlib.import_module('models.'+args.id)
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'3d/blend/home.blend'))
    for o in list(bpy.data.objects):
        if o.type not in {'LIGHT','CAMERA'}:bpy.data.objects.remove(o,do_unlink=True)
    for a in list(bpy.data.actions):bpy.data.actions.remove(a)
    sc=bpy.context.scene;sc.name=args.id;root=mod.build()
    sc.frame_start=0;sc.frame_end=mod.LAST+15;sc.render.fps=30;sc.render.fps_base=1
    sc.render.resolution_x=sc.render.resolution_y=1024;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.color_depth='8'
    sc.render.engine='CYCLES';sc.render.film_transparent=True;sc.render.filter_size=1.5
    sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.01
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=8
    sc.cycles.use_animated_seed=False;sc.cycles.seed=0;sc.render.use_persistent_data=True
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    device(args.device);fit_cameras(root,mod.LAST,exclude=getattr(mod,'FIT_EXCLUDE',()));sc.frame_set(0)
    if args.preview:
        render_preview(args.id,started)
        return
    work=args.scratch/args.id;work.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'3d/blend'/f'{args.id}.blend'))
    manifest={'id':args.id,'meta':mod.META,'last_key':mod.LAST,'frame_end':sc.frame_end,'fps':30,'device':sc.cycles.device,'fit_exclude':list(getattr(mod,'FIT_EXCLUDE',()))}
    old=json.loads((work/'build.json').read_text()) if (work/'build.json').exists() else {}
    timings=old.get('seconds',{});render_start=time.monotonic()
    if args.stage in ['all','stills','draft']:
        sc.render.resolution_percentage=50 if args.stage=='draft' else 100
        for view in args.views:
            sc.camera=bpy.data.objects[VIEWS[view]];sc.frame_set(0)
            dst=(work/f'draft-{view}.png') if args.stage=='draft' else ROOT/'png'/view/'1024'/f'{args.id}.png'
            dst.parent.mkdir(parents=True,exist_ok=True);sc.render.filepath=str(dst)
            if not (args.resume and dst.exists()):bpy.ops.render.render(write_still=True)
        timings['draft' if args.stage=='draft' else 'stills']=time.monotonic()-render_start
    if args.stage in ['all','animation']:
        render_start=time.monotonic();sc.render.resolution_percentage=50
        for view in args.views:
            sc.camera=bpy.data.objects[VIEWS[view]];folder=work/'frames'/view;folder.mkdir(parents=True,exist_ok=True);seen={}
            for frame in range(sc.frame_end+1):
                sc.frame_set(frame);bpy.context.view_layer.update()
                state=tuple(round(v,6) for o in sc.objects if o.type in {'MESH','EMPTY'} for row in o.matrix_world for v in row)
                dst=folder/f'{frame:04d}.png';sc.render.filepath=str(dst)
                if not (args.resume and dst.exists()):
                    if state in seen:shutil.copyfile(seen[state],dst)
                    else:bpy.ops.render.render(write_still=True)
                seen[state]=dst
        timings['animation']=time.monotonic()-render_start
    if args.stage in ['all','export']:
        start=time.monotonic();exports(args.id,root);timings['export']=time.monotonic()-start
    manifest['seconds']=timings;manifest['last_run_seconds']=time.monotonic()-started
    (work/'build.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('BUILD COMPLETE',json.dumps(manifest),flush=True)

if __name__=='__main__':main()
