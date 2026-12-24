from pathlib import Path
src=Path('P1160.py').read_text(encoding='utf-8-sig').replace('P1160','P1196').replace('P1124_1047_1','P1195_1047_1')
exec(src.replace('exec(src)',"""src=src[:src.index("for n,xs")]+'''for n,xs in [('updated',np.load('P1195_1047_1.npz')['X'][:313])]:
'''+src[src.index(' for k,x'):]
exec(src)"""))
