from model import *
catalog=[('02','skull','骷髅'),('04','ball','圆球'),('11','round','圆形手雷'),('12','cube','方块'),('13','atom','原子弹'),('14','nine','九连球'),('15','stone','石墩子'),('16','swirl','便便'),('17','grid','格纹手雷'),('18','paw','猫爪'),('19','capture','精灵球')]
def path(*points,w=1.42):
    cs=[disk(x,y,w/2) for x,y in points]
    return C.batch_boolean([C.batch_hull([p,q]) for p,q in zip(cs,cs[1:])],md.OpType.Add)
def ring(c,w=1.4):return c.offset(w/2,circular_segments=48)-c.offset(-w/2,circular_segments=48)
def arc(x,y,r,a,b):return path(*[(x+r*np.cos(t),y+r*np.sin(t)) for t in np.linspace(np.deg2rad(a),np.deg2rad(b),25)])
def icon(k):
    if k=='ball':return ring(disk(0,0,11.7))+arc(0,0,8,108,156)
    if k=='skull':
        a=ring(disk(0,1.8,10.5)+rounded(-6.6,-11.4,13.2,9,2))
        for i in [-1,1]:
            a+=disk(i*4.3,1.4,2.65)+path((i*2.2,-11.5),(i*2.2,-8.3))
        return a+poly([(-1.9,-5.3),(0,-1.6),(1.9,-5.3)])
    if k=='round':
        return ring(disk(-1,-3.3,9.3)+rect(-4,4,6,6)+soft(poly([(-6,7.9),(-6,12.4),(5,12.4),(11,5),(9,3.2),(3,7.9)]),.6))+path((-10.3,-3.3),(8.3,-3.3))
    if k=='cube':return path((0,12.5),(-11,6.3),(-11,-6.3),(0,-12.5),(11,-6.3),(11,6.3),(0,12.5))+path((-11,6.3),(0,0),(11,6.3))+path((0,0),(0,-12.5))
    if k=='atom':
        return ring(disk(0,3.5,8.9).scale((.91,1))+poly([(-5.6,1),(5.6,1),(4.3,-5.7),(9,-9),(9,-12),(-9,-12),(-9,-9),(-4.3,-5.7)]))+path((0,-5),(0,-12))
    if k=='nine':
        return C.batch_boolean([ring(disk(i*8,j*8,2.37),1.25) for i in [-1,0,1] for j in [-1,0,1]],md.OpType.Add)
    if k=='stone':
        return ring(disk(0,2.4,9.9)+rect(-6.7,-10,13.4,7)+rounded(-9,-12.7,18,3.8,.8))+path((-7,-9),(7,-9))
    if k=='swirl':
        a=rounded(-12.6,-11,25.2,7.6,3.7)+rounded(-9.6,-5,19.2,7,3.4)+rounded(-6.6,.5,13.2,7,3.4)+soft(poly([(-3,4),(-4,13),(4,6),(4,4)]),1)
        return ring(a)+path((-8,-3.6),(5,-3.6))+path((6,1.7),(-3,1.7))
    if k=='grid':
        body=disk(0,0,8.9).scale((1,1.04)).translate((0,-3.1))
        return ring(body+rect(-3.6,3,7.2,7)+rounded(-5.6,8,12,4.2,1))+((rect(-3.6,-13,1.3,19)+rect(2.3,-13,1.3,19)+rect(-10,0,20,1.4)+rect(-10,-6.9,20,1.4))^body)
    if k=='paw':
        a=soft(disk(-4,-6,4.9)+disk(4,-6,4.9)+disk(0,-3,5.5),1)
        for s in [-1,1]:
            for x,y,ang in [(3.6,8,10),(10,3,28)]:
                a+=disk(0,0,2.67).scale((1,1.37)).rotate(-s*ang).translate((s*x,y))
        return a
    if k=='capture':return ring(disk(0,0,11.7))+ring(disk(0,0,5.2))+disk(0,0,2.15)+path((-11.7,0),(-5.2,0))+path((5.2,0),(11.7,0))
