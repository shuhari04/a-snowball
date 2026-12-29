from model import *
from itertools import combinations
def load(name):
    t=tm.load(TMP/(name+'.stl'))
    assert t.is_volume,name
    return solid(t.vertices,t.faces)
def rot(m,deg):
    return m.translate((-P,0,0)).rotate((0,0,deg)).translate((P,0,0))
