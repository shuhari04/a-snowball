from improve import *
from marks import *
def lathe(profile,n=144):
    pp=[(r,z) for z,r in profile]
    if pp[0][0]!=0:pp.insert(0,(0,pp[0][1]))
    if pp[-1][0]!=0:pp.append((0,pp[-1][1]))
    return poly(pp).revolve(n)
def curve(p,step=.6):
    z,r=np.array(p,float).T
    f=PchipInterpolator(z,r*r)
    t=np.unique(np.r_[np.arange(z[0],z[-1]-.02,step),z].round(6))
    rr=np.sqrt(np.maximum(f(t),0));rr[0],rr[-1]=r[0],r[-1]
    return list(zip(t,rr))
def ell(x,y,z,a,b,c,n=64):return M.sphere(1,n).scale((a,b,c)).translate((x,y,z))
def prism(c,d):return fill(c,-d,d).rotate((90,0,0))
def taper(c,d):return hull(prism(c,.05),prism(c.offset(-1.35),d))
def warp(m,F):
    def f(p):
        t=p.copy()
        F(t,p[:,0],p[:,1],p[:,2])
        return t
    return m.warp_batch(f)
def cast(k):
    if k=='round':
        a=M.sphere(34,144).translate((0,0,-13))
        a+=lathe([(-16,33),(-15.3,34.7),(-14.4,35.4),(-11.6,35.4),(-10.7,34.7),(-10,33)])
        a+=lathe([(16,14),(20,12.5),(23,11.8),(30,11.8),(32,13),(33,15),(43,15),(44,14)])
        c=soft(poly([(-16,32),(-16,46),(15,46),(31,28),(27,20),(11,32)]),2)
        a+=taper(rounded(-16,32,31,14,2),7).minkowski_sum(M.sphere(1.7,16))
        a+=taper(soft(poly([(6,37),(14,46),(31,28),(27,20)]),2),6.7).minkowski_sum(M.sphere(1.7,16))
        return a,40,-11
    if k=='cube':
        a=M.cube((56,56,56),True).minkowski_sum(M.sphere(2,36)).rotate((0,0,45))
        return a,46,0
    if k=='atom':
        a=lathe(curve([(-48,15),(-33,16),(-22,17.5),(-12,22),(2,27.6),(15,29.3),(25,27.7),(36,22.4),(43,15.8),(47,9.3),(48.6,0)]))
        t=soft(poly([(-32,-48),(32,-48),(32,-36),(15,-23),(-15,-23),(-32,-36)]),2)
        a+=taper(t,4.8).minkowski_sum(M.sphere(1.55,20))
        a+=hull(ell(0,0,-44,5.8,25,5.55),ell(0,0,-33,5.8,24,4),ell(0,0,-20,5,16,4))
        return a,35,11
    if k=='nine':
        return union(*[M.sphere(12.5,80).translate((x,0,z)) for x,z in centers]),34,0
    if k=='stone':
        a=M.sphere(36,160).translate((0,0,9))
        a+=lathe([(-44,29),(-43,30),(-38.5,30),(-37.4,29),(-36.9,27.3),(-36.1,26.6),(-31,26.6),(-30,25.7),(-29,24.2),(-27.2,23.5),(-22,23.5),(-19.5,23.8),(-17.3,24.8),(-15,26.1),(-12,26.9)])
        return a,41,9
    return more(k)
