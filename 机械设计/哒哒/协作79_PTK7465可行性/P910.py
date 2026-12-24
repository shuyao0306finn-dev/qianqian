from pathlib import Path
def run(n,m):
 t=Path('P%d.py'%n).read_text(encoding='utf-8-sig').replace('P%d.json'%n,'P%d.json'%m).replace('P895all.json','P910all.json')
 exec(t,dict(__file__=__file__))
run(898,911)
run(901,912)
run(895,910)
