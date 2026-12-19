"""A striped party popper with a chunky, returning confetti burst."""
import math
from common import empty,lathe,sphere,tube,smooth_path,keyframes,interpolate
from models.forms import box
META={'id':'event','title':'Event','tags':'party celebrate celebration confetti popper fun launch','look':'a striped party popper with colorful confetti and curly streamers','move':'It squashes and pops, sending the confetti out for a tumble.'}
LAST=68
FIT_EXCLUDE=('event-confetti1','event-confetti6')

def build():
    root=empty('event')
    cone=empty('event-cone-pivot',root)
    lathe('event-cone',[(.001,-.92),(.13,-.90),(.24,-.72),(.43,-.38),(.63,-.04),(.72,.16),(.73,.25),(.69,.30),(.62,.27),(.58,.18),(.51,.02),(.001,-.08)],'purple',cone,96)
    for i,(z,r,w) in enumerate([(-.56,.34,.18),(-.15,.58,.20)]):
        lathe(f'event-band{i}',[(r-.025,z-w/2),(r+.025,z+w/2),(r+.045,z+w/2),(r+.055,z+w/2-.025),(r+.01,z-w/2-.025)],'yellow' if i==0 else 'pink',cone,96)
    lathe('event-mouth',[(.001,.175),(.53,.175),(.61,.19),(.60,.215),(.001,.215)],'navy',cone,64)
    pts=[(.665*math.cos(t),.665*math.sin(t),.27) for t in [j*math.tau/64 for j in range(64)]]
    tube('event-rim',pts,.085,'lilac',cone,20,closed=True)
    chunks=[(-.54,-.03,.62,'sky','box'),(-.57,.10,.93,'red','ball'),(-.19,.09,.89,'yellow','box'),(.15,-.24,.55,'red','ball'),(.37,.12,.96,'sky','box'),(.58,-.02,.63,'green','box'),(.05,.26,1.01,'pink','ball')]
    def animate(pivot,loc,index):
        loc=(loc[0],loc[1],.16+(loc[2]-.16)*.65)
        def pose(f):
            spread=interpolate(f,[(0,1),(7,.07),(17,1.06),(29,.95),(43,1),(68,1)])
            x,y,z=loc
            pos=(x*spread,y*spread,.16+(z-.16)*spread)
            env=math.sin(math.pi*max(0,min(1,(f-7)/54)))**2
            rot=(env*(index%3-1)*1.8,env*(1 if index%2 else -1)*2.7,env*1.4)
            scale=interpolate(f,[(0,1),(7,.15),(17,1.03),(30,1),(68,1)])
            return pos,rot,(scale,scale,scale)
        keyframes(pivot,LAST,pose)
    for i,(x,y,z,color,shape) in enumerate(chunks):
        p=empty(f'event-confetti{i}-pivot',root,(x,y,z))
        if shape=='ball':sphere(f'event-confetti{i}',(0,0,0),(.165,.165,.165),color,p)
        else:
            o=box(f'event-confetti{i}',(0,0,0),(.29,.22,.29),color,p,.075)
            # Bake a slight playful angle into the resting chunks.
            from mathutils import Euler
            matrix=Euler((.2,i*.25,.3)).to_matrix()
            for v in o.data.vertices:v.co=matrix@v.co
        animate(p,(x,y,z),i)
    for j,(loc,color,sign) in enumerate([((-.27,-.15,.46),'orange',-1),((.30,.02,.40),'sky',1)]):
        p=empty(f'event-streamer{j}-pivot',root,loc)
        path=smooth_path([(0,0,0),(.18*sign,0,.13),(.22*sign,.01,.31),(.08*sign,.02,.41),(-.035*sign,0,.33)],10)
        tube(f'event-streamer{j}',path,.11,color,p,20)
        animate(p,loc,8+j)
    def pop(f):
        s=interpolate(f,[(0,1),(7,.90),(17,1.035),(28,1),(68,1)])
        sz=interpolate(f,[(0,1),(7,.78),(17,1.04),(28,1),(68,1)])
        return (0,0,0),(0,0,0),(s,s,sz)
    keyframes(cone,LAST,pop)
    keyframes(root,LAST,lambda f:((0,0,0),(.32,.55,-.10),(1,1,1)))
    return root
