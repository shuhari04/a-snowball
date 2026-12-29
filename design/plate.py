from model import *
import json,zipfile,os,uuid,xml.etree.ElementTree as ET
from jobs import jobs
from zone import weight_zone
base=Path(__file__).with_name("A1-template.zip")
W=OUT/'3mf'; W.mkdir(exist_ok=True)
with zipfile.ZipFile(base) as z:
    ref={k:z.read(k) for k in z.namelist()}
C='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06'
R='http://schemas.openxmlformats.org/package/2006/relationships'
B='http://schemas.bambulab.com/package/2021'
prefix=f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="{C}" xmlns:BambuStudio="{B}" xmlns:p="{P}" requiredextensions="p">
<metadata name="Application">BambuStudio-02.09.02.62</metadata>
<metadata name="BambuStudio:3mfVersion">1</metadata>
<resources>'''
def pack(name,isCup,items):
    s=json.loads(ref['Metadata/project_settings.config'])
    s.update(filament_colour=['#D7D8D5'], filament_multi_colour=['#D7D8D5'],
        layer_height='0.16',initial_layer_print_height='0.2',initial_layer_speed=['20'],initial_layer_infill_speed=['27'],
        enable_prime_tower='0',wall_loops='6',sparse_infill_density='28%' if name=='Full' else '17%',sparse_infill_pattern='gyroid',
        wall_generator='arachne',infill_direction='146' if name=='Arms' else '140' if name=='Full' else '50',top_shell_layers='9',bottom_shell_layers='8',
        elefant_foot_compensation='0.15',brim_type='outer_only' if isCup else 'no_brim',
        brim_width='2.4' if name=='Full' else '3.5',brim_object_gap='0.22',
        enable_support='0',reduce_crossing_wall='1',z_hop=['0.6'],z_hop_types=['Normal Lift'],
        nozzle_temperature=['250'],nozzle_temperature_initial_layer=['255'],
        filament_max_volumetric_speed=['7.5'],top_solid_infill_flow_ratio=['0.98'],
        top_surface_acceleration=['800'],inner_wall_acceleration=['2600'],outer_wall_acceleration=['1400'],
        default_acceleration=['3000'],travel_acceleration=['4800'],outer_wall_speed=['42'],inner_wall_speed=['85'],
        top_surface_speed=['27'],bridge_speed=['22'],internal_solid_infill_speed=['84'],sparse_infill_speed=['95'],
        infill_wall_overlap='13%',print_sequence='by layer')
    if not isCup:
        s.update(filament_colour=['#FF571C'],filament_multi_colour=['#FF571C'],
                 layer_height='0.2',sparse_infill_density='80%',top_shell_layers='6',bottom_shell_layers='6')
    root=prefix;build=f'<build p:UUID="{uuid.uuid4()}">'
    cfg='<config>';plate=f'<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="{name}"/><metadata key="locked" value="false"/><metadata key="filament_map_mode" value="Auto For Flush"/>'
    rels=f'<Relationships xmlns="{R}">'
    d={k:ref[k] for k in ('[Content_Types].xml','_rels/.rels')}
    for i,(part,deg,x,y) in enumerate(items):
        a=tm.load(STL/(part+'.stl'))
        assert a.is_volume
        rot=tm.transformations.rotation_matrix(np.deg2rad(deg),[0,0,1])
        zone=weight_zone(a,part,a.extents[2]) if isCup else None
        a.apply_transform(rot)
        off=-a.bounds.mean(axis=0)
        a.apply_translation(off)
        if zone is not None:
            zone.apply_transform(rot)
            zone.apply_translation(off)

        pos=np.array([x,y,a.extents[2]/2])
        print(name,part,(a.bounds+pos).round(2));assert (a.bounds[0,:2]+pos[:2]>3).all() and (a.bounds[1,:2]+pos[:2]<253).all()
        n=2*i+1;m=n+1;file=f'3D/Objects/object_{n}.model'
        head=prefix+f'<object id="{n}" p:UUID="{uuid.uuid4()}" type="model"><mesh><vertices>\n'
        vs=''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>\n'%tuple(v) for v in a.vertices)
        ts=''.join('<triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(t) for t in a.faces)
        d[file]=head+vs+'</vertices><triangles>\n'+ts+'</triangles></mesh></object></resources><build/></model>'
        rels+=f'<Relationship Target="/{file}" Id="rel-{n}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        root+=f'<object id="{m}" p:UUID="{uuid.uuid4()}" type="model"><components><component p:path="/{file}" objectid="{n}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>'
        build+=f'<item objectid="{m}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 {x} {y} {pos[2]}" printable="1"/>'
        opt='<metadata key="brim_type" value="no_brim"/><metadata key="enable_support" value="0"/>' if not isCup else '<metadata key="sparse_infill_density" value="17%"/>'
        cfg+=f'<object id="{m}"><metadata key="name" value="{part}"/><metadata key="extruder" value="1"/>{opt}<metadata face_count="{len(a.faces)}"/><part id="{n}" subtype="normal_part" uuid="{uuid.uuid4()}"><metadata key="name" value="{part}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="source_file" value="{part}.stl"/><mesh_stat face_count="{len(a.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part></object>'
        if zone is not None:
            mid=101+i
            walls,infill=4,15
            assert zone.is_volume
            vs=''.join('<vertex x="%.9g" y="%.9g" z="%.9g"/>\n'%tuple(v) for v in zone.vertices)
            ts=''.join('<triangle v1="%d" v2="%d" v3="%d"/>\n'%tuple(t) for t in zone.faces)
            d[file]=d[file].replace('</resources>',f'<object id="{mid}" p:UUID="{uuid.uuid4()}" type="model"><mesh><vertices>'+vs+'</vertices><triangles>'+ts+'</triangles></mesh></object></resources>')
            root=root.removesuffix('</components></object>')+f'<component p:path="/{file}" objectid="{mid}" p:UUID="{uuid.uuid4()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/></components></object>'
            cfg=cfg.removesuffix('</object>')+f'<part id="{mid}" subtype="modifier_part" uuid="{uuid.uuid4()}"><metadata key="name" value="壳体减重区"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="wall_loops" value="{walls}"/><metadata key="sparse_infill_density" value="{infill}%"/><mesh_stat face_count="{len(zone.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/></part></object>'
        plate+=f'<model_instance><metadata key="object_id" value="{m}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{i+10}"/></model_instance>'
    d['Metadata/project_settings.config']=json.dumps(s,ensure_ascii=False,indent=2)
    d['Metadata/model_settings.config']=cfg+plate+'</plate><assemble/></config>'
    d['3D/_rels/3dmodel.model.rels']=rels+'</Relationships>'
    d['3D/3dmodel.model']=root+'</resources>'+build+'</build></model>'
    with zipfile.ZipFile(W/(name+'.3mf'),'w',zipfile.ZIP_DEFLATED) as z:
        for k,v in d.items():z.writestr(k,v)
if __name__=='__main__':
    import sys
    for name in (sys.argv[1:] or jobs):pack(name,*jobs[name][1:])
