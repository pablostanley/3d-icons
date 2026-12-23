"""Blender-only geometry, palette, animation and camera helpers."""
import math
from pathlib import Path
import bpy
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
VIEWS = {'front':'Camera front','left':'Camera 3-4 left','right':'Camera 3-4 right',
         'iso-left':'Camera isometric left','iso-right':'Camera isometric right'}

def material(name):
    if name not in bpy.data.materials:
        sources=['chat','heart','home','calendar','trash']
        sources += [p.stem for p in sorted((ROOT/'3d/blend').glob('*.blend')) if p.stem not in sources]
        for source in sources:
            if source==bpy.context.scene.name or (ROOT/'3d/blend'/f'{source}.blend').resolve()==Path(bpy.data.filepath).resolve():continue
            with bpy.data.libraries.load(str(ROOT/'3d/blend'/f'{source}.blend'), link=False) as (src,dst):
                if name in src.materials: dst.materials=[name]
            if name in bpy.data.materials: break
    if name not in bpy.data.materials: raise ValueError(f'Unknown palette material: {name}')
    return bpy.data.materials[name]

def empty(name, parent=None, loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o)
    o.parent=parent; o.location=loc; o.rotation_mode='QUATERNION'
    o.empty_display_type='PLAIN_AXES'; o.empty_display_size=.18
    return o

def finish(o,name,color,parent):
    o.name=name; o.data.name=name; o.parent=parent
    o.data.materials.clear(); o.data.materials.append(material(color))
    for p in o.data.polygons: p.use_smooth=True
    m=o.modifiers.new('Smoother','SUBSURF'); m.levels=0; m.render_levels=1
    return o

def mesh(name,verts,faces,color,parent):
    data=bpy.data.meshes.new(name); data.from_pydata(verts,[],faces); data.update()
    o=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(o)
    # Consistent outward normals for closed procedural surfaces.
    import bmesh
    bm=bmesh.new(); bm.from_mesh(data); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(data); bm.free()
    return finish(o,name,color,parent)

def sphere(name,loc,scale,color,parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(0,0,0))
    o=bpy.context.object
    for v in o.data.vertices:
        v.co=Vector((v.co.x*scale[0]+loc[0],v.co.y*scale[1]+loc[1],v.co.z*scale[2]+loc[2]))
    return finish(o,name,color,parent)

def lathe(name,profile,color,parent,segments=64,axis='Z'):
    """Revolve a closed radial cross-section; axis Y faces the front camera."""
    verts=[];faces=[]
    capped=profile[0][0]<=.001 and profile[-1][0]<=.001
    rings=profile[1:-1] if capped else profile
    def position(r,z,a):
        p=(r*math.cos(a),r*math.sin(a),z)
        return p if axis=='Z' else (p[0],p[2],p[1])
    for r,z in rings:
        verts.extend(position(r,z,j*math.tau/segments) for j in range(segments))
    for i in range(len(rings)-1 if capped else len(rings)):
        for j in range(segments):
            faces.append((i*segments+j,i*segments+(j+1)%segments,
                ((i+1)%len(rings))*segments+(j+1)%segments,((i+1)%len(rings))*segments+j))
    if capped:
        verts.extend([position(0,profile[0][1],0),position(0,profile[-1][1],0)])
        for j in range(segments):
            faces.append((len(verts)-2,(j+1)%segments,j))
            faces.append((len(verts)-1,(len(rings)-1)*segments+j,(len(rings)-1)*segments+(j+1)%segments))
    return mesh(name,verts,faces,color,parent)

def smooth_path(points,steps=10):
    ps=[Vector(p) for p in points]; out=[]
    for i in range(len(ps)-1):
        a=ps[max(0,i-1)];b=ps[i];c=ps[i+1];d=ps[min(len(ps)-1,i+2)]
        for k in range(steps):
            t=k/steps
            out.append((2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)/2)
    out.append(ps[-1]);return out

def tube(name,points,radius,color,parent,sides=16,closed=False):
    """A continuous soft tube with hemispherical end caps (no intersecting seams)."""
    points=[Vector(p) for p in points]; rings=[]
    if not closed:
        direction=(points[1]-points[0]).normalized()
        for k in range(1,5):
            a=-math.pi/2+k*math.pi/10
            rings.append((points[0]+direction*radius*math.sin(a),direction,radius*math.cos(a)))
    for i,p in enumerate(points):
        tangent=(points[(i+1)%len(points)]-points[i-1]).normalized() if closed else (points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        rings.append((p,tangent,radius))
    if not closed:
        direction=(points[-1]-points[-2]).normalized()
        for k in range(1,5):
            a=k*math.pi/10; rings.append((points[-1]+direction*radius*math.sin(a),direction,radius*math.cos(a)))
    # One least-aligned reference for the whole path avoids frame flips and
    # pinched seams on closed horizontal rings.
    axes=[Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))]
    frame_ref=min(axes,key=lambda axis:max(abs(t.dot(axis)) for _,t,_ in rings))
    verts=[]; faces=[]
    for p,t,r in rings:
        ref=frame_ref
        u=t.cross(ref).normalized();v=t.cross(u).normalized()
        for j in range(sides):
            a=j*math.tau/sides; verts.append(p+r*(u*math.cos(a)+v*math.sin(a)))
    for i in range(len(rings) if closed else len(rings)-1):
        for j in range(sides):
            faces.append((i*sides+j,i*sides+(j+1)%sides,((i+1)%len(rings))*sides+(j+1)%sides,((i+1)%len(rings))*sides+j))
    if not closed:
        verts.extend([points[0]-(points[1]-points[0]).normalized()*radius,points[-1]+(points[-1]-points[-2]).normalized()*radius])
        for j in range(sides):
            faces.append((len(verts)-2,(j+1)%sides,j))
            faces.append((len(verts)-1,(len(rings)-1)*sides+j,(len(rings)-1)*sides+(j+1)%sides))
    return mesh(name,verts,faces,color,parent)

