"""Three simple toy people taking turns around a round table."""
import math
from common import empty,sphere,lathe,keyframes
from models.forms import box
META={'id':'meeting','title':'Meeting','tags':'team people talk collaboration group table discussion','look':'three colorful people around a round cream table','move':'They bob one at a time, taking turns talking.'}
LAST=68

def build():
    root=empty('meeting')
    table=empty('meeting-table-pivot',root)
    lathe('meeting-tabletop',[(.001,-.03),(.65,-.03),(.84,-.02),(.90,.03),(.90,.22),(.84,.27),(.60,.28),(.001,.28)],'cream',table,96)
    lathe('meeting-pedestal',[(.001,-.36),(.36,-.36),(.37,-.29),(.32,-.18),(.27,.08),(.001,.08)],'wood',table,64)
    lathe('meeting-foot',[(.001,-.40),(.56,-.40),(.62,-.36),(.62,-.29),(.54,-.24),(.001,-.24)],'wood',table,64)
    for i,(x,y,z,color) in enumerate([(-.62,.14,.48,'sky'),(0,.57,.53,'orange'),(.62,.14,.48,'purple')]):
        pivot=empty(f'meeting-person{i}-pivot',root,(x,y,z))
        sphere(f'meeting-body{i}',(0,0,-.17),(.34,.29,.37),color,pivot)
        sphere(f'meeting-head{i}',(0,-.015,.32),(.285,.285,.285),color,pivot)
        # Same color and no faces: the silhouette carries the whole icon at 64 px.
        def talk(f,i=i,x=x,y=y,z=z):
            t=(f-(4+18*i))/18
            b=math.sin(math.pi*t)**2 if 0<t<1 else 0
            return (x,y,z+.115*b),(0,(-.08 if i==0 else .08 if i==2 else 0)*b,0),(1,1,1)
        keyframes(pivot,LAST,talk)
    keyframes(root,LAST,lambda f:((0,0,0),(.13,0,0),(1,1,1)))
    return root
