from pathlib import Path
s=Path("P542.py").read_text(encoding="utf-8-sig").replace('P542','P595').replace("['536','537_0.0001']","['536']").replace("  o=bpy.data.objects[n];","  if n=='P340_Arc':continue\n  o=bpy.data.objects[n];").replace('[0,.00005,.0002]','[.999,.995,.99,.985,.98,.975,.97,.96,.94,.92,.90]')
s=s[:s.index('   c=b.copy()')]+"""   mod=o.modifiers.new('trial','DECIMATE');mod.ratio=tol;mod.use_collapse_triangulate=True
   dg=bpy.context.evaluated_depsgraph_get();c=bmesh.new();c.from_mesh(o.evaluated_get(dg).data);o.modifiers.remove(mod)
"""+s[s.index('   v=measure(c)'):]
exec(s)
