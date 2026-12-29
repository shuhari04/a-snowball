"""Skull press, mm. Local cup coordinates x towards hinge, d outward, z up."""
from pathlib import Path
import numpy as np, trimesh as tm, manifold3d as md
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
M,C=md.Manifold, md.CrossSection
OUT=Path(__file__).resolve().parent/'build'
TMP=OUT/'assembly'; TMP.mkdir(parents=True,exist_ok=True)
STL=OUT/'STL';STL.mkdir(exist_ok=True)
P=126.
def mesh(b):
    t=b.to_mesh64()
    return tm.Trimesh(t.vert_properties[:,:3],t.tri_verts,process=False)
def solid(pts,tri):
    a=tm.Trimesh(pts,tri,process=False)
    if a.volume<0:a.invert()
    assert a.is_volume
    b=M(md.Mesh64(np.array(a.vertices),np.array(a.faces,dtype=np.uint64)))
    assert b.status()==md.Error.NoError
    return b
def save(b,name,folder=TMP):
    a=mesh(b)
    assert a.is_volume and len(b.decompose())==1, (name,b.status(),len(b.decompose()))
    a.export(folder/(name+'.stl'))
    print(name, a.extents.round(2),round(a.volume/1000,2),'cc',len(a.faces),flush=True)
def hole(x,y,r,a,b):
    return M.cylinder(b-a,r,r,72).translate((x,y,a))
def box(x,y,z,dx,dy,dz):return M.cube((dx,dy,dz)).translate((x,y,z))
def hull(*b):return M.batch_hull(list(b))
def union(*b):return M.batch_boolean(list(b),md.OpType.Add)
# profile: level, half breadth, facial projection, occipital projection
profile=np.array([
[-52,12.7,27.5,6],[-51.3,16.7,32.5,7],[-49.5,20,36,8.2],[-46,24,38,9.4],
[-41,29,37.4,11.6],[-37,30.3,36,12.4],[-32,30.1,37,13.1],[-25,29.2,38.4,14.5],
[-19,30,38.6,18],[-16,33.2,38.4,25.5],[-13,39.4,38.1,35.8],
[-8.7,42.4,38,43.4],[-5.3,42.3,38.2,46.9],[2,40.1,38.3,51.3],[8.7,40.5,39.8,54.3],
[16.5,43,42.2,55.1],[22,43.25,41.7,54],[30,41.3,38.75,50.6],[38,36.3,33.4,43],
[45,28.5,26.9,33.5],[50,19.6,18.6,23.3],[53,10.1,9.5,12],[54,.04,.04,.05]])
# Shape control in vertical sections, mm. Smooth splines at the shared rim
# let the zygomatic prominence fall off entirely on the front side.
from scipy.interpolate import CubicSpline
side_knots=np.array([
 [-52,12.7],[-51.3,16.25],[-49.5,19.9],[-46,24.1],[-41,27.6],
 [-35,29.5],[-27,31.2],[-18,35.4],[-10,38.25],[0,39.65],
 [10,41.85],[20,43.25],[30,41.3],[38,36.3],[45,28.5],
 [50,19.6],[53,10.1],[54,.04]])
occiput_knots=np.array([
 [-52,11.7],[-51.4,15.55],[-49.5,19.0],[-46,21.98],[-40,24.6],
 [-33,27.0],[-27,29.6],[-21,34.1],[-15,40.15],[-9,45.8],
 [-2,50.3],[6,53.7],[13,54.95],[16.5,55.1],[22,54],[30,50.6],
 [38,43],[45,33.5],[50,23.3],[53,12],[54,.05]])
def outline(z,col):
    coords={1:side_knots,3:occiput_knots}
    if col==2:
        f=PchipInterpolator(profile[:,0],profile[:,col]**2)
    else:
        a=coords[col]
        # Square-root parameter gives the base a tangent into the flat sole.
        if col==3:
            cs=CubicSpline(np.sqrt(a[:,0]+52.),a[:,1]**2)
            return np.sqrt(np.maximum(.001,cs(np.sqrt(z+52.))))
        f=CubicSpline(a[:,0],a[:,1]**2)
    return np.sqrt(np.maximum(.001,f(z)))
