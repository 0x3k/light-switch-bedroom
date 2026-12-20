"""Write a 3MF that Bambu Studio opens as a ready project layout.

Each object can hold several parts (e.g. the shell and its in-place diffuser),
each part gets a filament slot, and each object goes on its own plate. The
layout mirrors what Bambu Studio itself writes: meshes in 3D/Objects/*.model,
parts and plates in Metadata/model_settings.config.
"""

import zipfile
from dataclasses import dataclass, field
from xml.sax.saxutils import escape

import numpy as np

NS = (
    'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
    'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
    'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
    'requiredextensions="p"'
)
MODEL_REL = "http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"

# Bambu Studio lays plates out in a grid, each 1.2 bed widths apart.
PLATE_GAP = 0.2


@dataclass
class Part:
    name: str
    shape: object          # build123d shape, already in print orientation
    filament: int          # 1-based filament slot


@dataclass
class PrintObject:
    name: str
    parts: list = field(default_factory=list)
    plate: int = 1         # 1-based plate number
    position: tuple = None # absolute (x, y) of the object's center; None = center of its plate


def mesh(shape, tolerance=0.01, angular_tolerance=0.1):
    """Indexed triangle mesh with shared vertices (closed, so slicers see no open edges)."""
    verts, tris = shape.tessellate(tolerance, angular_tolerance)
    v = np.array([(p.X, p.Y, p.Z) for p in verts], dtype=float)
    t = np.array(tris, dtype=np.int64)
    key = np.round(v, 5)
    uniq, inverse = np.unique(key, axis=0, return_inverse=True)
    t = inverse.reshape(-1)[t]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return uniq, t


def open_edges(tris) -> int:
    """Edges not shared by exactly two triangles (0 for a watertight mesh)."""
    e = np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), axis=1)
    _, counts = np.unique(e, axis=0, return_counts=True)
    return int((counts != 2).sum())


def _mesh_xml(obj_id, verts, tris):
    lines = [f'  <object id="{obj_id}" type="model">', "   <mesh>", "    <vertices>"]
    lines += [f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in verts]
    lines += ["    </vertices>", "    <triangles>"]
    lines += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris]
    lines += ["    </triangles>", "   </mesh>", "  </object>"]
    return "\n".join(lines)


def write(path, objects, bed=(256.0, 256.0), application="light-switch-bedroom cad/panel.py"):
    """Write objects to a 3MF. Each object is centered on its plate.

    Returns a report: per part, its triangle count and open-edge count.
    """
    plates = sorted({o.plate for o in objects})
    cols = int(np.ceil(np.sqrt(len(plates))))
    report = []

    part_id = 0
    obj_files = {}       # file path -> list of mesh object xml
    components = []      # (object id, [(file, part id, part)])
    build = []           # (object id, x, y, z)
    next_obj_id = 1000   # top-level object ids, kept clear of part ids

    for n, obj in enumerate(objects, start=1):
        file = f"/3D/Objects/object_{n}.model"
        meshes = []
        # common frame for all parts: centered in x/y, resting on z=0
        all_v = []
        for part in obj.parts:
            v, t = mesh(part.shape)
            meshes.append((part, v, t))
            all_v.append(v)
        stacked = np.vstack(all_v)
        lo, hi = stacked.min(axis=0), stacked.max(axis=0)
        shift = np.array([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])

        entries = []
        for part, v, t in meshes:
            part_id += 1
            obj_files.setdefault(file, []).append(_mesh_xml(part_id, v + shift, t))
            entries.append((file, part_id, part))
            report.append((obj.name, part.name, len(t), open_edges(t)))
        next_obj_id += 1
        components.append((next_obj_id, obj, entries))

        if obj.position is not None:
            x, y = obj.position
        else:
            idx = plates.index(obj.plate)
            col, row = idx % cols, idx // cols
            x = bed[0] / 2 + col * bed[0] * (1 + PLATE_GAP)
            y = bed[1] / 2 - row * bed[1] * (1 + PLATE_GAP)
        build.append((next_obj_id, x, y, 0.0))

    model = ['<?xml version="1.0" encoding="UTF-8"?>', f'<model unit="millimeter" xml:lang="en-US" {NS}>']
    model.append(f' <metadata name="Application">{escape(application)}</metadata>')
    model.append(' <metadata name="BambuStudio:3mfVersion">1</metadata>')
    model.append(" <resources>")
    for oid, obj, entries in components:
        model.append(f'  <object id="{oid}" type="model">')
        model.append("   <components>")
        for file, pid, _ in entries:
            model.append(f'    <component p:path="{file}" objectid="{pid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
        model.append("   </components>")
        model.append("  </object>")
    model.append(" </resources>")
    model.append(" <build>")
    for oid, x, y, z in build:
        model.append(f'  <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} {z:.4f}" printable="1"/>')
    model.append(" </build>")
    model.append("</model>")

    cfg = ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    for oid, obj, entries in components:
        cfg.append(f'  <object id="{oid}">')
        cfg.append(f'    <metadata key="name" value="{escape(obj.name)}"/>')
        cfg.append(f'    <metadata key="extruder" value="{entries[0][2].filament}"/>')
        for _, pid, part in entries:
            cfg.append(f'    <part id="{pid}" subtype="normal_part">')
            cfg.append(f'      <metadata key="name" value="{escape(part.name)}"/>')
            cfg.append('      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>')
            cfg.append(f'      <metadata key="extruder" value="{part.filament}"/>')
            cfg.append("    </part>")
        cfg.append("  </object>")
    for plate in plates:
        cfg.append("  <plate>")
        cfg.append(f'    <metadata key="plater_id" value="{plate}"/>')
        cfg.append('    <metadata key="plater_name" value=""/>')
        cfg.append('    <metadata key="locked" value="false"/>')
        for oid, obj, _ in components:
            if obj.plate == plate:
                cfg.append("    <model_instance>")
                cfg.append(f'      <metadata key="object_id" value="{oid}"/>')
                cfg.append('      <metadata key="instance_id" value="0"/>')
                cfg.append("    </model_instance>")
        cfg.append("  </plate>")
    cfg.append("</config>")

    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="config" ContentType="text/xml"/>\n'
        "</Types>\n"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        f' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="{MODEL_REL}"/>\n'
        "</Relationships>\n"
    )
    model_rels = ['<?xml version="1.0" encoding="UTF-8"?>', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, file in enumerate(obj_files, start=1):
        model_rels.append(f' <Relationship Target="{file}" Id="rel-{i}" Type="{MODEL_REL}"/>')
    model_rels.append("</Relationships>")

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", "\n".join(model) + "\n")
        z.writestr("3D/_rels/3dmodel.model.rels", "\n".join(model_rels) + "\n")
        for file, objs in obj_files.items():
            body = ['<?xml version="1.0" encoding="UTF-8"?>', f'<model unit="millimeter" xml:lang="en-US" {NS}>', " <resources>"]
            body += objs
            body += [" </resources>", " <build/>", "</model>"]
            z.writestr(file.lstrip("/"), "\n".join(body) + "\n")
        z.writestr("Metadata/model_settings.config", "\n".join(cfg) + "\n")
    return report
