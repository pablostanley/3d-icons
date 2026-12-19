"""A visibly empty carton with four thick hinged flaps."""
import math
from common import empty,keyframes,interpolate
from models.forms import box
META={'id':'empty','title':'Empty','tags':'box nothing no results empty state package cardboard','look':'an empty cardboard box with all four flaps open','move':'The flaps open, and the box hops and tips to show there is nothing inside.'}
LAST=68

def build():
    root=empty('empty')
    body=empty('empty-box-pivot',root)
    box('empty-floor',(0,0,-.82),(1.32,1.18,.18),'wood',body,.07)
    box('empty-front',(0,-.56,-.25),(1.32,.18,1.16),'amber',body,.08)
    box('empty-back',(0,.56,-.25),(1.32,.18,1.16),'amber',body,.08)
    for i,x in enumerate([-.59,.59]):box(f'empty-side{i}',(x,0,-.25),(.18,1.12,1.16),'amber',body,.08)
    # A quiet amber tape strip adds the familiar cardboard-box cue.
    box('empty-tape',(0,-.659,-.37),(.22,.025,.80),'cream',body,.012)
    for i,(loc,axis,sign,size) in enumerate([((0,-.56,.34),0,1,(1.28,.20,.34)),((0,.56,.34),0,-1,(1.28,.20,.34)),((-.59,0,.34),1,-1,(.20,1.12,.34)),((.59,0,.34),1,1,(.20,1.12,.34))]):
        pivot=empty(f'empty-flap{i}-pivot',body,loc)
        box(f'empty-flap{i}',(0,0,.14),size,'wood',pivot,.09)
        def flap(f,loc=loc,axis=axis,sign=sign,i=i):
            angle=interpolate(f,[(0,1.30),(6,.35),(15+i,1.62),(25,1.30),(68,1.30)])
            rot=[0,0,0];rot[axis]=sign*angle
            return loc,rot,(1,1,1)
        keyframes(pivot,LAST,flap)
    def hop(f):
        z=interpolate(f,[(0,0),(25,0),(31,-.07),(39,.065),(47,0),(54,.025),(62,0),(68,0)])
        tip=interpolate(f,[(0,.44),(28,.44),(39,.51),(47,.40),(57,.44),(68,.44)])
        side=interpolate(f,[(0,0),(30,0),(40,-.09),(49,.04),(60,0),(68,0)])
        return (0,0,z),(tip,side,0),(1,1,1)
    keyframes(body,LAST,hop);keyframes(root,LAST,lambda f:((0,0,0),(0,0,0),(1,1,1)))
    return root
