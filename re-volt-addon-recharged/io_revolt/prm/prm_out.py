"""
Name:    prm_out
Purpose: Service layer for exporting Re-Volt .prm files

Description:
This module acts as the bridge between the Blender mesh objects and the raw binary data
It handles the orchestration of writing a .prm file from BMesh geometry
"""

import os
import bpy
import bmesh

from io_revolt.common.constants import FACE_PROP_MASK, FACE_QUAD, POLY_MAX, VERT_MAX
from io_revolt.common.math_utils import to_revolt_coord, to_revolt_axis, unreverse_face
from io_revolt.common.rv_objects import PRM, Vertex, Vector, Polygon, UV, Color
from io_revolt.common.blender_utils import get_all_lod, triangulate_ngons


def export_file(filepath: str) -> bool | None:
    """ High-level function to export one or more LoDs to a .prm file """
    prm_to_export = []

    obj = bpy.context.view_layer.objects.active
    if not obj or obj.type != 'MESH':
        print("Warning: No active mesh object selected.")
        return

    # Handling of LoD (presence/absence)
    if "|q" in obj.data.name:
        prm_to_export = build_prm_from_geometry(get_all_lod(obj.data.name.split('|')[0]))
    else:
        prm_to_export.append(build_prm_from_geometry(bpy.data.meshes[obj.data.name]))

    try:
        with open(filepath, 'wb') as file:
            for prm in prm_to_export:
                if prm:
                    prm.write(file)
    except Exception as exception:
        print(f"Error: Failed to write to prm file {filepath}: {exception}")
        return

    print(f"Successfully exported {len(prm_to_export)} PRM structures to {os.path.basename(filepath)}")
    return True


def build_prm_from_geometry(mesh: bpy.types.Mesh) -> PRM | None:
    """
    Low-level function to build a PRM structure from a BMesh geometry
    Handles Triangles, Quads, and N-gons generically
    """
    prm = PRM()

    b_mesh = bmesh.new()
    b_mesh.from_mesh(mesh)

    prm.polygon_count = len(b_mesh.faces)
    prm.vertex_count = len(b_mesh.verts)
    if prm.polygon_count > POLY_MAX:
        print(f"Error: Can't export mesh, too many polygons ({prm.polygon_count})")
        return None
    if prm.vertex_count > VERT_MAX:
        print(f"Error: Can't export mesh, too many vertices ({prm.vertex_count})")
        return None

    uv_layer = b_mesh.loops.layers.uv["UVMap"]
    vc_layer = b_mesh.loops.layers.color["Col"]
    va_layer = b_mesh.loops.layers.color["Alpha"]
    type_layer = b_mesh.faces.layers.int["Type"]
    texnum_layer = b_mesh.faces.layers.int["Texture Number"]

    # ReVolt can only use tris and quads
    num_ngons = triangulate_ngons(b_mesh)
    if num_ngons > 0:
        print(f"Triangulated {num_ngons} n-gons")

    b_mesh.verts.index_update()

    # Create vertices
    for vert in b_mesh.verts:
        coord = to_revolt_coord(vert.co)
        normal = to_revolt_axis(vert.normal)
        new_vert = Vertex()
        new_vert.position = Vector(data=coord)
        new_vert.normal = Vector(data=normal)
        prm.vertices.append(new_vert)

    # Create the faces
    for face in b_mesh.faces:
        polygon = Polygon()

        is_tri = len(face.verts) == 3
        polygon.type = face[type_layer] & FACE_PROP_MASK
        if not is_tri:
            polygon.type |= FACE_QUAD

        verts = [face.verts[index].index for index in range(len(face.verts))]
        polygon.vertex_indices = unreverse_face(verts, is_tri)

        colors = []
        uvs = []
        # Handle the face's loops
        for index in range(len(face.loops)):
            color_vector = face.loops[index][vc_layer]
            alpha_vector = face.loops[index][va_layer]
            colors.append(Color(
                color=(int(color_vector[0] * 255),
                       int(color_vector[1] * 255),
                       int(color_vector[2] * 255)
                       ),
                alpha=(255 - int(((alpha_vector[0] + alpha_vector[1] + alpha_vector[2]) * 255) / 3))
            ))
            uv_vector = face.loops[index][uv_layer]
            uvs.append(UV(uv=(
                uv_vector.uv[0],
                1 - uv_vector.uv[1]
            )))

        # Apply colors, uv and texture number
        polygon.colors = unreverse_face(colors, is_tri, Color(color=(255, 255, 255), alpha=255))
        polygon.uv = unreverse_face(uvs, is_tri, UV())
        if texnum_layer:
            polygon.texture = face[texnum_layer]
        else:
            polygon.texture = -1

        prm.polygons.append(polygon)

    b_mesh.free()
    return prm
