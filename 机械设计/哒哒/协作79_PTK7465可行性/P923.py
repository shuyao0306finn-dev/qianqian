from pathlib import Path
exec(Path('P899.py').read_text(encoding='utf-8-sig').split('def cast')[0].replace("for k in ['P278_ServiceTray'","for k in [o.name for o in obs if o.name.startswith(('F71_Fuse','F71_DFR','C71_DFR','E10','E05','F71_T'))]+['P278_ServiceTray'").replace('P899geo','P923geo'))
