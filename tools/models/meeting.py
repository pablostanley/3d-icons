"""Two friendly shoulder busts with one small puffy conversation bubble."""
import math
from common import empty, sphere, keyframes, interpolate
from models.forms import box, prism, fuse

META = {'id': 'meeting', 'title': 'Meeting',
        'tags': 'team people busts talk conversation speech bubble collaboration group discussion',
        'look': 'two colorful person busts beneath a small cream speech bubble',
        'move': 'The two busts bob in turn as their speech bubble pops.'}
LAST = 68


def bust(name, color, parent, scale=1):
    pivot = empty(name + '-pivot', parent)
    # Rounded shoulder silhouette with a broad, flat baseline, like user.
    points = [(-.55, -.48), (-.57, -.34), (-.52, -.12), (-.42, .04),
              (-.26, .14), (0, .18), (.26, .14), (.42, .04),
              (.52, -.12), (.57, -.34), (.55, -.48)]
    prism(name + '-shoulders', points, .63, color, pivot, bevel=.15)
    sphere(name + '-collar', (0, -.005, .20), (.23, .265, .065), 'cream', pivot)
    sphere(name + '-head', (0, -.015, .51), (.34, .32, .34), 'amber', pivot)
    for child in pivot.children:
        for v in child.data.vertices:
            v.co *= scale
    return pivot


def bubble(name, loc, size, color, parent, tail_side=-1):
    x, y, z = loc
    w, d, h = size
    body = box(name + '-body', loc, size, color, parent, min(h * .38, d * .45))
    tail = prism(name + '-tail', [(x + tail_side * w * .29, z - h * .22),
                                 (x + tail_side * w * .38, z - h * .75),
                                 (x - tail_side * w * .02, z - h * .33)], d * .77, color, parent, bevel=.08)
    for v in tail.data.vertices:
        v.co.y += y
    return fuse([body, tail], name, color, voxel=.014)


def build():
    root = empty('meeting')
    for i, (x, y, z, color) in enumerate([(-.48, .04, -.34, 'purple'),
                                          (.48, -.06, -.34, 'sky')]):
        pivot = bust(f'meeting-person{i}', color, root)
        def talk(f, i=i, x=x, y=y, z=z):
            t = (f - (6 + 26 * i)) / 22
            bob = math.sin(math.pi * t) ** 2 if 0 < t < 1 else 0
            return (x, y, z + .075 * bob), (0, (-.06 if i == 0 else .06) * bob, 0), (1, 1, 1)
        keyframes(pivot, LAST, talk)
    speech = empty('meeting-bubble-pivot', root)
    bubble('meeting-bubble', (0, .03, .94), (1.28, .44, .56), 'cream', speech)
    for i in range(3):
        sphere(f'meeting-dot{i}', ((i - 1) * .24, -.21, .95), (.065, .04, .065), 'brown', speech)
    # Move the pivot to the bubble center after meshing to retain the approved surface.
    for child in speech.children:
        for vertex in child.data.vertices:
            vertex.co.y -= .03
            vertex.co.z -= .94
    def pop(f):
        scale = interpolate(f, [(0, 1), (6, .90), (11, 1.10), (19, 1),
                                (32, .90), (37, 1.10), (45, 1), (68, 1)])
        return (0, .03, .94), (0, 0, 0), (scale, scale, scale)
    keyframes(speech, LAST, pop)
    keyframes(root, LAST, lambda f: ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    return root
