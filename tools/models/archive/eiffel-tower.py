"""A bronze toy Eiffel Tower with bevelled ironwork and a sweeping open arch."""
import math
import bpy
from mathutils import Vector
from common import empty, mesh, material, keyframes, interpolate

META = {'id': 'eiffel-tower', 'title': 'Eiffel Tower',
        'tags': 'paris france travel landmark tower monument',
        'look': 'a warm bronze Eiffel Tower with an open arch, chunky lattice and two thin brown decks',
        'move': 'It crouches, hops and sways a little.'}
LAST = 68


def bronze_materials():
    """Icon-local iron finishes, retaining the palette's soft studio response."""
    for name, rgb, metallic, roughness in [
        ('eiffel-bronze', (.155, .075, .038), .48, .33),
        ('eiffel-deck', (.225, .121, .067), .44, .35),
        ('eiffel-inset', (.095, .043, .021), .36, .41),
    ]:
        mat = material('amber').copy()
        mat.name = name
        shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value = (*rgb, 1)
        shader.inputs['Metallic'].default_value = metallic
        shader.inputs['Roughness'].default_value = roughness
        shader.inputs['Specular IOR Level'].default_value = .42
        shader.inputs['Sheen Weight'].default_value = .02
        mat.diffuse_color = (*rgb, 1)


def iron_mesh(name, verts, faces, color, parent, bevel=.032):
    """Broad roundovers retain flat iron faces under a gentle subdivision pass."""
    obj = mesh('eiffel-tower-' + name, verts, faces, color, parent)
    obj.modifiers.clear()
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Baked iron edges', 'BEVEL')
    mod.width = bevel
    mod.segments = 5
    bpy.ops.object.modifier_apply(modifier=mod.name)
    crease = obj.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    for edge in crease.data:
        edge.value = .12
    smooth = obj.modifiers.new('Smoother', 'SUBSURF')
    smooth.levels = 0
    smooth.render_levels = 1
    return obj


