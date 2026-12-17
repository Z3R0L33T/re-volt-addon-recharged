"""
Name:    prm_in.py
Purpose: Service layer for importing Re-Volt .prm files

Description:
This module acts as the bridge between the raw binary data and the Blender mesh objects
It handles the orchestration of reading files and constructing BMesh geometry
"""

import os
import bpy
import bmesh

from bmesh.types import BMesh
from mathutils import Vector

from io_revolt.common.constants import FACE_QUAD
from io_revolt.common.math_utils import to_blender_coord, to_blender_axis, reverse_face
from io_revolt.common.rv_objects import PRM


def import_file(filepath: str, scene: bpy.types.Scene) -> bool | None:
    """ High-level function to import a .prm file """
    meshes_data = []

    # Read the binary data using rvstruct
    try:
        file_size = os.path.getsize(filepath)
        with open(filepath, 'rb') as file:
            while file.tell() < file_size:
                prm = PRM(file)
                meshes_data.append(prm)
    except Exception as exception:
        print(f"Error: Can't read .prm file {filepath}\n{exception}")
        return None

    print(f"Successfully parsed {len(meshes_data)} PRM structures from {os.path.basename(filepath)}")

    last_object = None

    # Convert each PRM structure into a Blender Mesh
    for prm_index, prm in enumerate(meshes_data):
        mesh_name = f"{os.path.basename(filepath)}_{prm_index}"
        new_mesh = bpy.data.meshes.new(mesh_name)

        # Build the geometry
        new_bmesh = build_geometry_from_prm(prm)

        # Finalize the mesh
        new_bmesh.to_mesh(new_mesh)
        new_bmesh.free()

        # Create the object and link it to the scene
        obj = bpy.data.objects.new(mesh_name, new_mesh)
        scene.collection.objects.link(obj)

        if prm_index == 0:
            obj.select_set(True)
            last_object = obj

    bpy.context.view_layer.objects.active = last_object

    return True


def build_geometry_from_prm(prm: PRM) -> BMesh:
    """
    Low-level function to build BMesh geometry from a PRM structure
    Handles Triangles and Quads generically
    """
    b_mesh = bmesh.new()

    # Initialize layers
    # We only create layers that are actually used in the loop below.
    uv_layer = b_mesh.loops.layers.uv.new("UVMap")
    vc_layer = b_mesh.loops.layers.color.new("Col")
    va_layer = b_mesh.loops.layers.color.new("Alpha")
    type_layer = b_mesh.faces.layers.int.new("Type")
    texnum_layer = b_mesh.faces.layers.int.new("Texture Number")

    # Create vertices
    for vert in prm.vertices:
        coord = to_blender_coord(vert.position.data)
        normal = to_blender_axis(vert.normal.data)
        new_vert = b_mesh.verts.new(Vector(coord))
        new_vert.normal = Vector(normal)

    b_mesh.verts.ensure_lookup_table()

    material_cache = {}

    # Create polygons
    for polygon in prm.polygons:
        is_tri = not (polygon.type & FACE_QUAD)
        num_loops = 3 if is_tri else 4
        indices = polygon.vertex_indices[0:num_loops]

        # Create the face
        try:
            face = b_mesh.faces.new([b_mesh.verts[i] for i in reversed(indices)])
        except Exception as exception:
            print(f"Warning: Skipping face due to error\n{exception}")
            continue

        # Prepare Data (Winding Order)
        uvs = reverse_face(polygon.uv[:num_loops], is_tri)
        colors = reverse_face(polygon.colors[:num_loops], is_tri)

        # Assign Face-level Properties
        face[type_layer] = polygon.type
        face[texnum_layer] = polygon.texture

        # Loop-level Assignment (UV, Colors, Alpha)
        for loop_index in range(num_loops):
            loop = face.loops[loop_index]

            # UV Mapping
            loop[uv_layer].uv = (uvs[loop_index].u, 1.0 - uvs[loop_index].v)

            # Vertex Colors (RGB) - Normalizing 0-255 to 0.0-1.0
            color = colors[loop_index].color
            loop[vc_layer] = (color[0] / 255.0, color[1] / 255.0, color[2] / 255.0, 1.0)

            # Alpha Channel (VA Layer)
            alpha = 1.0 - (colors[loop_index].alpha / 255.0)
            loop[va_layer] = (alpha, alpha, alpha, 1.0)

        # Finalize Face
        face.smooth = True

    # Finalize the BMesh
    b_mesh.normal_update()

    return b_mesh