def radii(z,col,t):
    if not t:return outline(z,col)
    off=np.linspace(-t,t,201)
    zz=np.clip(z[:,None]+off,-52,54)
    return (outline(zz,col)+np.sqrt(np.maximum(0,t*t-(z[:,None]-zz)**2))).max(axis=1)
def sculpt(x,z,outer):
    a=np.sqrt(x*x+.02)
    def g(h,k,w,r):return np.exp(-((a-h)/w)**2-((z-k)/r)**2)
    # orbital rims taper toward the glabella
    v=z-5.2-.105*(a-18.7)
    u=a-19.65+.17*v
    re=(abs(u/14.7)**2.42+abs(v/12.9)**2.42+.00001)**(1/2.42)
    eye=-7.35*np.exp(-1.35*re**3.65)-.55*g(15,7,7,8)
    rim=1.58*np.exp(-((re-1.075)/.245)**2)
    brow=2.25*g(12,17+.10*a,11,4.6)+1.25*g(26,17.6,7,4.5)-.62*g(0,24,3.8,7.4)
    temporal=-1.65*g(34,8.2,6.3,12)-.95*g(32.5,19,6.3,10)
    # zygomatic arches and the depression behind the upper maxilla
    cheek=4.15*g(30,-9+.23*(a-27),7.95,6.25)+1.7*g(23.5,-10.5,8.5,5.55)
    jaw=-3.25*g(23.2,-20,6.25,9.4)-1.25*g(25,-28,5,6.1)+1.9*g(27,-32,4.2,9)
    jaw+=2.2*g(16,-43,8,5.3)-.65*g(15,-38,2.7,2.2)+1.4*g(4,-46,7.8,4.4)
    # inverted heart at the base of the piriform opening
    n=z+8.4
    w=6.85-3.0*np.tanh((n-.6)/6.8)
    r=((a/w)**2.6+abs((n-2.55*np.exp(-(a/2.25)**2)*np.clip(-n/7,0,1))/10.55)**3.45+.0001)
    nose=-5.9*np.exp(-1.04*r**1.08)+1.0*np.exp(-((r**.35-1.22)/.3)**2)
    bridge=3.75*g(0,5.3,5.25,8.3)+1.8*g(0,0,5.7,4.65)+2.15*g(0,-13,2.14,5.65)+1.2*g(0,14,4,6)
    # slightly arched dental arcade, each crown separately rounded
    h=z+31.2-.0068*a*a
    stripe=np.exp(-(a/20.25)**10)
    gum=1.25*g(9,-22,10.8,5)-1.12*g(8,-40,13,2.9)
    teeth= -1.18*np.exp(-(h/1.43)**2)*stripe
    def row(edges,top):
        result=0
        for j,(l,r) in enumerate(zip(edges,edges[1:])):
            half=(r-l)/2
            center=(r+l)/2
            height=([4.85,4.4,4.7,3.83] if top else [3.22,3.5,3.9,3.55,3.18])[j]
            s=1 if top else -1
            crown=abs((a-center+.023*(h-s*height)*j)/(.96*half))**3.5+abs((h-s*(height+.32))/height)**3.3
            result+=(2.15 if top else 2.0)*np.exp(-.87*crown)
            result+=0.75*np.exp(-((a-center)/(1.05*half))**2-((h-s*height*1.8)/4.8)**2)
        return result
    teeth+=row([0,5.95,11.2,15.9,20.1],True)+row([0,4.2,8.6,12.9,16.7,20.3],False)
    upper=np.exp(-((h-4.4)/5.65)**6)
    lower=np.exp(-((h+3.5)/4.34)**6)
    for i in [0,5.95,11.2,15.9,20.1]:
        teeth-= (0.65 if i==0 else 1.04)*np.exp(-((a-i+.025*(h-4.5)*i/5)/.94)**2)*upper
    for i in [0,4.2,8.6,12.9,16.7,20.3]:
        teeth-= (0.6 if i==0 else 0.92)*np.exp(-((a-i-.018*(h+3.5)*i/5)/.85)**2)*lower
    teeth+=1.92*stripe*np.exp(-((h+1)/9.5)**6)
    jaw-=1.15*g(24.2,-24,4.75,7.5)+1.3*g(27,-18,5,4.5)
    return eye+rim+brow+temporal+cheek+jaw+nose+bridge+gum+teeth
