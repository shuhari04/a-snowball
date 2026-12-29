from model import *
def profile(points):
    return poly(points).revolve(144)
def axles():
    section=[(0,0),(11.4,0),(12.65,.56),(13.56,1.48),(14,2.25),(14.2,3.1),(14.2,4.1),(13.8,4.5),(7.12,4.5),(7.12,28.78),(5.3,28.78),(5.3,32.52),(5.97,33.11),(7.025,33.39),(7.025,35.1),(6.42,35.7),(0,35.7)]
    pin=profile(section)
    save(pin,'pin',STL)
    save(pin.rotate((180,0,0)).translate((P,0,16.5)),'pin')
    ring=C.circle(8.18,160)-C.circle(5.48,160)
    opening=poly([(0,-4.98),(3.5,-4.98),(6.95,-6.05),(10,-6.2),(10,6.2),(6.95,6.05),(3.5,4.98),(0,4.98)])
    ring=(ring-opening).offset(-.52,circular_segments=64).offset(.52,circular_segments=64)
    for thick in (3.6,3.4):
        clip=fill(ring,0,thick)
        key='keeper' if thick==3.6 else 'keeper-relaxed'
        save(clip,key,STL)
        save(clip.translate((P,0,-12.35-thick)),key)
    for size,flat,nut_h,head in [(4,7,5,7),(5,8,5,8.5),(6,10,6,10)]:
        h=size/2+.28
        sleeve=hole(0,0,7.12,0,24.2)-hole(0,0,h,-1,26)
        washer=profile([(h,0),(11.8,0),(12.4,.6),(12.4,1.2),(12.,1.6),(h,1.6)])
        top=1.6+nut_h+.2
        pocket=profile([(h,0),(11.8,0),(12.4,.6),(12.4,1.6),(11.,3.),(10.,top-.6),(9.4,top),(h,top)])
        r=(flat+.40)/np.sqrt(3)
        pocket-=M.cylinder(top,r,r,6).translate((0,0,1.6))
        pocket-=M.cylinder(.6,r,r+.62,6).translate((0,0,top-.45))
        nut=M.cylinder(nut_h-1.3,flat/np.sqrt(3),flat/np.sqrt(3),6)+hole(0,0,flat/2-.1,nut_h-1.5,nut_h)
        nut-=hole(0,0,size/2,-1,nut_h+1)
        bolt=hole(0,0,size/2,-35,0)+hole(0,0,head/2,0,size)
        bolt-=M.cylinder(size, (size-1)/np.sqrt(3), (size-1)/np.sqrt(3),6).translate((0,0,size*.46))
        for label,part in [('sleeve',sleeve),('flat',washer),('seat',pocket)]:
            save(part,f'M{size}-{label}',STL)
        for label,part,z in [('sleeve',sleeve,-12.1),('upper',washer,12.1),('flat',washer.rotate((180,0,0)),-12.1),('seat',pocket.rotate((180,0,0)),-12.1),('bolt',bolt,13.7),('nut',nut.rotate((180,0,0)),-13.7)]:
            save(part.translate((P,0,z)),f'M{size}-{label}')
if __name__=='__main__':axles()
