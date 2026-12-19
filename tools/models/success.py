"""Green inflated badge and a continuous raised check."""
import math
from common import empty,lathe,tube,smooth_path,keyframes,interpolate
META={'id':'success','title':'Success','tags':'check done complete approved yes badge','look':'a round green badge with a big white check','move':'It pops up and the check gives a little bounce.'}
LAST=68

def build():
    root=empty('success')
    lathe('success-badge',[(.001,-.29),(.25,-.29),(.55,-.28),(.74,-.255),(.84,-.21),(.90,-.13),(.93,-.03),(.93,.06),(.90,.16),(.84,.23),(.70,.27),(.40,.285),(.001,.285)],'green',root,96,'Y')
    pivot=empty('success-check-pivot',root,(0,-.33,0))
    points=smooth_path([(-.46,0,.015),(-.32,0,-.13),(-.17,0,-.28),(-.08,0,-.25),(.12,0,-.015),(.43,0,.34)],8)
    tube('success-check',points,.125,'white',pivot,20)
    def badge(f):
        s=interpolate(f,[(0,1),(5,.80),(12,1.045),(20,.98),(28,1),(66,1)])
        z=interpolate(f,[(0,0),(5,-.13),(12,.05),(20,-.02),(28,0),(66,0)])
        sz=interpolate(f,[(0,1),(5,.64),(12,1.045),(20,.96),(28,1),(66,1)])
        return (0,0,z),(0,0,0),(s,1,sz)
    def check(f):
        t=max(0,f-18);fade=max(0,1-t/40)**2
        b=math.sin(t*.34)*.16*fade if f>18 else 0
        return (0,-.33,b),(0,math.sin(t*.44)*.18*fade if f>18 else 0,0),(1,1,1)
    keyframes(root,LAST,badge);keyframes(pivot,LAST,check)
    return root
