"""
Name:    prm_operators.py
Purpose: Import/Export commands

Description:
Contains the Blender Operators that trigger the import/export for PRM
"""

import bpy
import os

from io_revolt.prm.prm_in import import_file
from io_revolt.prm.prm_out import export_file


class ImportPRM(bpy.types.Operator):
    """ Import a Re-Volt .prm mesh """
    bl_idname = "revolt.import_prm"
    bl_label = "Import Re-Volt .prm"
    bl_options = {'REGISTER', 'UNDO'}

    # File browser properties
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.prm;*.m", options={'HIDDEN'})

    def execute(self, context):
        # 1. Get the scene
        scene = context.scene

        # 2. Call the service layer
        try:
            print(f"Starting import: {self.filepath}")
            result = import_file(self.filepath, scene)

            if result:
                self.report({'INFO'}, f"Successfully imported: {os.path.basename(self.filepath)}")
            else:
                self.report({'ERROR'}, "Import failed. Check console.")
                return {'CANCELLED'}
        except Exception as e:
            self.report({'ERROR'}, f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}

        return {'FINISHED'}

    def invoke(self, context, event):
        # This opens the file browser window
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class ExportPRM(bpy.types.Operator):
    """ Export a Re-Volt .prm mesh """
    bl_idname = "revolt.export_prm"
    bl_label = "Export Re-Volt .prm"
    bl_options = {'REGISTER', 'UNDO'}

    # File browser properties
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filter_glob: bpy.props.StringProperty(default="*.prm;*.m", options={'HIDDEN'})

    def execute(self, context):
        # 1. Get the scene
        scene = context.scene

        # 2. Call the service layer
        try:
            print(f"Starting export: {self.filepath}")
            result = export_file(self.filepath)

            if result:
                self.report({'INFO'}, f"Successfully exported: {os.path.basename(self.filepath)}")
            else:
                self.report({'ERROR'}, "Export failed. Check console.")
                return {'CANCELLED'}
        except Exception as exception:
            self.report({'ERROR'}, f"Error: {str(exception)}")
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}

        return {'FINISHED'}

    def invoke(self, context, event):
        # This opens the file browser window
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}
