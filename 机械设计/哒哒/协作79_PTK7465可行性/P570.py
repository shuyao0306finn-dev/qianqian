from pathlib import Path
for n in ['P561','P568','P569']:exec(Path(n+'.py').read_text(encoding='utf-8-sig'),dict(__file__=__file__))
