from pathlib import Path
exec(Path('P1263.py').read_text(encoding='utf-8-sig').split('out=[]')[0].replace('>65','>55'))
zones[4,:3]=[-19,11,78];zones[5]=[14,11,78,30,16,6]
def hit(c,d):return [k for k in check(c,np.array(d)) if not k.startswith('P1275_UBEC')]
for t in [[8,-10.5,69.8,5.6,5,12.2],[8,-3.1,69.8,5.6,1.9,12.2],[2,-7,76.6,29,17,1.6],[2,-7,76.7,25,16,1.5],[-9,-7,81,3,19.4,9],[12,-7,81,3,19.4,9],[6,-14.8,70,4,2,12]]:
 print(t,hit(t[:3],t[3:]))
