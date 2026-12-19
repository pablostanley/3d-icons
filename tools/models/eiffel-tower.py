"""A rounded three-tier tower with a real open arch and broad ledges."""
import math
from common import empty,lathe,keyframes,interpolate,mesh
from models.forms import box,prism,frustum,soften
META={'id':'eiffel-tower','title':'Eiffel Tower','tags':'paris france travel landmark tower monument','look':'a chunky amber Eiffel Tower with a big arch and three tiers','move':'It crouches, hops and sways a little.'}
LAST=68

def build():
    root=empty('eiffel-tower')
    # Quad strips keep the arch genuinely round through subdivision.
    inner=[(-.44,-1.10)]+[(.40*math.cos(a),-.73+.40*math.sin(a)) for a in [math.pi-j*math.pi/24 for j in range(25)]]+[(.44,-1.10)]
    outer=[(-.85,-1.10)]+[(-.54+j*1.08/24,.02) for j in range(25)]+[(.85,-1.10)]
    n=len(inner);verts=[(x,y,z) for y in [-.33,.33] for contour in [inner,outer] for x,z in contour];faces=[]
    for j in range(n-1):
        faces.extend([(j,j+1,n+j+1,n+j),(2*n+j,3*n+j,3*n+j+1,2*n+j+1),
                      (j,2*n+j,2*n+j+1,j+1),(n+j,n+j+1,3*n+j+1,3*n+j)])
    faces.extend([(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
    soften(mesh('eiffel-tower-arch',verts,faces,'amber',root),.065)
    for i,x in enumerate([-.66,.66]):box(f'eiffel-tower-foot{i}',(x,0,-1.08),(.48,.83,.19),'wood',root,.07)
    box('eiffel-tower-platform1',(0,0,.015),(1.15,.88,.19),'wood',root,.07)
    frustum('eiffel-tower-middle',.07,.69,.96,.55,'amber',root,.84,.07)
    box('eiffel-tower-platform2',(0,0,.68),(.80,.70,.18),'wood',root,.06)
    frustum('eiffel-tower-top',.73,1.40,.44,.17,'amber',root,.88,.055)
    box('eiffel-tower-crown',(0,0,1.40),(.27,.27,.11),'wood',root,.045)
    lathe('eiffel-tower-tip',[(.001,1.42),(.065,1.42),(.065,1.59),(.03,1.65),(.001,1.66)],'amber',root,32)
    def pose(f):
        z=interpolate(f,[(0,0),(6,-.07),(15,.10),(25,0),(34,0),(68,0)])
        sx=interpolate(f,[(0,1),(6,1.04),(15,.97),(25,1.02),(34,1),(68,1)])
        sz=interpolate(f,[(0,1),(6,.91),(15,1.025),(25,.98),(34,1),(68,1)])
        t=max(0,f-25);sway=math.sin(t*.26)*.055*max(0,1-t/40)**2
        return (0,0,z),(0,sway,0),(sx,1,sz)
    keyframes(root,LAST,pose);# A broader, shorter landmark: preserve the tiers, lose the spindly silhouette.
    for o in root.children_recursive:
        if o.type=='MESH':
            for v in o.data.vertices:
                v.co.x*=1.35;v.co.y*=1.18;v.co.z*=.83
    return root
