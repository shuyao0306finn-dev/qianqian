from pathlib import Path
exec(Path("P442.py").read_text(encoding="utf-8-sig").split('cache=')[0])
a=D['P340_Arc'];b=D['P20_PTK_1_BODY'];pairs=tree(a).overlap(tree(b))
pts=[a.matrix_world@a.data.vertices[j].co for i,_ in pairs for j in a.data.polygons[i].vertices]
out=dict(count=len(pairs),bounds=[(min(x),max(x))for x in zip(*pts)])
mod=a.modifiers.new('volume','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=b
dg=bpy.context.evaluated_depsgraph_get();m=bmesh.new();m.from_mesh(a.evaluated_get(dg).data)
out.update(volume=m.calc_volume(),bounds2=[(min(x),max(x)) for x in zip(*[a.matrix_world@v.co for v in m.verts])],edges=sum(not e.is_manifold for e in m.edges))
Path('P852_'+Path(bpy.data.filepath).name[:4]+'.json').write_text(json.dumps(out))
