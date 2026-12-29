from model import *
from scipy.spatial import ConvexHull,HalfspaceIntersection
from verify import load
def outer_case(outer,cut,wall=0):
    # Tangent support planes in X,D,Z. Limit lateral growth to .84 mm / mm.
    v=mesh(outer).vertices
    v=v[ConvexHull(v).vertices]
    az=np.linspace(0,np.pi*2,152,endpoint=False)
    az,k=np.meshgrid(az,np.linspace(0,.84,31))
    ns=np.c_[np.cos(az.ravel()),k.ravel(),np.sin(az.ravel())]
    h=np.concatenate([np.max(block@v.T,axis=1) for block in np.array_split(ns,32)])
    h+=wall*np.linalg.norm(ns,axis=1)
    planes=np.vstack([np.c_[ns,-h],[0,1,0,-cut],[0,-1,0,0]])
    points=HalfspaceIntersection(planes,np.array([0.,10.,0.])).intersections
    points[np.abs(points[:,1])<1e-7,1]=0
    return M.hull_points(points).simplify(.018)
def web(cut):
    # Permanent extension under the 9.68 mm rail backing. No contact with the arm.
    # Filleted foot runs continuously from mold bottom to free end.
    spine=fill(rounded(9,11.72,97.4,9.68,3.2),-cut,-28).rotate((90,0,0))
    flange=C.batch_hull([disk(16,10.5,15.7),disk(32,11,15.2),disk(51,16.56,4.84)])
    body=fill(flange,-cut,-21).rotate((90,0,0))
    return body+spine
def toe(cut):
    # Thin, segmented tear tabs protect only the underslung lip of the dovetail.
    pieces=[]
    for start,end in [(51.8,68.4),(69.6,86.2),(87.4,103.6)]:
        a=box(start,cut-1.0,.4,end-start,1,6.8)
        a+=box(start,28,3.25,end-start,cut-28,2.0)
        a+=box(start,27.4,4.65,end-start,.8,.81)
        for x in np.linspace(start+.8,end-.8,6):
            a+=box(x-.54,26.96,4.91,1.08,.63,.48)
        pieces.append(a)
    return union(*pieces)
def create(front):
    key='skull'+('A' if front else 'B')
    inner=blank(front,0)
    outer=blank(front,4.35)
    ref=load(key+'Cast')
    cut=48.6 if front else 58.4
    tag=mount('skull')+web(cut)
    # local X,D,H to X,D,Z
    def orient(a):return a.mirror((0,0,1)).translate((0,0,H)) if front else a.translate((0,0,-H))
    total=outer_case(outer,cut)+orient(tag)
    shell=(total-(ref+ref.mirror((0,1,0)))).trim_by_plane((0,1,0),0)
    for z in (32,-64):
        shell-=M.cylinder(32,1.7,1.7,48).translate((0,0,z))
    world=shell.mirror((0,1,0)) if front else shell
    save(world,key)
    part=(shell+orient(toe(cut))).simplify(.00001)
    pr=onBed(part.rotate((-90,0,0)))
    if front:pr=pr.mirror((0,1,0))
    save(pr,key,STL)
