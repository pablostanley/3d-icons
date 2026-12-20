"""A long diagonal cone with an open mouth and six separated confetti pieces."""
import math
from mathutils import Euler, Vector
from common import empty, lathe, sphere, tube, smooth_path, keyframes, interpolate
from models.forms import box

META = {'id': 'event', 'title': 'Event',
        'tags': 'party celebrate celebration confetti popper cone streamer fun launch',
        'look': 'a long purple party cone with a cream band, an open lilac rim and a small arc of confetti',
        'move': 'The cone squashes, then pops as confetti bursts out and settles into a colorful arc.'}
LAST = 68


def build():
    root = empty('event')
    cone = empty('event-cone-pivot', root)
    lathe('event-cone', [(.001, -1.20), (.065, -1.19), (.10, -1.12),
                        (.22, -.72), (.36, -.25), (.51, .25),
                        (.61, .58), (.615, .65), (.59, .69),
                        (.55, .65), (.53, .54), (.49, .43),
                        (.001, .43)], 'purple', cone, 96)
    # One slim, warm band leaves the long taper legible.
    lathe('event-band', [(.285, -.48), (.33, -.34), (.34, -.32),
                        (.355, -.35), (.31, -.50), (.295, -.51)], 'cream', cone, 96)
    lathe('event-mouth', [(.001, .49), (.38, .49), (.535, .50),
                         (.535, .475), (.38, .465), (.001, .465)], 'navy', cone, 80)
    rim = [(.585 * math.cos(j * math.tau / 80),
            .585 * math.sin(j * math.tau / 80), .65) for j in range(80)]
    tube('event-rim', rim, .06, 'lilac', cone, 20, closed=True)
    for obj in cone.children:
        for v in obj.data.vertices:
            v.co.x *= 1.18
            v.co.y *= 1.18
            v.co.z = .65 + (v.co.z - .65) * 1.16

    chunks = [(-.72, -.05, 1.06, 'sky', 'box', .105),
              (-.47, .02, 1.44, 'yellow', 'ball', .105),
              (.03, -.05, 1.57, 'red', 'box', .10),
              (.55, .02, 1.44, 'sky', 'box', .11),
              (.87, -.04, 1.04, 'green', 'ball', .11),
              (-.10, -.14, 1.28, 'yellow', 'box', .09)]

    def animate(pivot, loc, index):
        target = Vector(loc)
        origin = Vector((loc[0] * .14, loc[1] * .14, .58))
        def pose(f):
            travel = interpolate(f, [(0, 1), (9, 0), (12, 0), (21, 1.04),
                                     (32, .97), (46, 1), (68, 1)])
            pos = origin.lerp(target, travel)
            tumble = interpolate(f, [(0, 0), (9, 0), (21, 1), (34, -.13), (50, 0), (68, 0)])
            rot = (tumble * (index % 3 - 1) * 1.1,
                   tumble * (1 if index % 2 else -1) * 2.1, tumble * .8)
            scale = interpolate(f, [(0, 1), (9, .12), (12, .12), (21, 1.03), (34, 1), (68, 1)])
            return pos, rot, (scale, scale, scale)
        keyframes(pivot, LAST, pose)

    for i, (x, y, z, color, shape, radius) in enumerate(chunks):
        pivot = empty(f'event-confetti{i}-pivot', root)
        if shape == 'ball':
            sphere(f'event-confetti{i}', (0, 0, 0), (radius,) * 3, color, pivot)
        else:
            obj = box(f'event-confetti{i}', (0, 0, 0), (radius * 1.85, radius * 1.35, radius * 1.85), color, pivot, .045)
            matrix = Euler((.12, (i % 3 - 1) * .32, .20)).to_matrix()
            for v in obj.data.vertices:
                v.co = matrix @ v.co
        animate(pivot, (x, y, z), i)

    for j, (loc, color, sign) in enumerate([((.39, -.02, .99), 'pink', 1)]):
        pivot = empty(f'event-streamer{j}-pivot', root)
        path = smooth_path([(0, 0, 0), (.10 * sign, 0, .10),
                            (.08 * sign, .01, .24), (-.06 * sign, .01, .28),
                            (-.13 * sign, 0, .18), (-.07 * sign, 0, .12)], 10)
        tube(f'event-streamer{j}', path, .045, color, pivot, 20)
        animate(pivot, loc, 6 + j)

    def pop(f):
        s = interpolate(f, [(0, 1), (9, 1.06), (16, .97), (26, 1), (68, 1)])
        sz = interpolate(f, [(0, 1), (9, .80), (16, 1.055), (26, 1), (68, 1)])
        recoil = interpolate(f, [(0, 0), (12, 0), (17, -.08), (29, 0), (68, 0)])
        return (0, 0, recoil), (0, 0, 0), (s, s, sz)
    keyframes(cone, LAST, pop)
    # The opening leans toward the front camera, with its tip lower-left.
    keyframes(root, LAST, lambda f: ((0, 0, 0), (.42, .76, -.02), (1, 1, 1)))
    return root
