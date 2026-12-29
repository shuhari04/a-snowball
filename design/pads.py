from model import *
def paw():
    # Four splayed toes around a trilobed metacarpal pad.
    n=300
    t=np.arange(n)*2*np.pi/n
    cx,cz=np.cos(t),np.sin(t)
    toes=[(s*i,j,s*angle,w,h) for s in (-1,1) for i,j,angle,w,h in [(11.25,23,9,13.7,17.6),(30.5,6.8,31,13.2,16.8)]]
    def radius(x,z,i,j,angle,w,h):
        a=np.deg2rad(angle);u,v=x-i,z-j
        return ((u*np.cos(a)-v*np.sin(a))/w)**2+((u*np.sin(a)+v*np.cos(a))/h)**2
    def dist(r):
        x,z=r*cx,r*cz
        field=(1-(x/32)**2-((z+12)/26)**2)*16
        for toe in toes:
            d=(1-radius(x,z,*toe))*8
            field=np.logaddexp(field/1.45,d/1.45)*1.45
        return field
    lo,hi=np.zeros(n),np.full(n,56.)
    for _ in range(33):
        mid=.5*(lo+hi)
        sign=dist(mid)>0
        lo=np.where(sign,mid,lo);hi=np.where(sign,hi,mid)
    t=np.linspace(-np.pi/2,np.pi/2,223)[1:-1,None]
    s=np.cos(t)
    x,z=mid*cx*s,mid*cz*s
    def relief(x,z):
        def bubble(*args):
            q=radius(x,z,*args)
            return np.exp(-q**2.3)-.185*np.exp(-((np.sqrt(q)-1.25)/.17)**2)
        # Smooth union of three tangent lobes with no hard internal ridges
        field=np.array([1-radius(x,z,*pair) for pair in [(0,-10,0,11,13),(-12,-18,30,10.0,10.1),(12,-18,-30,10.0,10.1),(0,-16,0,14,7)]])
        g=np.logaddexp.reduce(field*3.8,axis=0)/3.8
        q=np.maximum(0,1-g)
        palm=np.exp(-q**2.5)-.20*np.exp(-((np.sqrt(q)-1.21)/.16)**2)
        toe=sum(bubble(i*u,v,i*a,w,h) for i in [-1,1] for u,v,a,w,h in [(10.6,20.3,10,7.65,10.2),(28.6,6.4,31,7.45,9.7)])
        return 12.5*palm+11.7*toe
    y=np.where(t<0,-15.8,18)*np.sqrt(np.maximum(0.,1-s**5))
    y=y-np.where(t<0,np.minimum(1,(1-s)/.115)**2*relief(x,z),0)
    pts=np.stack([x,y,z],axis=-1).reshape(-1,3)
    idx=np.arange(len(pts)).reshape(-1,n)
    l=idx[:-1].ravel();r=np.roll(idx[:-1],-1,axis=1).ravel()
    faces=np.vstack([np.c_[l,r,l+n],np.c_[l+n,r,r+n],np.c_[idx[0],np.full(n,len(pts)),np.roll(idx[0],-1)],np.c_[idx[-1],np.roll(idx[-1],-1),np.full(n,len(pts)+1)]])
    return solid(np.vstack([pts,[0,-15.8-relief(0,0),0],[0,18,0]]),faces)
