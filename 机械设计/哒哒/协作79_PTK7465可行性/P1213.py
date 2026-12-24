from pathlib import Path
exec(Path('P1113.py').read_text(encoding='utf-8-sig').split('X=np.load')[0])
for o in hs+ks+[body]:o.animation_data_clear()
d=np.load('P1197_1047_4.npz')
s.render.resolution_x=900;s.render.resolution_y=600;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for k in [136,882]:
 x=d['X'][k]
 for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6])
 v=Vector(x[3:6]);body.rotation_quaternion=Quaternion(v.normalized(),v.length);body.location=x[:3]
 bpy.context.view_layer.update()
 s.render.filepath=bpy.path.abspath('//P1213_'+str(k)+'.png');bpy.ops.render.render(write_still=True)

