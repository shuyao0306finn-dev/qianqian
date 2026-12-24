from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
folder=Path(__file__).resolve().parent
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei'];plt.rcParams['axes.unicode_minus']=False
layout=json.loads((folder/'P05_后足布局与移重结果.json').read_text(encoding='utf8'))['layouts']
wave=json.loads((folder/'P08_完整条件挥钳结果.json').read_text(encoding='utf8'))['poses']
mass=json.loads((folder/'P09_支承增重与工作点.json').read_text(encoding='utf8'))['results']
fig,axs=plt.subplots(3,1,figsize=(12,10),layout='constrained')
fig.suptitle('PTK普通版续修：四只仍是候选，当前整机未通过',fontsize=18,fontweight='bold')
ax=axs[0];angles=[r['rear_hip_zero_offset_abs_deg']for r in layout]
rear=lambda r,key:min(list(r[key].values())[2:])
ax.plot(angles,[rear(r,'nominal_release_margins_mm')for r in layout],'o-',label='起后足：名义裕量')
ax.plot(angles,[rear(r,'interval_worst_release_margins_mm')for r in layout],'s-',label='起后足：质量/位置区间最坏')
ax.axhline(0,color='black',lw=.8);ax.set(xlabel='后足设计零位外转 / °（不是着地转动指令）',ylabel='静态支撑裕量 / mm',title='后足布局改善名义支撑，但未消除不确定性；端姿态移重求解未过')
ax.legend(loc='lower right');ax.grid(alpha=.2)
ax=axs[1];t=[r['time_s']for r in wave]
ax.plot(t,[r['minimum_original_contact_z_mm']for r in wave],label='原接地部位');ax.plot(t,[r['minimum_all_claw_z_mm']for r in wave],label='全钳最低点')
ax.axhline(20,color='#777',ls=':',lw=1);ax.axhline(10,color='#aaa',ls=':',lw=1)
ax.set(xlabel='单周期时间 / s（CAD重复3次；没有热仿真）',ylabel='离地高度 / mm',title='单侧条件轴几何：20mm足面 / 10.34mm整钳；真实连接和受载动作未过')
ax.legend(loc='upper right');ax.grid(alpha=.2)
ax=axs[2]
for i,r in enumerate(mass):
 lo,hi=r['mass_range_g'];nom=r['nominal_g'];ax.errorbar(nom,i,xerr=[[nom-lo],[hi-nom]],fmt='o',capsize=8,lw=3,color=['#db7b29','#5683a3'][i]);ax.text(nom+10,i+.14,f'{nom:.1f}g（{lo:.1f}–{hi:.1f}g）',fontsize=11)
ax.set(yticks=[0,1],yticklabels=['4膝PTK＋4髋MG','8只PTK'],xlabel='设计质量预算 / g（未实现支承的增重敏感性，不是称重）',title='计入支承和接口后：四只约675g；八只仍不解决移重/连接')
ax.set_ylim(-.5,1.6);ax.set_xlim(430,940);ax.grid(axis='x',alpha=.2)
fig.savefig(folder/'P10_续修核对图.png',dpi=150)
