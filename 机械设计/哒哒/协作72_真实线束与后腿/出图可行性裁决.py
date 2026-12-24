from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from scipy.spatial import ConvexHull

folder=Path(__file__).resolve().parent
source=json.loads((folder/'可行性裁决_模型输入.json').read_text(encoding='utf8'))
solved=json.loads((folder/'可行性裁决_接触反力与力矩.json').read_text(encoding='utf8'))
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
plt.rcParams['font.family']=font.get_name()
plt.rcParams['axes.unicode_minus']=False
fig,axes=plt.subplots(2,2,figsize=(12,9.3))
ids=['four_stand','front_plus_knee_10','rear_release_06a_RearLeg_Right_Teardrop_Orange']
titles=['四足静止：有静态支撑解','单前钳抬起10°：有静态支撑解','原位抬单后足：名义静态无解']
for ax,key,title in zip(axes.flat,ids,titles):
    case=next(c for c in source['cases'] if c['id']==key)
    result=next(c for c in solved['cases'] if c['id']==key)
    points=np.array([p[:2] for f in case['support'] for p in source['patches'][f]])
    hull=ConvexHull(points);boundary=points[hull.vertices]
    ax.fill(boundary[:,0],boundary[:,1],color='#d9e7f1',alpha=.8,label='剩余足底支撑区')
    for f,patch in source['patches'].items():
        pp=np.array(patch)
        ax.fill(pp[:,0],pp[:,1],color='#ed933b' if f in case['support'] else '#ddd',edgecolor='#444')
    cg=np.array(case['cg_nominal_mm'][:2]);ax.scatter(*cg,color='#b92332',s=40,zorder=4,label='名义重心投影')
    margin=result['support_margin']['nominal_min_margin_mm']
    ax.text(.03,.04,f'名义最小支撑裕量：{margin:.2f} mm',transform=ax.transAxes,fontsize=10)
    ax.set_title(title,fontsize=12)
    ax.set(xlim=(-122,122),ylim=(-100,75),xlabel='X / mm',ylabel='Y / mm（前方为负）')
    ax.set_aspect('equal');ax.grid(alpha=.2)
axes.flat[0].legend(loc='upper right',fontsize=8)
ax=axes.flat[3]
support='05c_FrontClaw_Mirrored_Planted'
r=next(c for c in solved['cases'] if c['id']=='front_plus_knee_10')
nom=r['nominal']['knee_torque_Nm'][support]
low=abs(nom['signed_max']);high=abs(nom['signed_min'])
ax.barh([1], [high-low], left=[low],height=.25,color='#ed933b')
ax.scatter([.11420267056],[0],color='#b92332',s=55)
ax.axvline(source['halfstall_screen_Nm'],color='#3b6790',ls='--',label='暂定余量目标 0.0883')
ax.axvline(source['reference_stall_Nm'],color='#777',ls=':',label='原厂参考堵转 0.1765')
ax.set(yticks=[0,1],yticklabels=['估重/位置区间\n可能上限','名义质量\n受力位置范围'],xlim=(0,.19),ylim=(-.55,1.55),xlabel='支撑前膝静态力矩绝对值 / N·m')
ax.text(.004,1.3,f'{low:.4f}–{high:.4f}',fontsize=10)
ax.text(.1142,.14,'0.1142',color='#b92332',fontsize=10)
ax.set_title('舵机预算：条件计算，没有实物通过结论',fontsize=12)
ax.grid(axis='x',alpha=.2);ax.legend(loc='upper right',fontsize=8)
fig.suptitle('现版不通过：先修承力腿与移重，不直接整机打印',fontsize=17,y=.985)
fig.text(.04,.025,'同版模型 2b5897b9…｜质量429–796 g（估算，未称重）｜仅竖向反力与重力；真实八轴、动态及持续输出尚未通过\n堵转值不是持续工作额定；0.0883仅为暂定筛查假设。抬后足图固定机身与其余足位，不能代表预先移重后的步态。',fontsize=10)
fig.subplots_adjust(left=.09,right=.98,top=.93,bottom=.14,hspace=.38,wspace=.30)
fig.savefig(folder/'本轮可行性裁决_支撑与力矩.png',dpi=160)
plt.close(fig)
