from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
folder=Path(__file__).resolve().parent
d=json.loads((folder/'P02_图纸与条件挥钳筛查.json').read_text(encoding='utf8'))
s=json.loads((folder/'数量与条件静载结果.json').read_text(encoding='utf8'))
plt.rcParams['font.family']=FontProperties(fname='C:/Windows/Fonts/msyh.ttc').get_name();plt.rcParams['axes.unicode_minus']=False
fig,axs=plt.subplots(1,2,figsize=(11.5,5.2));r=d['legs'][0]
a=[p[0]for p in r['lift_samples_deg_allmesh_contact_mm']];allz=[p[1]for p in r['lift_samples_deg_allmesh_contact_mm']];footz=[p[2]for p in r['lift_samples_deg_allmesh_contact_mm']]
axs[0].plot(a,footz,label='原接地面的最低点',color='#dd8833',lw=2);axs[0].plot(a,allz,label='整个钳体的最低点',color='#4b728c',lw=2);axs[0].axhline(20,color='#888',ls='--');axs[0].axvline(abs(r['required_knee_design_deg']),color='#888',ls=':');axs[0].set(title='旧条件轴：20mm的测量位置很关键',xlabel='膝转角绝对值 / °（设计参数，非PWM）',ylabel='离地高度 / mm');axs[0].legend(fontsize=9);axs[0].grid(alpha=.2)
p4=json.loads((folder/'P04_修形高度与拓扑.json').read_text(encoding='utf8'))
axs[0].scatter([abs(r['required_knee_design_deg'])],[p4['held_all_claw_minimum_z_mm']],color='#b94343',s=40,zorder=5,label='P04钳根候选：目标姿态10.34mm');axs[0].axhline(10,color='#b94343',ls=':',alpha=.5);axs[0].legend(fontsize=8,loc='upper left')
labels=['四膝：只替质量','八只：只替质量','四膝：加接口预算','八只：加接口预算']
for i,(row,label) in enumerate(zip(s['quantity_scenarios'],labels)):
 lo,hi=row['mass_range_g'];axs[1].plot([lo,hi],[i,i],lw=6,color='#7496a6',alpha=.6);axs[1].scatter(row['nominal_g'],i,color='#c47c34',s=40);axs[1].text(row['nominal_g']+8,i+.13,f'{row["nominal_g"]:.1f}g',fontsize=9)
axs[1].set(yticks=range(4),yticklabels=labels,xlim=(390,850),xlabel='整机估计质量 / g',title='用旧整机台账比较数量，未计入已减重');axs[1].invert_yaxis();axs[1].grid(axis='x',alpha=.2)
fig.suptitle('PTK7465普通版：有候选依据，尚未满足全部整机要求',fontsize=15)
fig.text(.045,.04,'价格：4只239.40元，8只478.80元，仅用户截图单价算术；无采购许可。\n图中轴与足位仍为旧条件模型，质量不是新PTK全装配实称；持续输出、后足移重、真实盘/髋/侧支承和电源均未通过。',fontsize=9)
fig.subplots_adjust(left=.07,right=.98,bottom=.24,top=.82,wspace=.6);fig.savefig(folder/'PTK79_高度与数量筛查.png',dpi=160)
