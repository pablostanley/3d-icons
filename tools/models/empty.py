"""An open cardboard box with four relaxed flaps and nothing inside."""
from common import empty, keyframes, interpolate
from models.forms import box, fuse

META = {'id': 'empty', 'title': 'Empty',
        'tags': 'box nothing no results empty state package cardboard',
        'look': 'an open cardboard box with four loose flaps and nothing inside',
        'move': 'The flaps flutter open, and the box hops and tips to show there is nothing inside.'}
LAST = 68
W, D, H, T = 1.62, 1.30, 1.06, .13


def build():
    root = empty('empty')
    body = empty('empty-box-pivot', root)
    top, bottom = .22, .22 - H
    mid = (top + bottom) / 2
    walls = [box('empty-floor', (0, 0, bottom + T / 2), (W, D, T), 'amber', body, .045)]
    for label, s in (('front', -1), ('back', 1)):
        walls.append(box(f'empty-{label}', (0, s * (D - T) / 2, mid), (W, T, H), 'amber', body, .045))
    for i, s in enumerate((-1, 1)):
        walls.append(box(f'empty-side{i}', (s * (W - T) / 2, 0, mid), (T, D, H), 'amber', body, .045))
    fuse(walls, 'empty-carton', 'amber', .018)
    # Packing tape under the opening, and a small shipping label.
    box('empty-tape', (0, -D / 2 - .004, top - .29), (.27, .03, .58), 'cream', body, .014)
    box('empty-label', (.50, -D / 2 - .006, bottom + .22), (.36, .035, .22), 'white', body, .016)
    box('empty-label-line', (.50, -D / 2 - .022, bottom + .22), (.22, .03, .05), 'brown', body, .014)
    # (hinge, bend axis, outward sign, size, resting angle from upright)
    flaps = [((0, -(D - T) / 2, top), 0, 1, (W - .08, .125, .50), 1.92),
             ((0, (D - T) / 2, top), 0, -1, (W - .08, .125, .50), .55),
             ((-(W - T) / 2, 0, top), 1, -1, (.125, D - .14, .52), 1.02),
             (((W - T) / 2, 0, top), 1, 1, (.125, D - .14, .52), 1.22)]
    for i, (loc, axis, sign, size, rest) in enumerate(flaps):
        pivot = empty(f'empty-flap{i}-pivot', body, loc)
        box(f'empty-flap{i}', (0, 0, size[2] / 2 - .02), size, 'wood', pivot, .058)

        def flap(f, loc=loc, axis=axis, sign=sign, rest=rest, i=i):
            angle = interpolate(f, [(0, rest), (7, rest * .45), (17 + i, rest + .28), (27 + i, rest - .08),
                                    (36, rest), (LAST, rest)])
            rot = [0, 0, 0]
            rot[axis] = sign * angle
            return loc, rot, (1, 1, 1)
        keyframes(pivot, LAST, flap)

    def hop(f):
        z = interpolate(f, [(0, 0), (25, 0), (31, -.05), (39, .09), (47, 0), (54, .025), (62, 0), (LAST, 0)])
        tip = interpolate(f, [(0, .40), (28, .40), (39, .56), (47, .36), (57, .40), (LAST, .40)])
        side = interpolate(f, [(0, 0), (30, 0), (40, -.09), (49, .04), (60, 0), (LAST, 0)])
        return (0, 0, z), (tip, side, 0), (1, 1, 1)
    keyframes(body, LAST, hop)
    keyframes(root, LAST, lambda f: ((0, 0, 0), (0, 0, 0), (1, 1, 1)))
    return root
