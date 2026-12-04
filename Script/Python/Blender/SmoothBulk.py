
import bpy
import os
import math

# ==========================================
# CONFIGURATION
# ==========================================

FOLDER = r"C:\Users\JediKnight\Desktop\smooth_to\Game\Buildings\Structures\STRUC_PromethiumPump_01"

SMOOTH_ANGLE = 30.0

# ==========================================
# PROCESSING
# ==========================================

def process_fbx(filepath):
    print(f"\nProcessing: {filepath}")
    # Clear scene
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # Clear unused materials to preserve original FBX material names
    for material in list(bpy.data.materials):
        if material.users == 0:
            bpy.data.materials.remove(material)

    # Import FBX
    bpy.ops.import_scene.fbx(filepath=filepath)
    # Get imported mesh objects
    meshes = [
        obj for obj in bpy.context.scene.objects
        if obj.type == 'MESH'
    ]
    for obj in meshes:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_smooth()
        bpy.ops.object.shade_auto_smooth(
            angle=math.radians(SMOOTH_ANGLE)
        )
        for mod in reversed(obj.modifiers):
            if mod.type == 'NODES' and "Smooth by Angle" in mod.name:
                # Find the socket identifier for "Ignore Sharpness"
                for item in mod.node_group.interface.items_tree:
                    if (
                            item.item_type == 'SOCKET'
                            and item.in_out == 'INPUT'
                            and item.name == "Ignore Sharpness"
                    ):
                        # Blender 5.2+ RNA property syntax
                        getattr(mod.properties.inputs, item.identifier).value = True
                        break
                break
        obj.data.update()
        obj.select_set(False)
    # Select imported objects for export
    bpy.ops.object.select_all(action='SELECT')
    # Export FBX - Unreal-compatible settings
    bpy.ops.export_scene.fbx(
        filepath=filepath,
        use_selection=True,
        # Unreal preset-like settings
        apply_scale_options='FBX_SCALE_NONE',
        axis_forward='-Y',
        axis_up='Z',
        object_types={'MESH', 'ARMATURE', 'EMPTY'},
        use_mesh_modifiers=True,
        mesh_smooth_type='FACE',
        use_tspace=True,
        add_leaf_bones=False,
        bake_anim=False,
        path_mode='AUTO',
    )
    print(f"Exported: {filepath}")


# ==========================================
# BATCH
# ==========================================

fbx_files = [
    os.path.join(FOLDER, filename)
    for filename in os.listdir(FOLDER)
    if filename.lower().endswith('.fbx')
]

print(f"Found {len(fbx_files)} FBX files.")

for filepath in fbx_files:
    try:
        process_fbx(filepath)
    except Exception as e:
        print(f"ERROR processing {filepath}: {e}")

print("\nBatch processing complete!")
