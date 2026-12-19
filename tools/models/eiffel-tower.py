"""A tall, inflated Eiffel Tower with four open arches and warm amber tiers."""
import math
from common import empty, mesh, sphere, tube, smooth_path, keyframes, interpolate
from models.forms import fuse

META = {'id': 'eiffel-tower', 'title': 'Eiffel Tower',
        'tags': 'paris france travel landmark tower monument',
        'look': 'a tall amber Eiffel Tower with rounded open arches, warm brown platforms and a red tip',
        'move': 'It crouches, hops and sways a little.'}
LAST = 68


def rounded_tier(name, rings, depth, color, parent):
    """A curved squircle loft, with rounded shoulders instead of planar frusta."""
    sides = 64
    verts, faces = [], []
    for z, radius in rings:
        for j in range(sides):
            angle = j * math.tau / sides
            c, s = math.cos(angle), math.sin(angle)
            verts.append((radius * math.copysign(abs(c) ** .60, c),
                          radius * depth * math.copysign(abs(s) ** .60, s), z))
    for i in range(len(rings) - 1):
        for j in range(sides):
            k = i * sides + j
            faces.append((k, i * sides + (j + 1) % sides,
                          (i + 1) * sides + (j + 1) % sides, k + sides))
    faces.extend([tuple(reversed(range(sides))),
                  tuple((len(rings) - 1) * sides + j for j in range(sides))])
    return mesh(name, verts, faces, color, parent)


def cushion(name, z, radius, height, depth, color, parent):
    rings = [(z + height * h, radius * r) for h, r in
             [(-.50, .05), (-.48, .48), (-.40, .80), (-.25, .95),
              (0, 1), (.25, .95), (.40, .80), (.48, .48), (.50, .05)]]
    return rounded_tier(name, rings, depth, color, parent)


def build():
    root = empty('eiffel-tower')
    # The 1.5-wide base curves inward to the first deck, leaving a broad
    # rounded opening on all four faces. Fuse the arches into the soft legs.
    legs = []
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        path = smooth_path([(sx * .60, sy * .60, .16),
                            (sx * .47, sy * .47, .37),
                            (sx * .36, sy * .36, .58),
                            (sx * .30, sy * .30, .70)], 10)
        legs.append(tube(f'eiffel-tower-leg{i}', path, .16, 'amber', root, 24))
    for axis in range(2):
        for sign in [-1, 1]:
            arch = []
            for j in range(41):
                a = math.pi - j * math.pi / 40
                across = .60 * math.cos(a)
                inward = sign * (.60 - .28 * math.sin(a))
                x, y = (across, inward) if axis == 0 else (inward, across)
                arch.append((x, y, .16 + .54 * math.sin(a)))
            legs.append(tube('eiffel-tower-arch', arch, .14, 'amber', root, 24))
    base = fuse(legs, 'eiffel-tower-legs-and-arches', 'amber', voxel=.012)
    # Put the lowest evaluated surface exactly on z=0; all squash happens
    # around that planted base, rather than around the tower's center.
    import bpy
    base.modifiers['Smoother'].levels = 1
    bpy.context.view_layer.update()
    evaluated = base.evaluated_get(bpy.context.evaluated_depsgraph_get())
    surface = evaluated.to_mesh()
    bottom = min(v.co.z for v in surface.vertices)
    base_vertices = [(v.co.x, v.co.y, v.co.z - bottom) for v in surface.vertices]
    evaluated.to_mesh_clear()
    base.modifiers['Smoother'].levels = 0
    for v in base.data.vertices:
        v.co.z -= bottom

    cushion('eiffel-tower-platform1', .86, .50, .14, 1, 'brown', root)
    rounded_tier('eiffel-tower-middle',
                 [(.88, .18), (.92, .245), (.98, .26), (1.08, .235),
                  (1.27, .19), (1.43, .155), (1.51, .13)], 1, 'amber', root)
    cushion('eiffel-tower-platform2', 1.50, .25, .105, 1, 'brown', root)
    rounded_tier('eiffel-tower-spire',
                 [(1.51, .09), (1.55, .13), (1.62, .13), (1.78, .108),
                  (1.98, .08), (2.13, .06), (2.20, .045)], 1, 'amber', root)
    cushion('eiffel-tower-top-deck', 2.17, .10, .065, 1, 'brown', root)
    tube('eiffel-tower-antenna', [(0, 0, 2.19), (0, 0, 2.32)], .045, 'amber', root, 24)
    sphere('eiffel-tower-ball-tip', (0, 0, 2.34), (.06, .06, .06), 'red', root)

    def pose(f):
        sx = interpolate(f, [(0, 1), (7, 1.055), (16, .975), (27, 1.035), (38, 1), (68, 1)])
        sz = interpolate(f, [(0, 1), (7, .90), (16, 1.035), (27, .96), (38, 1), (68, 1)])
        hop = interpolate(f, [(0, 0), (7, 0), (16, .10), (27, 0), (68, 0)])
        t = max(0, f - 27)
        sway = math.sin(t * .28) * .035 * max(0, 1 - t / 37) ** 2
        # Keep the lowest foot on the floor as the tower rocks after landing.
        ground = min(-x * sx * math.sin(sway) + z * sz * math.cos(sway)
                     for x, y, z in base_vertices)
        return (0, 0, hop - ground), (0, sway, 0), (sx, sx, sz)

    keyframes(root, LAST, pose)
    return root