centers=[(i*29,j*29) for i in range(-1,2) for j in range(-1,2)]
def build(k,stamp):
    ice,cut,cz=cast(k)
    ice=ice.simplify(.002)
    assert ice.status()==md.Error.NoError and len(ice.decompose())==(9 if k=='nine' else 1)
    mesh(ice).export(TMP/(k+'Snow.stl'))
    print('ICE',k,mesh(ice).extents.round(2),ice.volume()/1000)
    if k=='nine':
        mask=C.batch_boolean([disk(x,z,17.1) for x,z in centers],md.OpType.Add)
        mask=mask.offset(3).offset(-3)
        outer=fill(mask,-cut,0).rotate((90,0,0))
    else:outer=outer_case(ice,cut,4.5)
    if k=='cube':outer+=fill(rounded(-16,-20,32,40,6),-cut,-25).rotate((90,0,0))
    for front in [True,False]:
        def orient(a):return a.mirror((0,0,1)).translate((0,0,H)) if front else a.translate((0,0,-H))
        case=outer+orient(mount('skull')+web(cut))
        shell=case-(ice.mirror((0,1,0)) if front else ice)
        if k=='nine':
            for x,z in centers:
                shell-=fill(disk(x+4,z+4,1.12),-cut-2,0).rotate((90,0,0))
        else:
            for z in (14,-74):shell-=M.cylinder(60,1.43,1.43,40).rotate((0,0,4.5)).translate((0,0,z))
        world=shell.mirror((0,1,0)) if front else shell
        pr=onBed((shell+orient(toe(cut))).simplify(.0001).rotate((-90,0,0)))
        stamp(k,front,cut,pr.mirror((0,1,0)) if front else pr,world,cz)
def more(k):
    if k=='swirl':
        p=[(-34,30),(-33.2,32.5),(-30,36.3),(-23.5,38.5),(-18,37.4),(-13.5,34),(-11.1,29.1),(-9.5,26.6),(-8.2,27.4),(-5,29.2),(-1,29.8),(4,28.9),(8,26.1),(10.1,22.5),(12,17.1),(13.4,16.2),(16.7,18.1),(20,18.1),(24,16.2),(27,12.7),(30,8.7),(32,6.4),(35,4.4),(37,2.9),(38,0)]
        def curl(t,x,y,z):
            t[:,0]+=PchipInterpolator([-34,-23,-10,-1,13,19,26,32,38],[0,0,-1,-1.5,1,1.3,-.1,-4,-8])(np.clip(z,-34,38))
            t[:,2]+=.085*x*np.sin(np.pi*np.clip((z+34)/14,0,1)/2)*np.cos((z+10)*.13)
        return warp(lathe(curve(p,.45)),curl),43.4,-15
    if k=='grid':
        p=[(-46,13),(-45,17),(-40,22),(-32,27),(-22,30),(-12,31),(-1,30.5),(9,27.9),(18,22.2),(22,17.8),(31,13.9),(33,13),(42,12),(43,11)]
        prof=curve(p,.375)
        def tiles(t,x,y,z):
            l=np.clip((z+46)/4,0,1)*np.clip((23-z)/4,0,1)
            h=np.maximum(0,1-np.abs((z+43.5+8)%16-8)/3.35)*l
            q=np.arctan2(x,np.abs(y))
            v=np.maximum(0,1-np.abs((q+np.pi/8)%(np.pi/4)-np.pi/8)/.148)*l
            t[:,0]*=1-.108*h
            t[:,1]*=1-.108*h-.127*v*(1-.85*h)
        a=warp(lathe(prof,224),tiles)
        a+=taper(rounded(-18,37,34,10,2.4),6.7).minkowski_sum(M.sphere(1.45,16))
        a+=taper(soft(poly([(6,39),(14,47),(31,9),(26,4)]),1.45),5.4).minkowski_sum(M.sphere(1.4,16))
        return a,36,-9
    if k=='paw':
        from pads import paw
        return paw(),34,-5
    if k=='capture':
        def belt(t,x,y,z):
            r=np.hypot(x,z)
            front=(y<0)
            def ease(v):
                q=np.clip(v,0,1)
                return q*q*(3-2*q)
            band=ease((4.85-np.abs(z))/3.85)
            window=ease((r-9)/4)
            ring=np.exp(-((r-10.8)/3.25)**4)
            groove=1-(1-band*np.where(front,window,1))*(1-ring*front)
            t[:,0]*=1-.092*band*ease((np.abs(x)-15)/18)
            t[:,1]=y*(1-.092*groove)-1.85*np.exp(-(r/6)**3)*front
        return warp(M.sphere(39,360),belt),45.5,0
    raise ValueError(k)
