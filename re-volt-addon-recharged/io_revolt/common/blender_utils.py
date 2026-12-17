"""
Name:    blender_utils.py
Purpose: Blender-dependent helper functions (The Bridge)

Description:
Contains functions that interact with the Blender API (bpy, bmesh)
This module acts as a bridge between pure logic and the Blender environment
"""

import bpy
import bmesh
from mathutils import Matrix


# --- UI & Display Helpers ---

def msg_box(message: str, icon: str = "INFO"):
    """
    Displays a standard Blender popup dialog
    Note: This requires an operator to be registered to work via 'bpy.ops'
    """
    # We use a simple print as a fallback if the operator isn't ready
    print(f"[{icon}] {message}")

    # In a real plugin, this would call your DialogOperator
    # For the MVP, we'll rely on self.report in the operators
    try:
        bpy.ops.revolt.dialog("INVOKE_DEFAULT")
    except AttributeError:
        pass


def enable_texture_mode():
    """ Enables textured shading in the 3D viewport """
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.viewport_shade = "TEXTURED"


def enable_textured_solid_mode():
    """ Enables solid shading with textures visible (useful for modeling) """
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.viewport_shade = "SOLID"
                    space.show_textured_solid = True


def enable_solid_mode():
    """ Disables textured shading and returns to standard solid mode """
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.viewport_shade = "SOLID"
                    space.show_textured_solid = False


def request_redraw():
    """ Forces a redraw of the 3D Viewport and Image Editor """
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type in {"VIEW_3D", "IMAGE_EDITOR"}:
                area.tag_redraw()


# --- Geometry & Mesh Helpers ---

def apply_transformations(obj: bpy.types.Object, bm: bmesh.types.BMesh):
    """
    Applies the object's world transformations (Scale, Rotation, Location)
    directly to the BMesh data. This is vital for correct export
    """
    parent = obj.parent
    if parent:
        # Temporarily detach from parent to get world matrix correctly
        mat = obj.matrix_world.copy()
        old_mat = obj.matrix_basis.copy()
        obj.parent = None
        obj.matrix_world = mat

    # Apply scale/rotation/translation to the BMesh
    spc = obj.matrix_basis
    bmesh.ops.scale(bm, vec=obj.scale, space=spc, verts=bm.verts)

    # Apply rotation
    bmesh.ops.rotate(
        bm,
        cent=obj.location,
        matrix=obj.rotation_euler.to_matrix(),
        space=spc,
        verts=bm.verts
    )

    # Apply translation
    bmesh.ops.transform(
        bm,
        matrix=Matrix.Translation(obj.location),
        space=spc,
        verts=bm.verts
    )

    # Restore parent relationship
    if parent and not obj.parent:
        obj.parent = parent
        obj.matrix_basis = old_mat


def merge_objects_to_bmesh(objs: list[bpy.types.Object]) -> bmesh.types.BMesh:
    """
    Merges multiple Blender objects into a single BMesh
    Used primarily for exporting complex scenes or collision grids
    """
    bm_all = bmesh.new()

    for obj in objs:
        if obj.type != 'MESH':
            continue

        print(f"Preparing object {obj.name} for merge...")

        # Create a temporary mesh to hold the transformed data
        temp_mesh = bpy.data.meshes.new("temp_merge_mesh")
        bm_temp = bmesh.new()
        bm_temp.from_mesh(obj.data)

        # Apply transformations so the merged mesh is in world space
        apply_transformations(obj, bm_temp)

        # Transfer to temp mesh then to the master BMesh
        bm_temp.to_mesh(temp_mesh)
        bm_all.from_mesh(temp_mesh)

        # Cleanup
        bm_temp.free()
        bpy.data.meshes.remove(temp_mesh, do_unlink=True)

    return bm_all


def triangulate_ngons(bm: bmesh.types.BMesh) -> int:
    """
    Triangulates faces with more than 4 vertices
    Re-Volt only supports triangles and quads
    """
    faces_to_tri = [f for f in bm.faces if len(f.verts) > 4]
    if faces_to_tri:
        bmesh.ops.triangulate(bm, faces=faces_to_tri, quad_method='BEAUTY', ngon_method='BEAUTY')
    return len(faces_to_tri)


def get_all_lod(namestr):
    """ Gets all LoD meshes belonging to a mesh (including that mesh) """
    meshes = []
    for me in bpy.data.meshes:
        if "|q" in me.name and namestr in me.name:
            meshes.append(me)
    return meshes
