"""A thick café cup, coffee, saucer, loop handle and two short puffy steam wisps."""
import math
from common import empty,lathe,tube,smooth_path,keyframes
META={'id':'coffee','title':'Coffee','tags':'cafe cup drink espresso morning hot steam','look':'a red coffee cup on a cream saucer, with two puffy curls of steam','move':'It gives a warm wiggle as the steam rises and sways.'}
LAST=68

def build():
    root=empty('coffee')
    cup=empty('coffee-cup-pivot',root,(0,0,-.30))
    lathe('coffee-saucer',[(.001,-.47),(.45,-.47),(.82,-.46),(1.00,-.42),(1.06,-.37),(1.06,-.32),(1.01,-.28),(.92,-.29),(.73,-.34),(.48,-.35),(.001,-.35)],'cream',cup,96)
    lathe('coffee-cup',[(.001,-.37),(.30,-.37),(.43,-.34),(.50,-.28),(.57,-.13),(.64,.10),(.68,.31),(.685,.40),(.66,.445),(.60,.445),(.57,.40),(.565,.29),(.51,.04),(.43,-.17),(.32,-.23),(.001,-.23)],'red',cup,96)
    lathe('coffee-inner-lip',[(.565,.30),(.565,.39),(.58,.436),(.61,.451),(.65,.448),(.665,.43),(.64,.406),(.60,.39),(.59,.30)],'white',cup,96)
    lathe('coffee-coffee',[(.001,.335),(.35,.335),(.52,.33),(.565,.32),(.56,.285),(.35,.28),(.001,.28)],'brown',cup,96)
    points=[(-.69-.19*math.cos(t),0,.055+.31*math.sin(t)) for t in [i*math.tau/64 for i in range(64)]]
    tube('coffee-handle',points,.125,'red',cup,20,closed=True)
    for i,(x,z,h) in enumerate([(-.24,.76,.22),(.25,.77,.24)]):
        pivot=empty(f'coffee-steam{i+1}-pivot',root,(x,-.02,z))
        path=smooth_path([(0,0,0),(-.065,0,h*.25),(.065,0,h*.70),(0,0,h)],10)
        wisp=tube(f'coffee-steam{i+1}',path,.135,'white',pivot,16)
        from models.forms import fuse
        fuse([wisp],f'coffee-steam{i+1}','white',.018)
        def steam(f,i=i,x=x,z=z):
            env=math.sin(math.pi*f/LAST)**2
            return (x+.045*math.sin(f*.15+i)*env,-.02,z+.035*env),(0,.12*math.sin(f*.13+i)*env,0),(1,1,1+.035*env)
        keyframes(pivot,LAST,steam)
    def warm(f):
        env=math.sin(math.pi*f/LAST)**2
        return (0,0,-.30),(.18,math.sin(f*.16)*.045*env,math.sin(f*.16)*.025*env),(1,1,1)
    keyframes(cup,LAST,warm)
    keyframes(root,LAST,lambda f:((0,0,0),(0,0,0),(1,1,1)))
    for o in root.children_recursive:
        if o.type=='MESH' and 'steam' not in o.name and 'saucer' not in o.name:
            for v in o.data.vertices:
                v.co.z=-.37+(v.co.z+.37)*1.5
                v.co.x*=1.20;v.co.y*=1.20
    return root
