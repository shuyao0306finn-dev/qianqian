from pathlib import Path
s=Path('P571.py').read_text(encoding='utf-8-sig')
s=s.replace('P571','P572').replace("exec(s)",'''s=s.replace("P571","P572").replace("[.0002,.0005,.001,.002,.005,.01,.02,.05]","[.0002,.0005,.001,.002,.005,.01,.02,.05]")
s=s.replace("   for vert,pos in initial.items():","""   for step in range(3):
    moves={}
    for v,pos in initial.items():
     delta=sum(((e.other_vert(v).co-v.co).normalized() for e in v.link_edges),Vector())
     moves[v]=delta.normalized()*min(.0005,tol*.2)
    for v,move in moves.items():v.co+=move
   for vert,pos in initial.items():""").replace("  o=bpy.data.objects[n];","  if n=='P340_Arc':continue"+chr(10)+"  o=bpy.data.objects[n];")
exec(s)''')
exec(s)