def limit_draft(x,d):
    # minimal upper Lipschitz envelope of d² leaves radial release clearance
    e=1.68*(P*x-.5*x*abs(x))
    y=d*d
    y=np.maximum(np.maximum.accumulate(y+e,axis=1)-e,np.maximum.accumulate((y-e)[:,::-1],axis=1)[:,::-1]+e)
    from scipy.ndimage import gaussian_filter1d
    return np.sqrt(np.maximum(0,gaussian_filter1d(y,.62,axis=1)))
def envelope(x,z,d,front=True):
    # spherical dilation of inner cavity along the normal builds a thick offset
    from scipy.ndimage import grey_dilation, map_coordinates, gaussian_filter
    grid=np.load(TMP/f'grid{front}_False.npz')
    h=.25
    H=np.full((521,481),-80.)
    np.maximum.at(H,(np.rint((grid['z']+63)/h).astype(int),np.rint((grid['x']+60)/h).astype(int)),grid['d'])
    q=np.arange(-17,18)*h
    fall=4.18**2-q[:,None]**2-q[None,:]**2
    H=grey_dilation(H,footprint=fall>0,structure=np.sqrt(np.maximum(fall,0)))
    H=gaussian_filter(H,1.4)
    required=map_coordinates(H,[(z+63)/h,(x+60)/h],order=1)
    return np.maximum(d,required)
def blank(front,t):
    # smooth dense surface with a planar rim. Each x,z sees one depth.
    lo,hi=-52-t,54+t
    z=np.unique(np.r_[np.linspace(lo,hi,335),lo+np.linspace(.005,.75,10)**2,hi-np.linspace(.005,1.6,22)**2])
    z=z[z<hi-.00001]
    u=np.linspace(-np.pi/2,np.pi/2,325 if front else 161)[None,:]
    w,b=(radii(z,c,t)[:,None] for c in (1,2 if front else 3))
    z=z[:,None]+np.zeros_like(u)
    x=w*np.sin(u)
    d=b*np.cos(u)
    if front:
        if not t:
            d+=sculpt(x,z,t)*(1-np.exp(-(d/17)**4))*np.clip((z-lo)/4,0,1)**2
            d=limit_draft(x,d)
        else:
            relief=sculpt(x,z,t)
            d+=np.where(relief>0,relief*.81,relief*.54)*(1-np.exp(-(d/17)**4))*np.clip((z-lo)/4,0,1)**2
            d=envelope(x,z,d)
    if not front:
        if t:d=envelope(x,z,d,False)
    d[:,[0,-1]]=0
    if not t:
        x=x*(1-.026*b*np.cos(u)/w)
        z=z-.03*d*np.clip((z-38)/15,0,1)**2
    r=np.hypot(P-x,d)
    ratio=-np.diff(r)/np.diff(x)
    ix=np.unravel_index(np.argmin(ratio),ratio.shape)
    if not t: print('radial monotonicity',ratio.min(), x[ix],z[ix], 'max D',d.max(),flush=True)
    np.savez(TMP/f'grid{front}_{bool(t)}.npz',x=x,d=d,z=z)
    pts=np.stack([x,d,z],-1).reshape(-1,3)
    n,m=x.shape
    idx=np.arange(n*m).reshape(n,m)
    l=idx[:-1,:].ravel();rr=np.roll(idx[:-1],-1,axis=1).ravel()
    bottom=idx[0,1:-1]; top=idx[-1,1:-1]
    tri=np.vstack([np.c_[l,l+m,rr],np.c_[rr,l+m,rr+m],np.c_[0*bottom,bottom,bottom+1],np.c_[top*0+idx[-1,0],top+1,top]])
    return solid(pts,tri).simplify(.016 if front else .023) if t else solid(pts,tri)
