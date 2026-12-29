"""Reduce coplanar and high-density triangles for the upload copy only."""
import sys
import zipfile
from xml.etree import ElementTree as ET
import bpy
from mathutils.bvhtree import BVHTree

source_path, output_path = sys.argv[sys.argv.index("--") + 1:]
namespace = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
prefix = "{" + namespace + "}"
ET.register_namespace("", namespace)
with zipfile.ZipFile(source_path) as source, zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as output:
    for name in source.namelist():
        data = source.read(name)
        if not name.startswith("3D/Objects/") or not name.endswith(".model"):
            output.writestr(name, data)
            continue
        root = ET.fromstring(data)
        for node in root.iter(prefix + "mesh"):
            vertices_node = node.find(prefix + "vertices")
            triangles_node = node.find(prefix + "triangles")
            vertices = [tuple(float(v.get(axis)) for axis in "xyz") for v in vertices_node]
            faces = [tuple(int(f.get(axis)) for axis in ("v1", "v2", "v3")) for f in triangles_node]
            if len(faces) < 15000:
                continue
            mesh = bpy.data.meshes.new("mold")
            mesh.from_pydata(vertices, [], faces)
            model = bpy.data.objects.new("mold", mesh)
            bpy.context.collection.objects.link(model)
            modifier = model.modifiers.new("Reduce triangles", "DECIMATE")
            modifier.ratio = 0.36
            depsgraph = bpy.context.evaluated_depsgraph_get()
            depsgraph.update()
            result = model.evaluated_get(depsgraph).data
            new_vertices = [tuple(v.co) for v in result.vertices]
            new_faces = [tuple(p.vertices) for p in result.polygons]
            tree = BVHTree.FromPolygons(new_vertices, new_faces, all_triangles=True)
            max_error = max(tree.find_nearest(v)[3] for v in vertices)
            print(name, len(faces), len(new_faces), max_error, flush=True)
            if max_error > 0.08:
                raise RuntimeError("Mesh difference exceeded 0.08 mm")
            vertices_node.clear()
            triangles_node.clear()
            for x, y, z in new_vertices:
                ET.SubElement(vertices_node, prefix + "vertex", {"x": f"{x:.5f}", "y": f"{y:.5f}", "z": f"{z:.5f}"})
            for a, b, c in new_faces:
                ET.SubElement(triangles_node, prefix + "triangle", {"v1": str(a), "v2": str(b), "v3": str(c)})
        output.writestr(name, ET.tostring(root, encoding="utf-8", xml_declaration=True))
