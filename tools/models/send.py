"""A folded paper plane: two flat wings over a V-shaped keel."""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import empty, material, keyframes, interpolate, finish
from models.forms import fuse

META = {'id': 'send', 'title': 'Send',
        'tags': 'send paper plane message share submit mail dm fly',
        'look': 'a folded white paper plane with a pale blue keel, nose up and to the right',
        'move': 'It pulls back, swooshes forward and up with a little bank, and settles to rest.'}
LAST = 68

LENGTH, HALF_SPAN, FOLD, KEEL, CARD = 1.95, 1.06, .21, .70, .078
# Columns: nose, right wing and up directions as seen by the front camera
# (x right, y away, z up). Turned about 44 degrees, seen from 33 degrees above,
# then rolled so the nose climbs and the plane fills the square frame.
POSE = Matrix.Rotation(math.radians(-11), 3, 'Y') @ Matrix(((.722, .692, 0), (.583, -.609, -.539), (.373, -.389, .843)))


def _tint(name, color):
    if name not in bpy.data.materials:
        mat = material('sky').copy()
        mat.name = name
        shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value = color + (1,)
        shader.inputs['Roughness'].default_value = .46
        mat.diffuse_color = color + (1,)
    return name


def _panel(name, corners, color, parent):
    """Flat card with round edges: the hull of a small ball at each corner."""
    bm = bmesh.new()
    for corner in corners:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=CARD,
                                   matrix=Matrix.Translation(POSE @ Vector(corner)))
    hull = bmesh.ops.convex_hull(bm, input=list(bm.verts))
    bmesh.ops.delete(bm, geom=[v for v in hull['geom_interior'] if isinstance(v, bmesh.types.BMVert)],
                     context='VERTS')
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return finish(obj, name, color, parent)


def build():
    root = empty('send')
    paper = _tint('send-paper', (.74, .80, 1.0))
    shade = _tint('send-paper-fold', (.42, .58, .95))
    nose = lambda side: (LENGTH / 2, side * .02, 0)
    back = -LENGTH / 2
    keel = (back + .04, 0, -KEEL)
    for label, side in [('left', -1), ('right', 1)]:
        fold = (back, side * FOLD, 0)
        wing = _panel(f'send-{label}-wing', [nose(side), fold, (back + .12, side * HALF_SPAN, 0)],
                      paper, root)
        fuse([wing], wing.name, paper, .014, 3600)
    sides = [_panel(f'send-keel-{side}', [(LENGTH / 2 - .30, side * .03, -.045), (back + .01, side * FOLD, -.03), keel], shade, root)
             for side in (-1, 1)]
    fuse(sides, 'send-keel', shade, .014, 3600)

    def swoosh(f):
        # Pull back along the flight line, launch, small overshoot, long rest.
        push = interpolate(f, [(0, 0), (8, -.137), (17, .12), (27, -.04), (38, .015), (48, 0), (LAST, 0)])
        roll = interpolate(f, [(0, 0), (8, -.10), (17, .18), (27, -.07), (38, .02), (48, 0), (LAST, 0)])
        pitch = interpolate(f, [(0, 0), (8, .08), (17, -.10), (27, .04), (38, -.01), (48, 0), (LAST, 0)])
        return (push * .8, 0, push * .6), (roll, pitch, 0), (1, 1, 1)

    keyframes(root, LAST, swoosh)
    return root
