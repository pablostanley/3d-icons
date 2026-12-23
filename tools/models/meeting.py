"""Two people built like the user icon, sharing one big speech bubble."""
import math
from common import empty, sphere, lathe, tube, smooth_path, keyframes, interpolate
from models.forms import box, fuse, wisp

META = {'id': 'meeting', 'title': 'Meeting',
        'tags': 'team people busts talk conversation speech bubble collaboration group discussion',
        'look': 'two people side by side under a big green speech bubble with three white dots',
        'move': 'The two people bob in turn as their speech bubble pops.'}
LAST = 68


def person(name, color, parent):
    pivot = empty(name + '-pivot', parent)
    body = lathe(name + '-shoulders', [(.001, -.42), (.40, -.42), (.52, -.41), (.575, -.36), (.585, -.27),
                                       (.56, -.13), (.49, .01), (.38, .12), (.25, .185), (.001, .20)],
                 color, pivot, 80)
    collar = tube(name + '-collar', [(.20 * math.cos(a), .20 * math.sin(a), .20)
                                     for a in [i * math.tau / 64 for i in range(64)]],
                  .055, 'white', pivot, 16, closed=True)
    for obj, depth in ((body, .68), (collar, .95)):
        for v in obj.data.vertices:
            v.co.y *= depth
    sphere(name + '-head', (0, 0, .50), (.335, .325, .335), 'yellow', pivot)
    return pivot


def build():
    root = empty('meeting')
    for i, (x, y, z, color) in enumerate([(-.53, .05, -.62, 'purple'), (.53, -.05, -.62, 'sky')]):
        pivot = person(f'meeting-person{i}', color, root)

        def talk(f, i=i, x=x, y=y, z=z):
            t = (f - (6 + 26 * i)) / 22
            bob = math.sin(math.pi * t) ** 2 if 0 < t < 1 else 0
            return (x, y, z + .045 * bob), (0, (.10 if i == 0 else -.10) * bob, 0), (1, 1, 1)
        keyframes(pivot, LAST, talk)

    center = (0, 0, .80)
    speech = empty('meeting-bubble-pivot', root, center)
    body = box('meeting-bubble-body', (0, 0, 0), (1.50, .50, .78), 'green', speech, .225)
    path = smooth_path([(-.02, 0, -.20), (-.03, 0, -.38), (-.13, 0, -.58)], 12)
    tail = wisp('meeting-bubble-tail', path, [.21 - .145 * k / (len(path) - 1) for k in range(len(path))],
                'green', speech)
    fuse([body, tail], 'meeting-bubble', 'green', .016)
    for i in range(3):
        sphere(f'meeting-dot{i}', ((i - 1) * .34, -.245, 0), (.11, .07, .11), 'white', speech)

    def pop(f):
        s = interpolate(f, [(0, 1), (6, .90), (11, 1.08), (19, 1), (32, .90), (37, 1.08), (45, 1), (LAST, 1)])
        return center, (0, 0, 0), (s, s, s)
    keyframes(speech, LAST, pop)
    keyframes(root, LAST, lambda f: ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    return root
