"""A round red mug on a saucer with two tapered curls of steam."""
import math
from common import empty, lathe, tube, smooth_path, keyframes
from models.forms import wisp

META = {'id': 'coffee', 'title': 'Coffee', 'tags': 'cafe cup mug saucer drink espresso morning hot steam',
        'look': 'a round red coffee mug on a cream saucer with two curls of steam',
        'move': 'It gives a warm wiggle as the steam rises and sways.'}
LAST = 68


def build():
    root = empty('coffee')
    cup = empty('coffee-cup-pivot', root)
    lathe('coffee-saucer', [(.001, -.80), (.45, -.80), (.78, -.765), (.98, -.69), (1.03, -.635), (1.015, -.585),
                            (.95, -.575), (.80, -.625), (.62, -.67), (.40, -.68), (.001, -.68)], 'cream', cup, 96)
    lathe('coffee-cup', [(.001, -.70), (.34, -.70), (.41, -.665), (.53, -.57), (.655, -.38), (.725, -.12),
                         (.745, .16), (.745, .36), (.73, .42), (.69, .45), (.645, .43), (.625, .37), (.62, .10),
                         (.56, -.20), (.40, -.42), (.001, -.45)], 'red', cup, 96)
    lathe('coffee-coffee', [(.001, .305), (.40, .305), (.60, .30), (.645, .285), (.63, .25), (.40, .24),
                            (.001, .24)], 'brown', cup, 96)
    # One fat ear-shaped handle, both ends buried in the wall.
    ear = smooth_path([(-.715, 0, .24), (-.87, 0, .26), (-1.05, 0, .15), (-1.06, 0, -.07),
                       (-.90, 0, -.23), (-.67, 0, -.30)], 12)
    tube('coffee-handle', ear, .092, 'red', cup, 24)

    for i, (x, y, base, height, side) in enumerate([(-.21, .10, .53, .50, 1), (.21, -.04, .50, .62, 1)]):
        pivot = empty(f'coffee-steam{i + 1}-pivot', root, (x, y, base))
        steps = 46
        path, radii = [], []
        for k in range(steps + 1):
            t = k / steps
            path.append((side * .105 * math.sin(math.tau * t) * (.55 + .45 * t), 0, height * t))
            # Slim at the cup, fullest just above the middle, a soft point on top.
            radii.append(.032 + .064 * math.sin(math.pi * min(1, t * .92 + .04)) ** .8)
        wisp(f'coffee-steam{i + 1}', path, radii, 'white', pivot, .013)

        def steam(f, i=i, x=x, y=y, base=base):
            env = math.sin(math.pi * f / LAST) ** 2
            return ((x + .035 * math.sin(f * .15 + i) * env, y, base + .05 * env),
                    (0, .14 * math.sin(f * .13 + i) * env, .5 * math.sin(f * .10) * env),
                    (1, 1, 1 + .10 * math.sin(f * .19 + i) * env))
        keyframes(pivot, LAST, steam)

    def warm(f):
        env = math.sin(math.pi * f / LAST) ** 2
        return (0, 0, 0), (.24, math.sin(f * .16) * .045 * env, math.sin(f * .16) * .025 * env), (1, 1, 1)
    keyframes(cup, LAST, warm)
    keyframes(root, LAST, lambda f: ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    return root
