"""A thick green coin with a soft ring and a chunky white check."""
import math
from common import empty, tube, smooth_path, keyframes, interpolate
from models.forms import coin

META = {'id': 'success', 'title': 'Success', 'tags': 'check done complete approved yes badge',
        'look': 'a thick green coin with a soft inner ring and a chunky white check',
        'move': 'It pops up and the check gives a little bounce.'}
LAST = 68


def build():
    root = empty('success')
    coin('success-badge', 'green', root)
    mark = (0, -.27, 0)
    pivot = empty('success-check-pivot', root, mark)
    # Straight arms with one tight, soft elbow; optically centered in the ring.
    points = [(-.40, 0, -.01), (-.28, 0, -.13), (-.165, 0, -.24), (-.11, 0, -.27),
              (-.055, 0, -.24), (.15, 0, .005), (.40, 0, .30)]
    tube('success-check', smooth_path(points, 8), .14, 'white', pivot, 24)

    def badge_pose(f):
        s = interpolate(f, [(0, 1), (5, .84), (12, 1.05), (20, .98), (28, 1), (LAST, 1)])
        z = interpolate(f, [(0, 0), (5, -.13), (12, .05), (20, -.02), (28, 0), (LAST, 0)])
        turn = interpolate(f, [(0, 0), (5, -.25), (14, .30), (24, -.08), (34, 0), (LAST, 0)])
        return (0, 0, z), (0, 0, turn), (s, s, s)

    def check(f):
        t = max(0, f - 18)
        fade = max(0, 1 - t / 40) ** 2
        return (0, mark[1], math.sin(t * .34) * .07 * fade), (0, math.sin(t * .44) * .16 * fade, 0), (1, 1, 1)

    keyframes(root, LAST, badge_pose)
    keyframes(pivot, LAST, check)
    return root
