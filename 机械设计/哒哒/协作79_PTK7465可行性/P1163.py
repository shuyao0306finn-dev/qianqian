from pathlib import Path
src=Path('P1130.py').read_text(encoding='utf-8-sig').replace('P1130','P1163').replace("np.cumsum(d['dt'])","np.cumsum(d['dt']/np.load('P1149_3.npz')['speed'])").replace('807+i','547+i').replace('2187','1927').replace('分段移重与双侧挥钳','落装与分段调速自验')
exec(src)
print(frames[-1],frames[759])

