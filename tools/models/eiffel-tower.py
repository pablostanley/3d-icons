"""An inflated landmark: four bowed legs, open arches and pillowy tiers."""
import math
from common import empty, mesh, sphere, tube, smooth_path, keyframes, interpolate
from models.forms import fuse

META = {'id': 'eiffel-tower', 'title': 'Eiffel Tower',
        'tags': 'paris france travel landmark tower monument',
        'look': 'an inflated sky-blue Eiffel Tower with rounded arches and cobalt platforms',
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
            verts.append((radius * math.copysign(abs(c) ** .72, c),
                          radius * depth * math.copysign(abs(s) ** .72, s), z))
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
    # Four circular inflated legs bow inward, retaining a real arch on each side.
    legs = []
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        path = smooth_path([(sx * .82, sy * .48, -.98),
                            (sx * .60, sy * .39, -.70),
                            (sx * .46, sy * .30, -.42),
                            (sx * .43, sy * .28, -.25)], 10)
        legs.append(tube(f'eiffel-tower-leg{i}', path, .33, 'sky', root, 24))
    for sy in [-1, 1]:
        arch = [(.66 * math.cos(a), sy * .39, -.79 + .55 * math.sin(a))
                for a in [math.pi - j * math.pi / 40 for j in range(41)]]
        legs.append(tube('eiffel-tower-arch', arch, .245, 'sky', root, 24))
    for sx in [-1, 1]:
        arch = [(sx * .58, .40 * math.cos(a), -.75 + .48 * math.sin(a))
                for a in [math.pi - j * math.pi / 32 for j in range(33)]]
        legs.append(tube('eiffel-tower-side-arch', arch, .22, 'sky', root, 24))
    fuse(legs, 'eiffel-tower-legs-and-arches', 'sky', voxel=.025)

    cushion('eiffel-tower-platform1', -.07, 1.04, .35, .77, 'blue', root)
    rounded_tier('eiffel-tower-middle',
                 [(-.05, .69), (.01, .83), (.13, .82), (.30, .71),
                  (.48, .62), (.59, .60), (.65, .49)], .77, 'sky', root)
    cushion('eiffel-tower-platform2', .61, .75, .29, .81, 'blue', root)
    rounded_tier('eiffel-tower-spire',
                 [(.61, .36), (.68, .49), (.80, .47), (.98, .36),
                  (1.15, .25), (1.24, .18), (1.28, .08)], .88, 'sky', root)
    sphere('eiffel-tower-ball-tip', (0, 0, 1.29), (.15, .15, .16), 'sky', root)

    # Compress the vertical proportions so the tip cannot dominate camera fitting.
    for o in root.children_recursive:
        if o.type == 'MESH':
            for v in o.data.vertices:
                v.co.z *= .84

    def pose(f):
        sx = interpolate(f, [(0, 1), (7, 1.055), (16, .975), (27, 1.035), (38, 1), (68, 1)])
        sz = interpolate(f, [(0, 1), (7, .90), (16, 1.035), (27, .96), (38, 1), (68, 1)])
        hop = interpolate(f, [(0, 0), (7, 0), (16, .10), (27, 0), (68, 0)])
        t = max(0, f - 27)
        sway = math.sin(t * .28) * .045 * max(0, 1 - t / 37) ** 2
        return (0, 0, -1.10 * (1 - sz) + hop), (0, sway, 0), (sx, sx, sz)

    keyframes(root, LAST, pose)
    return root
