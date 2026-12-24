from P1194 import *
exec(Path('P1194.py').read_text(encoding='utf-8-sig').split('if __name__')[0].replace('.048*band(65,93,105,130)','.072*band(72,95,103,124)').replace('band(225,252,278,306)','band(235,255,278,306)').replace('.04*band(187,220,245,264)','.021*band(198,218,235,250)').replace('1+.45','1+.18*band(204,222,239,252)+.45'))
r={}
for tag in ['1047_1','1047_3','1046_0','1046_1','1046_2','1046_3','1046_4','1047_0','1047_2','1047_4']:
 z,d=runone(tag,(.09,.22,.162));r[tag]=z
 np.savez_compressed('P1195_'+tag+'.npz',**d)
 Path('P1195.json').write_text(json.dumps(r))
