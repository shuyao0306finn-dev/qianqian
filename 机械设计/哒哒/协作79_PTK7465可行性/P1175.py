from pathlib import Path
exec(Path('P1152.py').read_text(encoding='utf-8-sig').replace('P1152','P1175').replace("'P20_PTK_'+str(i)","'P20_PTK_'+str(i),'TestPin_'+str(i),'A82_Tie'+str(i),'A82_Center'+str(i)").replace("range(146)","range(165)"))
exec(Path('P1165.py').read_text(encoding='utf-8-sig').replace('P1165','P1175').replace("'P20_PTK_2_BODY'","'P20_PTK_2_BODY','TestPin_2'"))

