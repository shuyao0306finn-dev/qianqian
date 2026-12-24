import bpy
D=bpy.data.objects
for n in ("P20_BodyPose","P20_Hip_1"):
 o=D[n];print(n,o.rotation_mode,[(c.data_path,c.array_index,len(c.keyframe_points),round(c.keyframe_points[100].co[1],5)) for c in o.animation_data.action.fcurves])
print([s.name for s in bpy.data.scenes])
