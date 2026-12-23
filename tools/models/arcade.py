"""A classic upright cabinet: shaped sides, a recessed screen and big controls."""
import math
from mathutils import Euler
from common import empty, sphere, lathe, tube, keyframes, interpolate
from models.forms import box, slab

META = {'id': 'arcade', 'title': 'Arcade', 'tags': 'game gaming play retro cabinet joystick pixels',
        'look': 'a purple arcade cabinet with a recessed screen, a pixel heart and a red joystick',
        'move': 'The joystick wiggles, the buttons press and a pixel blinks.'}
LAST = 68
LEAN = -.24     # the screen tips back
DESK = .36      # the control deck tips toward the player


def build():
    root = empty('arcade')
    # Side silhouettes are (depth, height); negative depth faces the player.
    side = [(.52, -1.12), (-.46, -1.12), (-.46, -.50), (-.74, -.36), (-.74, -.13), (-.36, .03),
            (-.22, .62), (-.52, .74), (-.52, 1.12), (.52, 1.12)]
    for i, s in enumerate((-1, 1)):
        slab(f'arcade-side{i}', side, s * .62, .17, 'purple', root, .06)
    # Everything between the sides sits further back, so the screen is a real recess.
    slab('arcade-core', [(.45, -1.06), (-.36, -1.06), (-.36, -.46), (-.30, -.10), (-.16, .08), (-.02, .70),
                         (-.02, 1.05), (.45, 1.05)], 0, 1.16, 'navy', root, .03)
    slab('arcade-deck', [(-.20, -.44), (-.46, -.44), (-.70, -.33), (-.70, -.17), (-.30, -.015), (-.20, -.015)],
         0, 1.14, 'lilac', root, .04)
    box('arcade-marquee', (0, -.25, .925), (1.14, .46, .30), 'yellow', root, .07)
    for j, x in enumerate((-.29, 0, .29)):
        sphere(f'arcade-bulb{j}', (x, -.485, .925), (.075, .045, .075), 'white', root)
    box('arcade-door', (0, -.375, -.76), (.60, .08, .40), 'lilac', root, .035)
    box('arcade-coin-slot', (0, -.42, -.74), (.07, .05, .20), 'navy', root, .02)

    screen = empty('arcade-screen-pivot', root, (0, -.145, .345))
    screen.rotation_quaternion = Euler((LEAN, 0, 0)).to_quaternion()
    box('arcade-screen', (0, .02, 0), (1.08, .06, .62), 'lens-gloss', screen, .025)
    pixel = .098
    heart = ['.#.#.', '#####', '#####', '.###.', '..#..']
    n = 0
    for r, row in enumerate(heart):
        for c, mark in enumerate(row):
            if mark == '#':
                box(f'arcade-heart{n}', (.07 + (c - 2) * pixel, -.02, (2 - r) * pixel), (pixel * .94, .05, pixel * .94),
                    'pink', screen, .018)
                n += 1
    box('arcade-score', (-.37, -.02, .20), (.18, .05, .07), 'sky', screen, .018)
    spot = (.42, -.02, -.18)
    blink = empty('arcade-pixel-pivot', screen, spot)
    box('arcade-pixel', (0, 0, 0), (.12, .05, .12), 'green', blink, .02)

    def on_deck(y):
        return -.17 + (y + .70) * (.155 / .40)
    tilt = (DESK, 0, 0)
    seat = (-.33, -.50, on_deck(-.50))
    stick = empty('arcade-joystick-pivot', root, seat)
    lathe('arcade-stick-base', [(.001, -.02), (.15, -.02), (.16, .02), (.13, .055), (.001, .06)], 'navy', stick, 48)
    tube('arcade-stick', [(0, 0, .03), (0, 0, .12), (0, 0, .22)], .042, 'navy', stick, 20)
    sphere('arcade-ball', (0, 0, .30), (.135, .135, .135), 'red', stick)
    for j, (x, y, color) in enumerate([(.09, -.56, 'red'), (.37, -.47, 'yellow')]):
        place = (x, y, on_deck(y))
        button = empty(f'arcade-button{j}-pivot', root, place)
        lathe(f'arcade-button{j}', [(.001, -.03), (.12, -.03), (.13, .01), (.12, .055), (.085, .08), (.001, .085)],
              color, button, 48)

        def press(f, j=j, place=place):
            t = (f - (25 + j * 12)) / 10
            b = math.sin(math.pi * t) ** 2 if 0 < t < 1 else 0
            return (place[0], place[1], place[2] - .045 * b), tilt, (1, 1, 1)
        keyframes(button, LAST, press)

    def wiggle(f):
        env = math.sin(math.pi * f / 43) ** 2 if f < 43 else 0
        return seat, (.12 + .20 * math.sin(f * .35) * env, .34 * math.sin(f * .48) * env, 0), (1, 1, 1)
    keyframes(stick, LAST, wiggle)
    keyframes(blink, LAST, lambda f: (spot, (0, 0, 0), (.01,) * 3 if 10 <= f <= 16 or 37 <= f <= 43 else (1, 1, 1)))

    def bounce(f):
        z = interpolate(f, [(0, 0), (44, 0), (49, -.035), (55, .08), (62, -.015), (LAST, 0)])
        return (0, 0, z), (.10, 0, 0), (1, 1, 1)
    keyframes(root, LAST, bounce)
    return root