def keyframes(o,last,pose):
    """Bake every transform channel, one key per integer frame."""
    for f in range(last+1):
        loc,rot,scale=pose(f)
        o.location=loc;o.rotation_quaternion=Euler(rot,'XYZ').to_quaternion();o.scale=scale
        for path in ['location','rotation_quaternion','scale']:o.keyframe_insert(path,frame=f)
    action=o.animation_data.action;action.name=o.name+'Action'
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    curve.extrapolation='CONSTANT'
                    for k in curve.keyframe_points:k.interpolation='LINEAR'

def interpolate(f,keys):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            t=max(0,(f-a)/(b-a));t=t*t*(3-2*t)
            return x+(y-x)*t
    return keys[-1][1]

def fit_cameras(root,rest,margin=.08,exclude=()):
    sc=bpy.context.scene;sc.frame_set(rest);bpy.context.view_layer.update()
    # Use evaluated surface vertices, not oversized object-space bounding boxes.
    dg=bpy.context.evaluated_depsgraph_get();pts=[]
    for o in sc.objects:
        if o.type=='MESH' and o.name.startswith(root.name+'-') and o.name not in exclude:
            ev=o.evaluated_get(dg);me=ev.to_mesh()
            pts.extend(ev.matrix_world@v.co for v in me.vertices);ev.to_mesh_clear()
    for name in VIEWS.values():
        cam=bpy.data.objects[name];cam.data.shift_x=0;cam.data.shift_y=0
        for _ in range(3):
            projected=[world_to_camera_view(sc,cam,p) for p in pts]
            lo=[min(p[i] for p in projected) for i in range(2)];hi=[max(p[i] for p in projected) for i in range(2)]
            ratio=(1-2*margin)/max(hi[i]-lo[i] for i in range(2))
            if cam.data.type=='ORTHO':cam.data.ortho_scale/=ratio
            else:cam.data.lens*=ratio
            bpy.context.view_layer.update()
        projected=[world_to_camera_view(sc,cam,p) for p in pts]
        cam.data.shift_x=(min(p.x for p in projected)+max(p.x for p in projected))/2-.5
        cam.data.shift_y=(min(p.y for p in projected)+max(p.y for p in projected))/2-.5
    if exclude:
        # Fit the main silhouette, then cap the zoom against EVERY motion pose.
        # Raw subdivision control vertices conservatively enclose the smooth mesh.
        import numpy as np
        meshes=[o for o in sc.objects if o.type=='MESH']
        vertices={o.name:np.array([(*v.co,1) for v in o.data.vertices],dtype=np.float64) for o in meshes}
        motion=[]
        for frame in range(rest+1):
            sc.frame_set(frame);bpy.context.view_layer.update()
            motion.append(np.concatenate([vertices[o.name]@np.array(o.matrix_world).T for o in meshes]))
        all_points=np.concatenate(motion);dg=bpy.context.evaluated_depsgraph_get()
        for name in VIEWS.values():
            cam=bpy.data.objects[name]
            for _ in range(3):
                matrix=cam.calc_matrix_camera(dg,x=1024,y=1024)@cam.matrix_world.inverted()
                clip=all_points@np.array(matrix).T;uv=clip[:,:2]/clip[:,3:4]*.5+.5
                lo=uv.min(axis=0);hi=uv.max(axis=0)
                if min(lo.min(),1-hi.max())>=.025:break
                ratio=min(1,.95/max(hi-lo))
                if cam.data.type=='ORTHO':cam.data.ortho_scale/=ratio
                else:cam.data.lens*=ratio
                bpy.context.view_layer.update()
                matrix=cam.calc_matrix_camera(dg,x=1024,y=1024)@cam.matrix_world.inverted()
                clip=all_points@np.array(matrix).T;uv=clip[:,:2]/clip[:,3:4]*.5+.5
                center=(uv.min(axis=0)+uv.max(axis=0))/2-.5
                cam.data.shift_x+=float(center[0]);cam.data.shift_y+=float(center[1])
                bpy.context.view_layer.update()
        sc.frame_set(rest)
    sc.camera=bpy.data.objects[VIEWS['front']]
