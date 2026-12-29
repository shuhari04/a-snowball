from model import *
def weight_zone(original,key,cut):
    # Print coordinates. In-plane X points to the dovetail. Preserve a
    # flared load path spreading from the handle to the centre of the shell.
    face=rect(-49,-60,94,120)
    neck=C.batch_hull([disk(16,0,18.5),disk(50,0,21.5)])
    mask=face-neck
    target=fill(mask,1.48,cut-8.0)
    # Keep a small clearance beyond the convex hull to avoid coplanar seams.
    envelope=M.hull_points(original.vertices).simplify(.12).translate((0,0,-cut/2)).scale((1.045,1.045,1.065)).translate((0,0,cut/2))
    return mesh(target^envelope)