# SP-02: x runs towards handle, d is positive on the head side of each
# crossed arm, h is print height of the flat arm. Second arm is identical.
D=17.5
X=82.
H=12.
def disk(x,y,r):return C.circle(r,64).translate((x,y))
def rect(x,y,w,h):return C.square((w,h)).translate((x,y))
def rounded(x,y,w,h,r):
    return rect(x+r,y+r,w-2*r,h-2*r).offset(r,circular_segments=48)
def soft(c,r):return c.offset(-r,circular_segments=48).offset(r,circular_segments=48)
def fill(c,a,b):return c.extrude(b-a).translate((0,0,a))
def poly(pts):return C([np.asarray(pts,float)],md.FillRule.EvenOdd)
def yz(c,a,b):return fill(c,a,b).transform(((0,0,1,0),(1,0,0,0),(0,1,0,0)))
def armWorld(a,front=True):
    a=a.rotate((180,0,0)).translate((0,0,H))
    return a if front else a.rotate((180,0,0))
def onBed(a):
    return a.translate((0,0,-a.bounding_box()[2]))
def lock_bore(w=8.15):
    return fill(rounded(X-w/2,D-4.9,w,9.8,.55),-9,31)
def track_profile(male):
    # 36 degree overhang from vertical. The lands carry shear along the track.
    steps=[(4.74,9.64),(5.42,9.64),(10.2,6.12),(12.05,6.12)] if male else [(4.4,10),(5.6,10),(10.4,6.48),(14,6.48)]
    return poly([(D+i,z) for z,i in steps]+[(D-i,z) for z,i in reversed(steps)])
def rail_tail():
    base=fill(rounded(47,D-14,59.4,28,4.5),11.72,21.4)
    stem=yz(track_profile(True),51.,106.4)
    # short lead-in chamfers, outside load-bearing region
    for i in [1,-1]:
        stem-=fill(poly([(103.5,D+i*10.5),(107,D+i*7.3),(107,D+i*12)]),3,12)
    return (base+stem)-lock_bore(8.3)
def mount(kind):
    # shell saddle and interface use common datums, all dimensions in mm
    foot=hull(box(27,1.6,-4.2,11,24,30.4),box(31,3,-1,7,30,24),
              box(49,3.5,3,3,28,18.4),box(53,4,11.72,2,27,9.68))
    # Stop at x=53, leaving a tool-free runway for the arm nose at x=56.
    a=foot+rail_tail()
    return a
