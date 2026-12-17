"""
Name:    math_utils
Purpose: Pure mathematical conversion and utility functions for Re-Volt

Description:
Contains functions for coordinate system conversion (Re-Volt <-> Blender),
bounding box calculations, and distance measurements
This module is Blender API independent
"""

from math import sqrt
from typing import Tuple, List

# Re-Volt scale factor
# Used to convert between Re-Volt units and Blender meters
SCALE = 0.01


def to_blender_axis(vec: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """
    Converts a Re-Volt axis orientation to Blender orientation
    Re-Volt uses a different coordinate system convention
    """
    return vec[0], vec[2], -vec[1]


def to_blender_coord(vec: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """
    Converts a Re-Volt coordinate vector to Blender coordinates,
    applying the global SCALE factor
    """
    return vec[0] * SCALE, vec[2] * SCALE, -vec[1] * SCALE


def to_blender_scale(num: float) -> float:
    """ Converts a Re-Volt scale value to Blender scale """
    return num * SCALE


def to_revolt_coord(vec: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """
    Converts a Blender coordinate vector back to Re-Volt coordinates,
    reversing the SCALE factor and the axis orientation
    """
    return vec[0] / SCALE, -vec[2] / SCALE, vec[1] / SCALE


def to_revolt_axis(vec: Tuple[float, float, float]) -> Tuple[float, float, float]:
    """ Converts a Blender axis orientation back to Re-Volt orientation """
    return vec[0], -vec[2], vec[1]


def to_revolt_scale(num: float) -> float:
    """ Converts a Blender scale value back to Re-Volt scale """
    return num / SCALE


def to_trans_matrix(matrix: List[List[float]]) -> List[List[float]]:
    """ Converts a 3x3 or 4x4 Re-Volt matrix to a 4x4 Blender-compatible transformation matrix """
    return [
        [matrix[0][0], matrix[2][0], -matrix[1][0], 0.0],
        [matrix[0][2], matrix[2][2], -matrix[1][2], 0.0],
        [-matrix[0][1], -matrix[2][1], matrix[1][1], 0.0],
        [0.0, 0.0, 0.0, 1.0]
    ]


def to_or_matrix(matrix: List[List[float]]) -> List[List[float]]:
    """ Converts a Re-Volt matrix to a 3x3 orientation matrix for Blender """
    return [
        [matrix[0][0], -matrix[2][0], matrix[1][0]],
        [-matrix[0][2], matrix[2][2], -matrix[1][2]],
        [matrix[0][1], -matrix[2][1], matrix[1][1]]
    ]


def rvbbox_from_verts(verts: List[any]) -> Tuple[float, float, float, float, float, float]:
    """
    Calculates a Re-Volt style Bounding Box (min/max per axis)
    from a list of Blender vertices

    Args:
        verts: A list of objects with a '.co' attribute (Blender vertices)

    Returns:
        Tuple (xlo, xhi, ylo, yhi, zlo, zhi) in Re-Volt units
    """
    # We use the Blender coordinates to find the bounds
    x_coords = [v.co[0] for v in verts]
    y_coords = [v.co[1] for v in verts]
    z_coords = [v.co[2] for v in verts]

    # Convert bounds to Re-Volt space
    # Note: Re-Volt Y and Z axes are swapped/inverted compared to Blender
    xlo = min(x_coords) / SCALE
    xhi = max(x_coords) / SCALE
    ylo = -max(z_coords) / SCALE
    yhi = -min(z_coords) / SCALE
    zlo = min(y_coords) / SCALE
    zhi = max(y_coords) / SCALE

    return xlo, xhi, ylo, yhi, zlo, zhi


def get_distance(v1: Tuple[float, ...], v2: Tuple[float, ...]) -> float:
    """ Calculates the Euclidean distance between two points """
    return sqrt(sum((a - b) ** 2 for a, b in zip(v1, v2)))


def center_from_rvbbox(rvbbox: Tuple[float, float, float, float, float, float]) -> Tuple[float, float, float]:
    """ Calculates the center point of a Re-Volt bounding box """
    return (
        (rvbbox[0] + rvbbox[1]) / 2,
        (rvbbox[2] + rvbbox[3]) / 2,
        (rvbbox[4] + rvbbox[5]) / 2,
    )


def radius_from_bmesh(bm_verts: List[any], center: Tuple[float, float, float]) -> float:
    """
    Calculates the radius of a bounding sphere based on the furthest vertex

    Args:
        bm_verts: List of Blender vertices
        center: The center point in Re-Volt coordinates
    """
    # We convert each vertex to Re-Volt space before calculating distance
    # to ensure the radius is in Re-Volt units
    distances = [
        get_distance(center, to_revolt_coord(v.co))
        for v in bm_verts
    ]
    return max(distances) if distances else 0.0


def reverse_face(face: List[any], tri: bool = False) -> List[any]:
    """
    Reverses the order of vertices in a quad/triangle
    Useful for fixing face orientation (normals)
    """
    if tri:
        return face[2::-1]
    else:
        return face[::-1]


def unreverse_face(face: List[any], is_tri: bool = False, empty_object: any = None) -> List[any]:
    """
    Un-reverses the order of vertices in a quad/triangle
    """
    reversed_face = face[::-1]
    if is_tri:
        if empty_object:
            reversed_face.append(empty_object)
        else:
            reversed_face.append(0)
        return reversed_face
    else:
        return reversed_face
