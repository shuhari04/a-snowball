import copy
import json
import sys
import uuid
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

here = Path(__file__).resolve().parent
source = here.parent / "print/A1-PETG"
folder = here / "build/3mf"
folder.mkdir(parents=True, exist_ok=True)
core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
production = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
bambu = "http://schemas.bambulab.com/package/2021"
relationships = "http://schemas.openxmlformats.org/package/2006/relationships"
tag = lambda ns, name: f"{{{ns}}}{name}"

def read_xml(z, key):
    return ET.fromstring(z.read(key))

def write_xml(x):
    return ET.tostring(x, encoding="utf-8", xml_declaration=True)

ET.register_namespace("", core)
ET.register_namespace("p", production)
ET.register_namespace("BambuStudio", bambu)

placements = json.loads((here / "placement.json").read_text())
packs = {}
for number, name in enumerate(["04-ball", "12-cube", "16-swirl"]):
    with ZipFile(source / (name + ".3mf")) as z:
        current = read_xml(z, "3D/3dmodel.model")
        config = read_xml(z, "Metadata/model_settings.config")
        rel = read_xml(z, "3D/_rels/3dmodel.model.rels")
        if number == 0:
            root = copy.deepcopy(current)
            model_config = copy.deepcopy(config)
            relation_root = ET.Element(rel.tag)
            build = root.find(tag(core, "build"))
            resources = root.find(tag(core, "resources"))
            for target in [build, resources]:
                for element in list(target):
                    target.remove(element)
            for element in root.findall(tag(core, "metadata")):
                if element.get("name", "").startswith("Thumbnail_"):
                    root.remove(element)
            plate = model_config.find("plate")
            for element in list(model_config):
                if element.tag == "object":
                    model_config.remove(element)
            for element in list(plate):
                if element.tag == "model_instance":
                    plate.remove(element)
                elif element.get("key") == "plater_name":
                    element.set("value", "a-snowball 04-12-16")
            for key in ["[Content_Types].xml", "_rels/.rels", "Metadata/project_settings.config"]:
                packs[key] = z.read(key)
        assert json.loads(z.read("Metadata/project_settings.config")) == json.loads(packs["Metadata/project_settings.config"])
        offsets = number * 10
        for entry in rel:
            path = entry.get("Target")
            new_path = path.replace("/Objects/", f"/Objects/{name}-")
            external = read_xml(z, path[1:])
            external.set("xmlns:BambuStudio", bambu)
            for external_obj in external.find(tag(core, "resources")):
                external_obj.set("id", str(int(external_obj.get("id")) + offsets))
                if tag(production, "UUID") in external_obj.attrib:
                    external_obj.set(tag(production, "UUID"), str(uuid.uuid4()))
            packs[new_path[1:]] = write_xml(external)
            entry.set("Id", f"r{len(relation_root)+1}")
            entry.set("Target", new_path)
            relation_root.append(entry)
        for element in current.find(tag(core, "resources")):
            element.set("id", str(int(element.get("id")) + offsets))
            for comp in element.iter(tag(core, "component")):
                k = tag(production, "path")
                comp.set(k, comp.get(k).replace("/Objects/", f"/Objects/{name}-"))
                comp.set("objectid", str(int(comp.get("objectid")) + offsets))
            resources.append(element)
        for element in config.findall("object"):
            element.set("id", str(int(element.get("id")) + offsets))
            for part in element.findall("part"):
                part.set("id", str(int(part.get("id")) + offsets))
            model_config.insert(list(model_config).index(plate), element)
        names = {x.get("id"): x.find("metadata[@key='name']").get("value") for x in model_config.findall("object")}
        for element in current.find(tag(core, "build")):
            new_id = str(int(element.get("objectid")) + offsets)
            element.set("objectid", new_id)
            if placements:
                element.set("transform", placements[names[new_id]])
            build.append(element)
        for instance in config.find("plate").findall("model_instance"):
            obj = instance.find("metadata[@key='object_id']")
            obj.set("value", str(int(obj.get("value")) + offsets))
            instance.find("metadata[@key='identify_id']").set("value", str(100 + len(plate)))
            plate.append(instance)
if model_config.find("assemble") is not None:
    model_config.remove(model_config.find("assemble"))

for node in root.iter():
    uuid_key = tag(production, "UUID")
    if uuid_key in node.attrib:
        node.set(uuid_key, str(uuid.uuid4()))

packs["3D/3dmodel.model"] = write_xml(root)
packs["Metadata/model_settings.config"] = write_xml(model_config)
ET.register_namespace("", relationships)
packs["3D/_rels/3dmodel.model.rels"] = write_xml(relation_root)
dest = folder / "a-snowball-04-12-16.3mf"
with ZipFile(dest, "w", ZIP_DEFLATED) as out:
    for key, data in packs.items():
        out.writestr(key, data)
