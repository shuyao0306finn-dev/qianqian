import bpy
from pathlib import Path
from mathutils import Vector
folder=Path(__file__).resolve().parent;scene=bpy.context.scene;scene.frame_set(1)
# Hide superseded connection prototypes in this inspection view only.
for o in bpy.data.objects:
 if o.name.startswith(('P20_KneeUpper_','P20_KneeLower_')):o.hide_render=True
for i in [0,1]:
 o=bpy.data.objects[f'P20_PTK_{i}_BODY'];m=bpy.data.materials.new(f'P44_InspectionRed_{i}');m.diffuse_color=(.8,.04,.02,1);o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(m)
for n in ['S71_UpperShell_InternalSeat_CandidateA','01_LowerBelly_Black']:bpy.data.objects[n].hide_render=True
bpy.ops.object.camera_add(location=(170,-210,190));cam=bpy.context.object;cam.rotation_euler=(Vector((0,-10,40))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=245;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='MATERIAL';scene.display.shading.light='STUDIO';scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.filepath=str(folder/'P44_前膝电机局部过程_非承力通过.png');bpy.ops.render.render(write_still=True)
# Do not overwrite source CAD with inspection visibility/color changes.
