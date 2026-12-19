"""Green inflated badge and a continuous raised check."""
import math
from common import empty,tube,smooth_path,keyframes,interpolate
from models.forms import badge
META={'id':'success','title':'Success','tags':'check done complete approved yes badge','look':'a thick puffy green badge with a big white check','move':'It pops up and the check gives a little bounce.'}
LAST=68

def build():
    root=empty('success')
    badge('success-badge','green',root)
    pivot=empty('success-check-pivot',root,(0,-.69,0))
    points=smooth_path([(-.46,0,.015),(-.32,0,-.13),(-.17,0,-.28),(-.08,0,-.25),(.12,0,-.015),(.43,0,.34)],8)
    tube('success-check',points,.125,'white',pivot,20)
    def badge_pose(f):
        s=interpolate(f,[(0,1),(5,.80),(12,1.045),(20,.98),(28,1),(66,1)])
        z=interpolate(f,[(0,0),(5,-.13),(12,.05),(20,-.02),(28,0),(66,0)])
        sz=interpolate(f,[(0,1),(5,.64),(12,1.045),(20,.96),(28,1),(66,1)])
        return (0,0,z),(0,0,0),(s,1,sz)
    def check(f):
        t=max(0,f-18);fade=max(0,1-t/40)**2
        b=math.sin(t*.34)*.16*fade if f>18 else 0
        return (0,-.69,b),(0,math.sin(t*.44)*.18*fade if f>18 else 0,0),(1,1,1)
    keyframes(root,LAST,badge_pose);keyframes(pivot,LAST,check)
    return root
