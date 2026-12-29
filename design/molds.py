from improve import *
def build(kind,front):
    key=kind+('A' if front else 'B')
    ice=M.sphere(40,196).trim_by_plane((0,1,0),0)
    outer=M.sphere(44.35,128)
    cut=44.4
    save(ice,key+'Cast')
    def orient(a):return a.mirror((0,0,1)).translate((0,0,H)) if front else a.translate((0,0,-H))
    case=outer_case(outer,cut)+orient(mount(kind)+web(cut))
    shell=case-(M.sphere(40,196) if kind=='ball' else ice+ice.mirror((0,1,0)))
    for z in (29,-68):shell-=M.cylinder(39,1.7,1.7,48).translate((0,0,z))
    save(shell.mirror((0,1,0)) if front else shell,key)
    pr=onBed((shell+orient(toe(cut))).simplify(.00001).rotate((-90,0,0)))
    save(pr.mirror((0,1,0)) if front else pr,key,STL)
    print('bed area',pr.slice(.1).area())
def ball():
    for front in [True,False]:build('ball',front)
    save(M.sphere(40,196),'ballSnow')
