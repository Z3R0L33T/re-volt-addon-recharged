"""
Name:    operators.py
Purpose: Command layer for Re-Volt plugin

Description:
Contains the interface for import/export logic
"""

from io_revolt.prm.prm_operators import ImportPRM, ExportPRM


def menu_func_import(self, context):
    """ Adds the import option to the File > Import menu """
    self.layout.operator(ImportPRM.bl_idname, text="Re-Volt (.prm)")


def menu_func_export(self, context):
    """ Adds the import option to the File > Export menu """
    self.layout.operator(ExportPRM.bl_idname, text="Re-Volt (.prm)")
