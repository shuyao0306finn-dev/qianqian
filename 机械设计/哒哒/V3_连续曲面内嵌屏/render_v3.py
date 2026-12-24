from pathlib import Path
import sys
import cadquery as cq
h=Path(__file__).parent;sys.path.insert(0,str(h.parents[1]));from render_geometry import render,ORANGE,BLACK
items=[]
for p in h.glob('*.step'):
 if not p.name[:2].isdigit():continue
 n=p.stem;s=cq.importers.importStep(str(p)).val();c=ORANGE if n.startswith(('03','04','05')) else BLACK;items.append((n,s,c))
for v in ['iso','front','side','top']:
 render([(s,c,1) for n,s,c in items if n.startswith(('01','02','03','04','05','07','08'))],h/(v+'.png'),v,focus=(0,0,48),scale=115)
render([(s,c,.12 if n.startswith(('03','04')) else 1) for n,s,c in items],h/'内部布局.png',focus=(0,0,48),scale=115)

