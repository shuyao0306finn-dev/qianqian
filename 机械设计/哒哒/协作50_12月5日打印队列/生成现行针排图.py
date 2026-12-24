from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent
image = Image.new('RGB', (1620, 955), '#f1f5fa')
canvas = ImageDraw.Draw(image)
ink, muted = '#162238', '#465974'
blue, teal, gray = '#1267b1', '#087e6c', '#dce4ee'

def label(x, y, value, size=25, color=ink, bold=False, anchor=None):
    file = 'msyhbd.ttc' if bold else 'msyh.ttc'
    font = ImageFont.truetype(f'C:/Windows/Fonts/{file}', size=size)
    canvas.text((x, y), value, font=font, fill=color, anchor=anchor)

def panel(x, width, title):
    canvas.rounded_rectangle((x, 120, x+width, 862), radius=20, fill='white', outline='#d8e1ec', width=2)
    label(x+24, 146, title, 30, bold=True)

def arrow(x, start, end, color):
    canvas.line((x,start,x,end), fill=color, width=4)
    direction = 1 if end > start else -1
    canvas.polygon([(x,end),(x-8,end-14*direction),(x+8,end-14*direction)],fill=color)

label(36, 27, 'S2 Mini V1.0.0  ·  F16 八针七线', 40, bold=True)
label(38, 82, '协作43/47实物接口  ·  两面都以 USB-C 朝下、天线在上为基准', 22, muted)
panel(35, 475, '丝印背面 · 认孔和插线')
panel(529, 475, '元件面 · 焊点与按键')
panel(1023, 562, '侧剖 · 排针与母头')

right = {2:'GPIO2',3:'GPIO4',4:'GPIO6',6:'GPIO10',7:'GPIO13',8:'14 空闲'}
outer_power = {8:'3V3'}
left = {7:'GND'}
for start, back in [(35, True),(529, False)]:
    x1, x2 = start+130, start+345
    canvas.rounded_rectangle((x1,260,x2,720), radius=24, fill='#e9dff5', outline='#8c71a7', width=3)
    canvas.rectangle((x1+25,277,x2-25,319),fill='#d3b77a')
    label((x1+x2)//2, 297, '天线',20,anchor='mm')
    for x in [x1+28,x2-28]:canvas.ellipse((x-9,284,x+9,302),fill='white',outline='#9b84ad',width=2)
    for offset,key in [(155,'outerL'),(189,'innerL'),(286,'innerR'),(320,'outerR')]:
        x = start+offset
        for row in range(1, 9):
            y = 355+(row-1)*39
            if key == 'innerL': pins, pin_color = (left,teal) if back else (right,blue)
            elif key == 'innerR': pins, pin_color = (right,blue) if back else (left,teal)
            elif key == ('outerR' if back else 'outerL'): pins, pin_color = outer_power,'#a95414'
            else: pins, pin_color = {},gray
            if pins is right and row == 8: pin_color = '#737780'
            canvas.ellipse((x-9,y-9,x+9,y+9),fill=pin_color if row in pins else '#fff',outline=pin_color if row in pins else '#a29ab4',width=3)
            if row in pins and not (pins is right and row == 8):
                on_left = key.endswith('L')
                ex = x1-8 if on_left else x2+8
                canvas.line([(x,y-10),(x,y-14),(ex,y-14),(ex,y)],fill=pin_color,width=2)
                row_label = ('J4-7 ' if pins is left else 'J2-8 ' if pins is outer_power else f'J5-{row} ') + pins[row]
                label(ex-4 if on_left else ex+4, y, row_label, 17, pin_color, True, 'rm' if on_left else 'lm')
    label((x1+x2)//2, 341, '1', 17, muted, anchor='mm')
    label((x1+x2)//2, 641, '8', 17, muted, anchor='mm')
    canvas.rounded_rectangle((x1+62,664,x2-62,727),radius=7,fill='#3d4d63')
    label((x1+x2)//2, 693, 'USB-C', 19, 'white', True, 'mm')
    if not back:
        for x, key in [(x1-6,'RST'),(x2+6,'0')]:
            canvas.rounded_rectangle((x-10,669,x+10,689),radius=3,fill=teal)
            label(x-14 if x==x1-6 else x+14, 678,key,21,teal,True,'rm' if x==x1-6 else 'lm')
        label((x1+x2)//2, 754, '按键从板边向内按', 21, muted, anchor='mm')
        label((x1+x2)//2, 799, '元件面左内 J5　右内 J4', 22, bold=True, anchor='mm')
    else:
        label((x1+x2)//2, 754, '丝印可读 S2 Mini V1.0.0', 20, muted, anchor='mm')
        label((x1+x2)//2, 799, '背面左内 J4　右内 J5', 22, bold=True, anchor='mm')

label(1052,222,'短端在元件面露出，焊点在这侧',23,bold=True)
label(1052,266,'短端由丝印背面向元件面进孔',22,blue)
arrow(1193,342,303,blue)
canvas.rectangle((1090,372,1509,395),fill='#ad8bc4')
label(1494,383,'PCB',18,'white',bold=True,anchor='rm')
canvas.rectangle((1185,344,1201,527),fill='#bb841a')
canvas.polygon([(1174,371),(1185,353),(1201,353),(1212,371)],fill='#d8aa50')
canvas.rounded_rectangle((1162,395,1225,424),radius=4,fill='#263747')
label(1240,410,'塑料定位条贴丝印背面',21,muted,anchor='lm')
label(1240,472,'长端伸向背面',23,blue,True,'lm')
canvas.rounded_rectangle((1164,569,1222,648),radius=5,fill='#7ccbbb',outline='#087e6c',width=2)
canvas.rectangle((1187,570,1199,618),fill='white')
arrow(1143,567,523,teal)
canvas.line((1193,649,1193,671,1277,705),fill=teal,width=6)
label(1240,593,'母头沿针轴插拔',22,teal,True,'lm')
label(1240,633,'握塑壳，出线后再弯',20,muted,anchor='lm')
label(1053,757,'背面两排都要预留插头净空',23,bold=True)
label(1053,797,'板面、母头和插拔行程均为示意',20,muted)
label(38,894,'蓝  J5 现用五信号   绿  J4-7 GND   橙  J2-8 3V3   灰实心  J5-8 GPIO14 已焊空闲',23,muted)
image.save(out / 'F16八针七线机械图.png')




