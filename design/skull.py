from improve import *
# Rebuild the cavity with a local relief correction. Use original outer envelope.
import model
base_sculpt=model.sculpt
def deeper(x,z,t):
    a=np.sqrt(x*x+.02)
    v=z-5.2-.105*(a-18.7)
    u=a-19.65+.17*v
    re=(abs(u/14.7)**2.42+abs(v/12.9)**2.42+.00001)**(1/2.42)
    n=z+8.4
    w=6.85-3*np.tanh((n-.6)/6.8)
    r=(a/w)**2.6+abs((n-2.55*np.exp(-(a/2.25)**2)*np.clip(-n/7,0,1))/10.55)**3.45+.0001
    return base_sculpt(x,z,t)-1.15*np.exp(-1.35*re**3.65)-.8*np.exp(-1.04*r**1.08)
def skull():
    save(blank(False,0),'skullBCast')
    original=blank(True,0)
    prev=np.load(TMP/'gridTrue_False.npz')['d']
    model.sculpt=deeper
    inner=blank(True,0)
    delta=prev-np.load(TMP/'gridTrue_False.npz')['d']
    print('recess',delta.max(),delta.min())
    save(inner,'skullACast')
    model.sculpt=base_sculpt
    createFront=outer_case(blank(True,4.35),48.6)
    def orient(a):return a.mirror((0,0,1)).translate((0,0,H))
    a=(createFront+orient(mount('skull')+web(48.6))-(inner+inner.mirror((0,1,0)))).trim_by_plane((0,1,0),0)
    for z in (32,-64):a-=M.cylinder(32,1.7,1.7,48).translate((0,0,z))
    save(a.mirror((0,1,0)),'skullA')
    save(onBed((a+orient(toe(48.6))).simplify(.00001).rotate((-90,0,0))).mirror((0,1,0)),'skullA',STL)
    save(load('skullACast').mirror((0,1,0))+load('skullBCast'),'skullSnow')

    create(False)
