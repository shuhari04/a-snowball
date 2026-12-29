from improve import *
from marks import *
import sys
def stamp(k,front,cut,pr,world,cz=0):
    s='A' if front else 'B'
    ico=icon(k).simplify(.025).translate((0,cz))
    if not front:ico=ico.mirror((1,0))
    pc=ico.mirror((0,1)) if front else ico
    diff=(pc.offset(.8)-pr.slice(.04)).area()
    print('icon',k,s,round(diff,4),'off bed')
    assert diff<.001
    c=fill(ico,-.25,.68).rotate((90,0,0)).translate((0,cut,0))
    world-=c.mirror((0,1,0)) if front else c
    engraved=pr-fill(pc,-.25,.68)
    loss=pr.volume()-engraved.volume()
    assert abs(loss-ico.area()*.68)<.01,(k,s,loss,ico.area()*.68)
    for b,d in [(world,TMP),(engraved,STL)]:
        save(b if k in ('skull','ball') else b.simplify(.0001),k+s,d)
        t=tm.load(d/(k+s+'.stl'))
        assert t.is_volume and t.body_count==1,(k,s,d)
def existing(k):
    if k=='skull':
        from skull import skull
        skull()
    else:
        from molds import ball
        ball()
    for s,cut in zip('AB',[48.6,58.4] if k=='skull' else [44.4]*2):
        t=tm.load(STL/(k+s+'.stl'))
        stamp(k,s=='A',cut,solid(t.vertices,t.faces),load(k+s),5 if k=='skull' else 0)

def build_all(keys):
    from parts import axles
    from casts import build
    for k in keys:
        if k in ('skull','ball'):existing(k)
        elif k=='hardware':
            from logo import engrave
            arm()
            engrave()
            key()
            axles()
        else:build(k,stamp)

if __name__=='__main__':
    import argparse
    names=['hardware']+[k for _,k,_ in catalog]
    parser=argparse.ArgumentParser(description='Generate printable meshes in design/build/STL')
    parser.add_argument('parts',nargs='+',choices=names+['all'])
    args=parser.parse_args()
    build_all(names if 'all' in args.parts else args.parts)
