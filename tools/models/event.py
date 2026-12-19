"""A diagonal party popper with an external fan of chunky confetti."""
import math
from mathutils import Euler, Vector
from common import empty, lathe, sphere, tube, smooth_path, keyframes, interpolate
from models.forms import box

META = {'id': 'event', 'title': 'Event',
        'tags': 'party celebrate celebration confetti popper fun launch',
        'look': 'a tilted striped party popper bursting with chunky confetti and curly streamers',
        'move': 'It squashes, pops, and sends the confetti tumbling into a colorful fan.'}
LAST = 68
FIT_EXCLUDE = ('event-confetti0', 'event-confetti1', 'event-confetti4', 'event-confetti5')


def build():
    root = empty('event')
    cone = empty('event-cone-pivot', root)
    lathe('event-cone', [(.001, -1.20), (.11, -1.19), (.21, -1.05),
                       (.37, -.79), (.56, -.44), (.73, -.10),
                       (.81, .12), (.81, .23), (.77, .29),
                       (.71, .25), (.67, -.03), (.53, -.25),
                       (.30, -.36), (.001, -.38)], 'purple', cone, 96)
    for i, (z, r, w) in enumerate([(-.76, .39, .19), (-.25, .66, .23)]):
        lathe(f'event-band{i}', [(r - .07, z - w / 2), (r + .04, z + w / 2),
                                (r + .075, z + w / 2 + .005),
                                (r + .085, z + w / 2 - .035),
                                (r - .025, z - w / 2 - .025)],
              'yellow' if i == 0 else 'pink', cone, 96)
    lathe('event-mouth', [(.001, -.33), (.30, -.33), (.45, -.29),
                         (.44, -.27), (.001, -.27)], 'navy', cone, 64)
    rim = [(.755 * math.cos(j * math.tau / 80),
            .755 * math.sin(j * math.tau / 80), .25) for j in range(80)]
    tube('event-rim', rim, .08, 'lilac', cone, 20, closed=True)
    for o in cone.children:
        for v in o.data.vertices:
            v.co.x *= 1.14
            v.co.y *= 1.14
            v.co.z = .25 + (v.co.z - .25) * 1.12

    # All pieces sit beyond the mouth plane, with visible air between cone and fan.
    chunks = [(-.76, -.08, .78, 'sky', 'box', .22),
              (-.63, .04, 1.28, 'red', 'ball', .22),
              (-.25, -.03, 1.25, 'yellow', 'box', .23),
              (.10, -.25, .78, 'red', 'ball', .22),
              (.44, .02, 1.27, 'sky', 'box', .22),
              (.87, -.02, .83, 'green', 'box', .22)]

    def animate(pivot, loc, index):
        target = Vector((loc[0], loc[1] - .60, loc[2] + .13))
        origin = Vector((loc[0] * .14, loc[1] * .14, .06))

        def pose(f):
            travel = interpolate(f, [(0, 1), (9, 0), (12, 0), (21, 1.05),
                                     (32, .96), (46, 1), (68, 1)])
            pos = origin.lerp(target, travel)
            tumble = interpolate(f, [(0, 0), (9, 0), (21, 1), (34, -.13), (50, 0), (68, 0)])
            rot = (tumble * (index % 3 - 1) * 1.1,
                   tumble * (1 if index % 2 else -1) * 2.1,
                   tumble * .8)
            scale = interpolate(f, [(0, 1), (9, .12), (12, .12), (21, 1.03), (34, 1), (68, 1)])
            return pos, rot, (scale, scale, scale)

        keyframes(pivot, LAST, pose)

    for i, (x, y, z, color, shape, radius) in enumerate(chunks):
        p = empty(f'event-confetti{i}-pivot', root)
        if shape == 'ball':
            sphere(f'event-confetti{i}', (0, 0, 0), (radius,) * 3, color, p)
        else:
            o = box(f'event-confetti{i}', (0, 0, 0), (radius * 1.85, radius * 1.55, radius * 1.85), color, p, .10)
            matrix = Euler((.14, (i % 3 - 1) * .30, .22)).to_matrix()
            for v in o.data.vertices:
                v.co = matrix @ v.co
        animate(p, (x, y, z), i)

    for j, (loc, color, sign) in enumerate([((-.38, -.08, .68), 'orange', -1),
                                           ((.43, .18, .67), 'pink', 1)]):
        p = empty(f'event-streamer{j}-pivot', root)
        path = smooth_path([(0, 0, 0), (.16 * sign, 0, .15),
                            (.13 * sign, .01, .35), (-.05 * sign, .02, .43),
                            (-.20 * sign, 0, .32), (-.14 * sign, 0, .21)], 10)
        tube(f'event-streamer{j}', path, .10, color, p, 20)
        animate(p, loc, 6 + j)

    def pop(f):
        s = interpolate(f, [(0, 1), (9, 1.06), (16, .97), (26, 1), (68, 1)])
        sz = interpolate(f, [(0, 1), (9, .80), (16, 1.055), (26, 1), (68, 1)])
        recoil = interpolate(f, [(0, 0), (12, 0), (17, -.08), (29, 0), (68, 0)])
        return (0, 0, recoil), (0, 0, 0), (s, s, sz)

    keyframes(cone, LAST, pop)
    # Tilt 35 degrees; turn the mouth slightly away from the elevated cameras.
    keyframes(root, LAST, lambda f: ((0, 0, 0), (-.80, .61, -.08), (1, 1, 1)))
    return root
