"""A toy arcade cabinet, chunky controls and glossy pixel screen."""
import math
from common import empty,sphere,lathe,keyframes,interpolate
from models.forms import box,prism
META={'id':'arcade','title':'Arcade','tags':'game gaming play retro cabinet joystick pixels','look':'a purple arcade cabinet with a dark screen and a red joystick','move':'The joystick wiggles, the buttons press and a pixel blinks.'}
LAST=68

def build():
    root=empty('arcade')
    # Broad purple shell, with a substantial control shelf and marquee.
    box('arcade-body',(0,.06,-.05),(1.25,.88,1.95),'purple',root,.13)
    box('arcade-base',(0,.015,-1.01),(1.34,1.02,.21),'navy',root,.085)
    box('arcade-lower-front',(0,-.405,-.67),(1.04,.10,.54),'navy',root,.07)
    box('arcade-coin-slot',(0,-.468,-.62),(.28,.065,.10),'lilac',root,.035)
    screen=empty('arcade-screen-pivot',root,(0,-.43,.35))
    box('arcade-screen-bezel',(0,0,0),(1.12,.19,.91),'navy',screen,.13)
    box('arcade-screen',(0,-.11,0),(.91,.13,.70),'lens-gloss',screen,.12)
    # A little invader and two large pixels, kept legible when reduced.
    for j,(x,z) in enumerate([(-.22,.08),(-.05,.08),(.12,.08),(-.22,-.09),(.12,-.09)]):
        box(f'arcade-alien{j}',(x,-.19,z),(.145,.07,.145),'green',screen,.025)
    blink=empty('arcade-pixel-pivot',screen,(.30,-.20,-.17))
    box('arcade-pixel',(0,0,0),(.15,.075,.15),'yellow',blink,.035)
    box('arcade-marquee',(0,-.055,.98),(1.35,1.02,.30),'navy',root,.10)
    box('arcade-marquee-face',(0,-.573,.98),(1.05,.09,.17),'sky',root,.07)
    for j,x in enumerate([-.23,0,.23]):sphere(f'arcade-marquee-dot{j}',(x,-.632,.98),(.055,.03,.055),'white',root)
    box('arcade-controls',(0,-.48,-.22),(1.38,.66,.22),'lilac',root,.09)
    stick=empty('arcade-joystick-pivot',root,(-.35,-.61,-.105))
    lathe('arcade-stick-base',[(.001,0),(.13,0),(.14,.04),(.11,.08),(.001,.08)],'navy',stick,48)
    lathe('arcade-stick',[(.001,.04),(.055,.04),(.055,.23),(.001,.23)],'navy',stick,32)
    sphere('arcade-ball',(0,0,.27),(.135,.135,.135),'red',stick)
    for j,(x,y,col) in enumerate([(.12,-.67,'yellow'),(.40,-.57,'sky')]):
        button=empty(f'arcade-button{j}-pivot',root,(x,y,-.085))
        lathe(f'arcade-button{j}',[(.001,-.02),(.105,-.02),(.12,.015),(.115,.065),(.08,.09),(.001,.09)],col,button,48)
        def press(f,j=j,x=x,y=y):
            t=(f-(25+j*12))/10;b=math.sin(math.pi*t)**2 if 0<t<1 else 0
            return (x,y,-.085-.06*b),(0,0,0),(1,1,1)
        keyframes(button,LAST,press)
    def wiggle(f):
        env=math.sin(math.pi*min(1,f/43))**2 if f<43 else 0
        return (-.35,-.61,-.105),(.18*math.sin(f*.35)*env,.28*math.sin(f*.48)*env,0),(1,1,1)
    keyframes(stick,LAST,wiggle)
    keyframes(blink,LAST,lambda f:((.30,-.20,-.17),(0,0,0),(1,1,1) if not 37<=f<=43 else (.01,.01,.01)))
    def bounce(f):
        z=interpolate(f,[(0,0),(44,0),(49,-.035),(55,.08),(62,-.015),(68,0)])
        return (0,0,z),(.055,0,0),(1,1,1)
    keyframes(root,LAST,bounce);# A broad, toy-like cabinet carries the same frame weight as the set.
    for o in root.children_recursive:
        if o.type=='MESH':
            for v in o.data.vertices:v.co.x*=1.25
        if o.type=='EMPTY':
            # Pivot X channels also expand with the cabinet.
            if o.animation_data:
                for layer in o.animation_data.action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for curve in bag.fcurves:
                                if curve.data_path=='location' and curve.array_index==0:
                                    for k in curve.keyframe_points:k.co.y*=1.25
            else:o.location.x*=1.25
    return root
