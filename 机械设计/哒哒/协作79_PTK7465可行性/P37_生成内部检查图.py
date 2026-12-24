import bpy
from pathlib import Path
from mathutils import Vector
folder=Path(__file__).resolve().parent;scene=bpy.context.scene;scene.frame_set(1)
for n in ['S71_UpperShell_InternalSeat_CandidateA','01_LowerBelly_Black']:
 bpy.data.objects[n].hide_render=True
for i in range(4):
 o=bpy.data.objects[f'P20_PTK_{i}_BODY'];m=bpy.data.materials.new(f'P37_InspectionRed_{i}');m.diffuse_color=(.8,.06,.02,1);o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(m)
bpy.ops.object.camera_add(location=(180,220,240));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,42))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=245;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='MATERIAL';scene.render.resolution_x=1200;scene.render.resolution_y=950;scene.render.resolution_percentage=100;scene.render.filepath=str(folder/'P37_内部布置检查图_未通过.png');bpy.ops.render.render(write_still=True)
# Inspection visibility/color only; do not overwrite the assembly file.
