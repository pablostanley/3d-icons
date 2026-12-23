"""Success's red sibling: the same coin with a chunky white X."""
import math
from common import empty, tube, keyframes, interpolate
from models.forms import coin, fuse

META = {'id': 'failure', 'title': 'Failure', 'tags': 'error failed cancel close no wrong badge',
        'look': 'a thick red coin with a soft inner ring and a chunky white X',
        'move': 'It pops up, shakes no and settles.'}
LAST = 68


def build():
    root = empty('failure')
    coin('failure-badge', 'red', root)
    a = .30
    arms = [tube(f'failure-arm{i}', [(-a, -.27, -a * s), (0, -.27, 0), (a, -.27, a * s)], .145, 'white', root, 24)
            for i, s in enumerate((1, -1))]
    fuse(arms, 'failure-cross', 'white', .016)

    def pose(f):
        s = interpolate(f, [(0, 1), (5, .84), (12, 1.04), (20, .98), (27, 1), (LAST, 1)])
        z = interpolate(f, [(0, 0), (5, -.12), (12, .035), (20, -.02), (27, 0), (LAST, 0)])
        t = max(0, f - 14)
        shake = math.sin(t * .53) * .42 * max(0, 1 - t / 46) ** 2
        return (shake * .12, 0, z), (0, 0, shake), (s, s, s)

    keyframes(root, LAST, pose)
    return root
