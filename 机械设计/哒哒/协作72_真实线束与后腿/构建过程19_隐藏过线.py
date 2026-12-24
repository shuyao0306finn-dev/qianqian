import bpy,bmesh,json
assert bpy.data.filepath.endswith('协作72_真实线束与后腿\\Crab72_Harness.blend')
tray=bpy.data.objects['03_Upper_Deck_Tray_Printable']
def stats(o):
 bm=bmesh.new();bm.from_mesh(o.data);v=abs(bm.calc_volume());bad=sum(not e.is_manifold for e in bm.edges);deg=sum(f.calc_area()<1e-9 for f in bm.faces);bm.free();return {'volume_mm3':v,'nonmanifold_edges':bad,'degenerate_faces':deg}
before=stats(tray)
for x in [-36,36]:
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,41,54.75));cut=bpy.context.object;cut.name='CUT72_TrayRearHiddenPass_'+str(x);cut.dimensions=(9,8,8)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 bevel=cut.modifiers.new('RoundedRouteCorners','BEVEL');bevel.width=1.5;bevel.segments=3;bpy.ops.object.modifier_apply(modifier=bevel.name)
 bpy.ops.object.select_all(action='DESELECT');tray.hide_set(False);tray.select_set(True);bpy.context.view_layer.objects.active=tray
 mod=tray.modifiers.new('HiddenPowerPass','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut;bpy.ops.object.modifier_apply(modifier=mod.name)
 cut.hide_set(True);cut.hide_render=True
bm=bmesh.new();bm.from_mesh(tray.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00002);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(tray.data);bm.free()
after=stats(tray)
tray['72_hidden_routes']='Two rear9x8mm rounded cutouts atX+-36/Y41; source-backed OD2.9 main wires, not thermal/strain relief proof'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
bpy.ops.wm.save_as_mainfile(filepath=r'D:\ProjectFiles\Documents\ChatGPT\小螃蟹之旅\机械设计\哒哒\协作72_真实线束与后腿\过程19_托盘隐蔽过线口.blend',copy=True,check_existing=False)
print(json.dumps({'before':before,'after':after,'removed_mm3':before['volume_mm3']-after['volume_mm3']}))
