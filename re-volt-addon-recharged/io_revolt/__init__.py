"""
Name:    __init__
Purpose: Entry point for the Re-Volt MVP plugin

Description:
Handles the registration and unregistration of all plugin components
"""

import bpy

from . import operators
from .props_scene import RVSceneProperties
from .ui import RevoltScenePanel

bl_info = {
    "name": "ReVolt Recharged",
    "author": "Z3R0",
    "version": (1, 0, 0),
    "blender": (5, 0, 0),
    "location": "File > Import-Export",
    "description": "ReVolt Import/Export .prm",
    "category": "Import-Export"
}


# The intermediate class to attach properties to the scene
class RVScenePropertiesIntermediate(bpy.types.PropertyGroup):
    revolt: bpy.props.PointerProperty(type=RVSceneProperties)


# The list of all classes to register
classes = (
    RVSceneProperties,
    RVScenePropertiesIntermediate,
    operators.ImportPRM,
    operators.ExportPRM,
    RevoltScenePanel,
)


def register():
    # 1. Register all classes
    for cls in classes:
        bpy.utils.register_class(cls)

    # 2. Attach the properties to the Blender Scene
    bpy.types.Scene.revolt = bpy.props.PointerProperty(type=RVScenePropertiesIntermediate)

    # 3. Add the operator to the File > Import menu
    bpy.types.TOPBAR_MT_file_import.prepend(operators.menu_func_import)
    bpy.types.TOPBAR_MT_file_export.prepend(operators.menu_func_export)

    print("--- REVOLT RECHARGED REGISTERED ---")


def unregister():
    # 1. Remove the menu entry
    bpy.types.TOPBAR_MT_file_import.remove(operators.menu_func_import)
    bpy.types.TOPBAR_MT_file_export.remove(operators.menu_func_export)

    # 2. Remove the property from the scene
    del bpy.types.Scene.revolt

    # 3. Unregister all classes
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    print("--- REVOLT RECHARGED UNREGISTERED ---")
