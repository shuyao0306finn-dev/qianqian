from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
p=Path(__file__).resolve().parent
d=json.loads((p/'两路线质量与静载敏感性.json').read_text(encoding='utf8'))
plt.rcParams['font.family']=FontProperties(fname='C:/Windows/Fonts/msyh.ttc').get_name();plt.rcParams['axes.unicode_minus']=False
chosen=[d['scenarios'][i] for i in [0,1,3,4]]
labels=['现版基线','A：8MG90S＋空心钳','B1：4膝Savox＋空心钳','B2：4膝Hitec＋空心钳']
fig,axes=plt.subplots(1,2,figsize=(12,5.2))
colors=['#999999','#e89641','#4d7e9b','#6b9b89']
for i,(s,label,color) in enumerate(zip(chosen,labels,colors)):
 lo,hi=s['mass_range_g'];axes[0].plot([lo,hi],[i,i],color=color,lw=7,alpha=.65);axes[0].scatter([s['nominal_g']],[i],color=color,s=60)
 axes[0].text(hi+4,i,f'{s["nominal_g"]:.1f}',va='center',fontsize=9)
 t=max(v['max_abs'] for v in s['cases'][1]['interval']['knee_torque_Nm'].values())
 screen=([1.8,1.8,3.1,3.0][i])*.0980665*.5
 axes[1].barh(i,t,color=color,height=.5);axes[1].plot([screen,screen],[i-.32,i+.32],color='black',lw=2)
 axes[1].text(t+.002,i,f'{t:.4f}',va='center',fontsize=9)
for ax in axes:
 ax.set_yticks(range(4),labels);ax.invert_yaxis();ax.grid(axis='x',alpha=.2)
axes[0].axvline(500,ls='--',color='#a94141');axes[0].set(xlim=(380,880),xlabel='整机质量 / g：横线为估计区间，圆点为名义值',title='仅空心前钳，A仍达不到500g名义目标')
axes[1].set(xlim=(0,.19),xlabel='条件静态力矩 / N·m',title='条形：可能上限；黑线：50%参考堵转假设')
fig.suptitle('协作74｜先比较路线，均未达到整机可打印/承载通过',fontsize=15)
fig.text(.04,.04,'前钳规划：1.2mm外皮＋每只3–5g承力芯，未做内腔CAD/强度验证。B含新增舵机/接口质量，但未验装配。\n仅同一条件轴/足位的重力筛查；4.8V参数不外推5V，黑线不是持续额定。两路线原位抬后足仍无名义静态解。',fontsize=9)
fig.subplots_adjust(left=.20,right=.98,top=.81,bottom=.24,wspace=.70)
fig.savefig(p/'两路线比较.png',dpi=160)
