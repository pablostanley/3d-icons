"""A stout party popper with streamers and big confetti bursting from its mouth."""
import math
from mathutils import Euler, Vector
from common import empty, lathe, sphere, tube, smooth_path, keyframes, interpolate
from models.forms import box

META = {'id': 'event', 'title': 'Event',
        'tags': 'party celebrate celebration confetti popper cone streamer fun launch',
        'look': 'a stout purple party popper with yellow bands, curling streamers and big confetti',
        'move': 'The cone squashes, then pops as streamers and confetti burst out and settle.'}
LAST = 68
TIP, MOUTH, RADIUS = -1.25, .28, .60


def wall(z):
    """Cone radius at a height."""
    return .10 + (RADIUS - .10) * (z - TIP) / (MOUTH - TIP)


def build():
    root = empty('event')
    cone = empty('event-cone-pivot', root)
    lathe('event-cone', [(.001, TIP - .06), (.07, TIP - .045), (.115, TIP + .03), (wall(-.8), -.8),
                         (wall(-.3), -.3), (wall(MOUTH), MOUTH), (RADIUS - .03, MOUTH + .03),
                         (RADIUS - .07, MOUTH), (wall(-.3) - .08, -.3), (.18, -.72), (.001, -.74)],
          'purple', cone, 96)
    for i, z in enumerate((-.80, -.30)):
        h = .085
        lathe(f'event-band{i}', [(wall(z - h) - .03, z - h), (wall(z - h) + .015, z - h + .01),
                                 (wall(z) + .03, z), (wall(z + h) + .015, z + h - .01),
                                 (wall(z + h) - .03, z + h)], 'yellow', cone, 96)
    tube('event-rim', [(RADIUS * math.cos(a), RADIUS * math.sin(a), MOUTH)
                       for a in [i * math.tau / 80 for i in range(80)]], .075, 'yellow', cone, 20, closed=True)

    def burst(pivot, target, index, start=.10, spin=1):
        target = Vector(target)
        origin = Vector((target.x * .15, target.y * .15, start))

        def pose(f):
            travel = interpolate(f, [(0, 1), (9, 0), (12, 0), (21, 1.06), (32, .97), (46, 1), (LAST, 1)])
            tumble = interpolate(f, [(0, 0), (9, 0), (21, 1), (34, -.13), (50, 0), (LAST, 0)]) * spin
            s = interpolate(f, [(0, 1), (9, .10), (12, .10), (21, 1.04), (34, 1), (LAST, 1)])
            rot = (tumble * (index % 3 - 1) * 1.1, tumble * (1 if index % 2 else -1) * 1.9, tumble * .8)
            return origin.lerp(target, travel), rot, (s, s, s)
        keyframes(pivot, LAST, pose)

    # A loose fan around the cone's axis, staggered in depth.
    pieces = [(-.66, .10, .74, 'sky', 'chip'), (-.40, -.22, 1.16, 'red', 'ball'),
              (.02, .16, 1.34, 'yellow', 'chip'), (.46, -.18, 1.14, 'green', 'chip'),
              (.76, .10, .70, 'pink', 'ball')]
    for i, (x, y, z, color, shape) in enumerate(pieces):
        pivot = empty(f'event-confetti{i}-pivot', root)
        if shape == 'ball':
            sphere(f'event-confetti{i}', (0, 0, 0), (.115,) * 3, color, pivot)
        else:
            chip = box(f'event-confetti{i}', (0, 0, 0), (.27, .11, .27), color, pivot, .05)
            turn = Euler((-.25, (.5, 0, -.35, .4)[i % 4], .3)).to_matrix()
            for v in chip.data.vertices:
                v.co = turn @ v.co
        burst(pivot, (x, y, z), i)

    # Springy streamers start inside the mouth and curl outward.
    for j, (side, color) in enumerate([(-1, 'pink'), (1, 'sky')]):
        pivot = empty(f'event-streamer{j}-pivot', root)
        coil = []
        for k in range(70):
            t = k / 69
            a = t * math.tau * 1.15
            r = .12 * min(1, t * 3)
            coil.append((side * (.10 + .24 * t) + r * math.cos(a), r * math.sin(a), -.25 + 1.02 * t))
        tube(f'event-streamer{j}', smooth_path(coil[::3], 4), .055, color, pivot, 16)
        burst(pivot, (0, 0, .12), 6 + j, -.45, spin=0)

    def pop(f):
        s = interpolate(f, [(0, 1), (9, 1.07), (16, .97), (26, 1), (LAST, 1)])
        sz = interpolate(f, [(0, 1), (9, .82), (16, 1.055), (26, 1), (LAST, 1)])
        recoil = interpolate(f, [(0, 0), (12, 0), (17, -.08), (29, 0), (LAST, 0)])
        return (0, 0, recoil), (0, 0, 0), (s, s, sz)
    keyframes(cone, LAST, pop)
    # Lean up and to the right; only a slight nod keeps the side views readable.
    keyframes(root, LAST, lambda f: ((0, 0, 0), (.17, .58, -.02), (1, 1, 1)))
    return root