def arm_blank():
    # Closed outline. The tail swells just beyond the palm, with a soft waist.
    stations=np.array([
     [63,2.8,32.2],[78,2.8,32.2],[96,2.8,32.2],[105,1.6,31.8],
     [112,-9.3,29.7],[120,-17.6,25.7],[126,-19.7,21.4],
     [135,-20.6,17.2],[151,-24.4,5.8],[174,-32.3,-5.3],
     [197,-37.6,-10.2],[215,-41.3,-11.5],[235,-44.8,-11.6],
     [250,-45.1,-11.6],[276,-43.3,-11.4],[296,-44.1,-11.25],
     [309,-45.75,-11.25],[311,-45.8,-11.2]])
    xs=np.linspace(63,311,311,endpoint=False)
    borders=CubicSpline(stations[:,0],stations[:,1:],bc_type='clamped')(xs)
    # Blunt, closed, radiused end. Broad shoulders stop the palm sliding off.
    def arc(t):
        def power(x):return np.sign(x)*np.abs(x)**.69
        return (311+17.5*power(np.cos(t)),-28.5+17.3*power(np.sin(t)))
    chain=[*zip(xs,borders[:,0]),*(arc(t) for t in np.linspace(-np.pi/2,np.pi/2,101)),*zip(xs[::-1],borders[::-1,1]),
           *((63+7*np.cos(t),25.2+7*np.sin(t)) for t in np.linspace(np.pi/2,np.pi,26)[1:]),
           *((63+7*np.cos(t),9.8+7*np.sin(t)) for t in np.linspace(np.pi,1.5*np.pi,26)[:-1])]
    base=np.array(chain);n=len(base)
    def unit(v):return v/np.linalg.norm(v,axis=1)[:,None]
    dr=unit(np.roll(base,-1,axis=0)-base)
    tangent=unit(dr+np.roll(dr,1,axis=0))
    normal=np.c_[-tangent[:,1],tangent[:,0]]
    def ramp(a,b):
        t=np.clip((base[:,0]-a)/(b-a),0,1)
        return t*t*(3-2*t)
    # Keep the upper field flat. Short eased shoulder, printable in-plane bend.
    u=np.clip((base[:,0]-176)/17,0,1)
    end=.18
    f=np.where(u<end,u**2/(2*end),np.where(u>1-end,1-end-(1-u)**2/(2*end),u-end/2))/(1-end)
    h=11.4+11.4*f
    # A broad bevel under the print, then rounded shoulders on the palm side.
    bottom=1.25+2.9*f
    radius=1.4+5.6*f
    rings=[]
    def row(offset,z):
        rings.append(np.c_[base+normal*np.broadcast_to(offset,(n,))[:,None],np.broadcast_to(z,(n,))])
    for t in np.linspace(np.pi/4,0,10):
        row(bottom*(1-np.cos(t)),bottom*(1-np.sin(t)))
        if len(rings)==1:
            rings.insert(0,np.c_[base+normal*(bottom*(2-np.sqrt(2)))[:,None],np.zeros(n)])
    # Truncate the shallow tangent at 27 degrees. End in a short planar chamfer.
    theta=np.deg2rad(63.)
    for t in np.linspace(0,theta,16):
        row(radius*(1-np.cos(t)),h-radius*(1-np.sin(t)))
    row(radius*(1-np.cos(theta)/(1+np.sin(theta))),h)
    pts=np.vstack(rings);idx=np.arange(n)
    tri=[]
    for j in range(len(rings)-1):
        a=idx+n*j;b=np.roll(a,-1)
        tri.extend([np.c_[a,b,b+n],np.c_[a,b+n,a+n]])
    for rr,off,rev in [(rings[0],0,True),(rings[-1],len(pts)-n,False)]:
        # The top is flat on each side of a blended rise into the grip.
        if rev:
            faces=md.triangulate([rr[:,:2]])
        else:
            # Explicit strips through the height transition, keeping a transverse
            # edge at each station. A single n-gon triangulation cuts across it.
            i,j=np.searchsorted(xs,[163.,214.])
            reverse_idx=2*len(xs)+101-1
            near=np.r_[0:i+1,reverse_idx-i:n]
            far=np.r_[j:reverse_idx-j+1]
            k=np.arange(i,j); q=reverse_idx-k
            faces=np.vstack([near[md.triangulate([rr[near,:2]])],
                far[md.triangulate([rr[far,:2]])],
                np.c_[k,k+1,q],np.c_[k+1,q-1,q]])
        tri.append((faces[:,::-1] if rev else faces)+off)
    return solid(pts,np.vstack(tri))
def arm():
    a=arm_blank()+hole(P,0,16.8,9,12)
    a-=yz(track_profile(False),52,106.7)
    a-=lock_bore()
    a-=hole(P,0,7.35,-2,16)
    save(a,'arm',STL)
    save(armWorld(a),'armA');save(armWorld(a,False),'armB')
    return a
def key():
    # flat-printed split pin. Local plane is d,h. Two elastic fingers, no metal.
    pad=rounded(-10.6,-4.8,21.2,4.8,2.35)
    finger=poly([(0,-1),(4.46,-1),(4.46,21.78),(5.76,22.21),(5.76,22.9),(4.05,26),(2.47,26),(2.47,4.3),(0,4.3)])
    p=pad+finger+finger.mirror((1,0))
    p=p-disk(0,4.3,2.47)
    p=p-rect(-2.47,4.3,4.94,26)
    p=p.offset(.29,circular_segments=32).offset(-.29,circular_segments=32)
    k=fill(p,-3.8,3.8)
    save(onBed(k),'lock',STL)
    k=k.transform(((0,0,1,X),(1,0,0,D),(0,1,0,0)))
    save(armWorld(k),'lockA');save(armWorld(k,False),'lockB')
    return k
