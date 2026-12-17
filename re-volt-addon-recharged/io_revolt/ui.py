"""
Name:    ui
Purpose: Presentation layer for Re-Volt plugin

Description:
Contains the UI Panels that display the scene properties in Blender.
"""

import bpy


class RevoltScenePanel(bpy.types.Panel):
    """ Panel for Re-Volt settings in the Scene Properties tab """
    bl_label = "Re-Volt Settings"
    bl_idname = "PROPERTIES_PT_revolt_settings"
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "scene"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # Access the properties via the 'revolt' pointer defined in __init__
        if hasattr(scene, "revolt"):
            props = scene.revolt

            # Group 1: Import Settings
            box = layout.box()
            box.label(text="Import Settings", icon='IMPORT')
            box.prop(props, "face_edit_mode")
            box.prop(props, "prm_check_parameters")

            # Group 2: Texture Animation
            box = layout.box()
            box.label(text="Texture Animation", icon='TEXTURE')
            box.prop(props, "texture_animations")
            box.prop(props, "ta_max_slots")

        else:
            layout.label(text="Re-Volt properties not initialized", icon='ERROR')
