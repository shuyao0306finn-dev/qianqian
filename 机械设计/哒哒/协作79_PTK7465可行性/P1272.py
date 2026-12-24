from P1234 import *
old=np.average(cg[:-4],0,nom[:-4])
for k,c in [('W7',[-18.125,-6.5,78.375]),('W8',[24.5,4.75,77.5])]:
 cg[next(i for i,o in enumerate(rows) if o['name']==k)]=c
cg[-4:]=[[2,-7,81],[-10,-16,69],[20,0,72],[2,-7,81]]
lo[-4]=12;hi[-4]=14;nom[-4]=13
Path('P1272mass.json').write_text(json.dumps([old.tolist(),np.average(cg,0,nom).tolist(),lo.sum(),nom.sum(),hi.sum(),lo[-4:].sum(),hi[-4:].sum()]))
out={}
exec(fn.replace('(3,6)','(6,)').replace('P1126.json','P1272.json').replace("('now','optional')","('optional',)"))
for args in list(motions())[:2]+list(test()):evaluate(*args)
