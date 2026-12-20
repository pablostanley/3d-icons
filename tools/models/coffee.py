"""A tall rounded red cup with a small loop, cream saucer and puffy steam."""
import math
from common import empty, lathe, tube, smooth_path, keyframes
from models.forms import fuse

META = {'id': 'coffee', 'title': 'Coffee', 'tags': 'cafe cup mug saucer drink espresso morning hot steam',
        'look': 'a tall round red coffee cup with a small handle, cream saucer and two short steam curls',
        'move': 'It gives a warm wiggle as the steam rises and sways.'}
LAST = 68


def build():
    root = empty('coffee')
    cup = empty('coffee-cup-pivot', root)
    lathe('coffee-saucer', [(.001, -.77), (.47, -.77), (.80, -.75),
                          (.98, -.70), (1.02, -.64), (1.01, -.59),
                          (.95, -.55), (.86, -.56), (.67, -.61),
                          (.40, -.63), (.001, -.63)], 'cream', cup, 96)
    lathe('coffee-cup', [(.001, -.65), (.32, -.65), (.48, -.61),
                       (.60, -.51), (.69, -.32), (.745, -.06),
                       (.76, .22), (.75, .48), (.73, .60),
                       (.69, .65), (.63, .65), (.60, .60),
                       (.61, .47), (.62, .20), (.59, -.11),
                       (.49, -.36), (.33, -.45), (.001, -.45)], 'red', cup, 96)
    lathe('coffee-inner-lip', [(.60, .50), (.60, .60), (.62, .642),
                             (.66, .655), (.70, .645), (.715, .62),
                             (.69, .598), (.64, .59), (.63, .50)], 'cream', cup, 96)
    lathe('coffee-coffee', [(.001, .548), (.36, .548), (.56, .54),
                          (.61, .52), (.59, .49), (.35, .48),
                          (.001, .48)], 'brown', cup, 96)
    # Outer loop height .46 versus a 1.30-high cup: about one third.
    points = [(-.79 - .18 * math.cos(t), 0, .10 + .16 * math.sin(t))
              for t in [i * math.tau / 64 for i in range(64)]]
    tube('coffee-handle', points, .07, 'red', cup, 20, closed=True)
    for i, (x, z, h) in enumerate([(-.24, .842, .18), (.25, .862, .20)]):
        pivot = empty(f'coffee-steam{i + 1}-pivot', root)
        path = smooth_path([(0, 0, 0), (-.06, 0, h * .25),
                            (.06, 0, h * .70), (0, 0, h)], 10)
        wisp = tube(f'coffee-steam{i + 1}', path, .105, 'cream', pivot, 16)
        fuse([wisp], f'coffee-steam{i + 1}', 'cream', .018)
        def steam(f, i=i, x=x, z=z):
            env = math.sin(math.pi * f / LAST) ** 2
            return (x + .045 * math.sin(f * .15 + i) * env, -.02, z + .035 * env), (0, .12 * math.sin(f * .13 + i) * env, 0), (1, 1, 1 + .035 * env)
        keyframes(pivot, LAST, steam)
    def warm(f):
        env = math.sin(math.pi * f / LAST) ** 2
        return (0, 0, 0), (.20, math.sin(f * .16) * .045 * env, math.sin(f * .16) * .025 * env), (1, 1, 1)
    keyframes(cup, LAST, warm)
    keyframes(root, LAST, lambda f: ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    return root
