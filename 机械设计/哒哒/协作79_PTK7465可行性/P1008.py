import bpy
s=bpy.context.scene;d=bpy.data
v=[o for o in s.objects if o.visible_get()]
print('types',len(v),[(o.name,o.type)for o in v if o.type!='MESH'][:22])
print('extras',[o.name for o in v if o.constraints or o.modifiers or (o.parent and o.parent not in v)])
print('cam',s.camera.name,s.camera.parent,s.camera.visible_get())
print('other',[(o.name,len(o.animation_data.action.fcurves))for o in v if o.animation_data and o.animation_data.action][:15])
print('frames',s.frame_start,s.frame_end,s.render.fps,len(d.objects),len(d.meshes))
