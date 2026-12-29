from model import *
from xml.etree import ElementTree as ET
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import re
from shapely.geometry import Polygon
from shapely import union_all
class Pen(BasePen):
    def __init__(self):
        super().__init__(None)
        self.rows=[]
    def _moveTo(self,pt):self.rows.append([pt])
    def _lineTo(self,pt):self.rows[-1].append(pt)
    def _closePath(self):pass
    def _curveToOne(self,b,c,d):
        a,b,c,d=map(np.asarray,[self.rows[-1][-1],b,c,d])
        for t in np.linspace(0,1,21)[1:]:
            self._lineTo((1-t)**3*a+3*t*(1-t)**2*b+3*t**2*(1-t)*c+t**3*d)
    def _qCurveToOne(self,b,c):
        a,b,c=map(np.asarray,[self.rows[-1][-1],b,c])
        for t in np.linspace(0,1,21)[1:]:self._lineTo((1-t)**2*a+2*t*(1-t)*b+t*t*c)
def transform(e):
    m=np.eye(3)
    for typ,vals in re.findall(r'(translate|scale)\((.*?)\)',e.get('transform','')):
        t=np.eye(3);v=list(map(float,vals.split()))
        if typ=='translate':t[:2,2]=v
        else:t[0,0]=v[0];t[1,1]=v[-1]
        m=m@t
    return m
def letters():
    art=ET.parse(Path(__file__).with_name('kind-alike.svg')).getroot()
    symbols={}
    for group in art.findall('{*}g'):
        for path in group.findall('{*}path'):
            pen=Pen();parse_path(path.get('d'),pen)
            m=transform(group)@transform(path)
            symbols[path.get('id')]=[np.array(pts)@m[:2,:2].T+m[:2,2] for pts in pen.rows]
    a=np.vstack(sum(symbols.values(),[]))
    center=(a.min(0)+a.max(0))*.5
    for name,curves in symbols.items():
        yield name,[(curve-center)*np.array([1,-1])*30.8/np.ptp(a[:,0])+[300.3,-27.72] for curve in curves]
def engrave():
    a=tm.load(STL/'arm.stl')
    top=a.triangles[np.min(a.triangles[:,:,2],1)>22.799]
    flat=union_all([Polygon(t[:,:2]) for t in top])
    cuts=[]
    for name,curves in letters():
        outline=Polygon(curves[0],curves[1:])
        print(name,outline.area,flat.boundary.distance(outline))
        assert flat.contains(outline)
        cuts.append(C(curves,md.FillRule.EvenOdd))
    mark=C.batch_boolean(cuts,md.OpType.Add)
    print('mark',mark.bounds(),mark.area(),len(mark.decompose()))
    assert len(mark.decompose())==10
    original=solid(a.vertices,a.faces)
    result=original-fill(mark,22.,24)
    print('volume delta',original.volume()-result.volume())
    assert abs(original.volume()-result.volume()-.8*mark.area())<.001
    save(result,'arm-KIND',STL)
    save(armWorld(result,False),'armB')