def square_loft(name, rings, color, parent, bevel=.032):
    """Rings are (z, center-x, center-y, width, depth), with flat iron faces."""
    verts = [(x + sx*w/2, y + sy*d/2, z)
             for z, x, y, w, d in rings
             for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    faces = [(3, 2, 1, 0)]
    for i in range(len(rings)-1):
        a = i*4
        faces.extend((a+j, a+(j+1)%4, a+4+(j+1)%4, a+4+j) for j in range(4))
    a = (len(rings)-1)*4
    faces.append((a, a+1, a+2, a+3))
    return iron_mesh(name, verts, faces, color, parent, bevel)


def slab(name, center, size, color, parent, bevel=.032):
    x, y, z = center
    w, d, h = size
    return square_loft(name, [(z-h/2, x, y, w, d), (z+h/2, x, y, w, d)],
                       color, parent, bevel)


def bar(name, a, b, width, depth, color, parent, bevel=.028):
    a, b = Vector(a), Vector(b)
    direction = (b-a).normalized()
    reference = Vector((0, 1, 0)) if abs(direction.y) < .9 else Vector((1, 0, 0))
    u = direction.cross(reference).normalized() * width/2
    v = direction.cross(u).normalized() * depth/2
    verts = [p + sx*u + sy*v for p in (a, b)
             for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    return iron_mesh(name, verts, [(3, 2, 1, 0), (4, 5, 6, 7),
                     (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
                     color, parent, bevel)


def face_point(x, depth, z, axis, sign):
    return (x, sign*depth, z) if axis == 0 else (sign*depth, x, z)


def arch(axis, sign, parent):
    """Quad strips hold the concave opening without subdividing a concave ngon."""
    count = 33
    verts = []
    for offset in [-.045, .045]:
        for top in [False, True]:
            for i in range(count):
                angle = math.pi*i/(count-1)
                x = (.59 if top else .72)*math.cos(angle)
                z = .77 if top else .12+.47*math.sin(angle)
                depth = .82-.23*z/.77+offset
                verts.append(face_point(x, depth, z, axis, sign))
    faces = []
    for i in range(count-1):
        for a, b in [(0, count), (count*2, count*3), (0, count*2), (count, count*3)]:
            faces.append((a+i, a+i+1, b+i+1, b+i))
    faces += [(0, count, count*3, count*2),
              (count-1, count*2-1, count*4-1, count*3-1)]
    iron_mesh(f'arch-{axis}-{sign}', verts, faces, 'eiffel-bronze', parent, .030)


def rivet(name, x, depth, z, axis, sign, radius, parent):
    """A broad, shallow bolt head gives the raised ironwork a cast-metal detail."""
    count = 16
    verts = [face_point(x+radius*math.cos(i*math.tau/count), depth+offset,
                        z+radius*math.sin(i*math.tau/count), axis, sign)
             for offset in [0, .018] for i in range(count)]
    faces = [tuple(reversed(range(count))), tuple(range(count, count*2))]
    faces.extend((i, (i+1)%count, (i+1)%count+count, i+count) for i in range(count))
    return iron_mesh(name, verts, faces, 'eiffel-deck', parent, .006)


def lattice(name, z0, z1, w0, w1, thickness, parent):
    """Inset iron faces keep the low-resolution X pattern calm and legible."""
    thickness *= 1.5
    for axis in range(2):
        for sign in [-1, 1]:
            # The inset sits behind the outer columns and raised X members.
            verts = [face_point(x, d+offset, z, axis, sign)
                     for offset in [-.014, .014]
                     for x, d, z in [(-w0, w0-.035, z0), (w0, w0-.035, z0),
                                      (w1, w1-.035, z1), (-w1, w1-.035, z1)]]
            iron_mesh(f'{name}-inset-{axis}-{sign}', verts,
                      [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                       (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
                      'eiffel-inset', parent, .006)
            for side in [-1, 1]:
                bar(f'{name}-cross-{axis}-{sign}-{side}',
                    face_point(side*w0, w0+.008, z0, axis, sign),
                    face_point(-side*w1, w1+.008, z1, axis, sign),
                    thickness, .072, 'eiffel-bronze', parent)
            t = w0/(w0+w1)
            rivet(f'{name}-bolt-{axis}-{sign}', 0, w0+(w1-w0)*t+.037,
                  z0+(z1-z0)*t, axis, sign, thickness*.34/1.5, parent)


def tip_ball(parent):
    """A small round finial replaces the needle without widening the crown."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.064)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    verts = [(v.co.x, v.co.y, v.co.z+2.60) for v in bm.verts]
    faces = [tuple(v.index for v in face.verts) for face in bm.faces]
    bm.free()
    obj = mesh('eiffel-tower-tip-ball', verts, faces, 'eiffel-bronze', parent)
    obj.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
    return obj


def build():
    bronze_materials()
    root = empty('eiffel-tower')
    feet = []
    # Four continuous concave corner profiles, from splayed feet to a fine crown.
    profile = [(0.06, .82, .235), (.23, .735, .21), (.45, .64, .185),
               (.77, .59, .155), (1.02, .48, .135), (1.26, .40, .115),
               (1.52, .275, .102), (1.79, .183, .086), (2.05, .121, .073),
               (2.31, .079, .062), (2.43, .065, .058)]
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        feet.append(slab(f'foot-{i}', (sx*.82, sy*.82, .038), (.39, .39, .076),
                         'eiffel-bronze', root, .028))
        square_loft(f'column-{i}', [(z, sx*c, sy*c, w*1.5, w*1.5) for z, c, w in profile],
                    'eiffel-bronze', root, .042)
    for axis in range(2):
        for sign in [-1, 1]:
            arch(axis, sign, root)

    # Preserve the two thin decks; only their edges become softer.
    slab('first-deck', (0, 0, .79), (1.50, 1.50, .09), 'eiffel-deck', root, .027)
    slab('second-deck', (0, 0, 1.28), (1.04, 1.04, .078), 'eiffel-deck', root, .023)
    lattice('middle', .835, 1.24, .56, .408, .085, root)
    lattice('upper-low', 1.32, 1.68, .371, .221, .074, root)
    lattice('upper-mid', 1.68, 2.02, .221, .128, .060, root)
    lattice('upper-high', 2.02, 2.34, .128, .076, .048, root)
    square_loft('crown', [(2.35, 0, 0, .18, .18), (2.43, 0, 0, .16, .16),
                          (2.48, 0, 0, .075, .075)], 'eiffel-bronze', root, .018)
    square_loft('spire', [(2.45, 0, 0, .070, .070), (2.60, 0, 0, .060, .060)],
                'eiffel-bronze', root, .022)

    # Lift the decks slightly for substantial, readable toy proportions.
    # A modest transverse enlargement adds presence inside the normal height fit.
    # The concave profiles, open arch and thin deck heights stay intact.
    for obj in root.children:
        if obj.type != 'MESH':
            continue
        for vertex in obj.data.vertices:
            vertex.co.x *= 1.12
            vertex.co.y *= 1.12
            z = vertex.co.z
            if z <= .79:
                vertex.co.z = z*.88/.79
            elif z <= 1.28:
                vertex.co.z = .88+(z-.79)*.52/.49
            else:
                vertex.co.z = 1.40+(z-1.28)*(2.64-1.40)/(2.64-1.28)
    # Add the finial after proportion adjustments so it remains a true ball.
    tip_ball(root)
    base_vertices = [tuple(v.co) for foot in feet for v in foot.data.vertices]
    def pose(f):
        sx = interpolate(f, [(0, 1), (7, 1.055), (16, .975), (27, 1.035), (38, 1), (68, 1)])
        sz = interpolate(f, [(0, 1), (7, .90), (16, 1.035), (27, .96), (38, 1), (68, 1)])
        hop = interpolate(f, [(0, 0), (7, 0), (16, .10), (27, 0), (68, 0)])
        t = max(0, f-27)
        sway = math.sin(t*.28)*.035*max(0, 1-t/37)**2
        ground = min(-x*sx*math.sin(sway) + z*sz*math.cos(sway)
                     for x, y, z in base_vertices)
        return (0, 0, hop-ground-1.32), (0, sway, .12), (sx, sx, sz)
    keyframes(root, LAST, pose)
    return root
