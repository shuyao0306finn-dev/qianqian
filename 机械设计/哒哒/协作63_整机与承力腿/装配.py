"""Mechanical assemblies. Source-controlled dimensions are in millimetres."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from math import cos, radians, sin, sqrt
import json
from pathlib import Path

import cadquery as cq
import numpy as np
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box

from 机构 import CANDIDATES,HIP,LEGS,YAW,KNEE_Z,ROCKER_RADIUS

OUT=Path(__file__).resolve().parent
PARENT=OUT.parent/"协作62_方案A重整"
SOURCE=PARENT/"方案A_上橙下黑四足_审核装配.step"
ORANGE=(.96,.42,.075)
BLACK=(.10,.11,.13)
GRAY=(.28,.31,.34)
WHITE=(.60,.61,.62)
GREEN=(.12,.47,.34)
POWER=(.77,.43,.20)
WIRE=(.55,.19,.20)
BLUE=(.35,.53,.75)
MG_SOURCE="MG90S样机01归档实测+途格斯商品图；轴位置、鼓包、线根与安装槽为区间中的建模值"
SPLINE="保留舵机原配舵盘和中心螺钉；花键、坐深、轴向螺纹与附配螺钉实际尺寸待插合"
POWER_SOURCE="协作49、36、52、牛牛协作32及已购事实；安装预留按机内走线路径"
FIT="舵机安装候选；开口中心按商品图27.5mm候选，样机耳跨32.39mm仅确定外廓"
PLA=(.65,1.24)


def box(lo,hi):
    return cq.Workplane("XY").box(*(b-a for a,b in zip(lo,hi)),
                                 centered=(False,False,False)).translate(lo).val()


def centered(x,y,z,w,d,h):
    return box((x-w/2,y-d/2,z),(x+w/2,y+d/2,z+h))


def cylinder(pos,direction,radius,length):
    return cq.Solid.makeCylinder(radius,length,cq.Vector(*pos),cq.Vector(*direction))


def line_seg(a,b,r):
    a,b=cq.Vector(*a),cq.Vector(*b)
    d=b-a
    return cq.Solid.makeCylinder(r,d.Length,a,d.normalized())


def cable(points,radius):
    # Multi-solid centreline parts keep editing simple. The slack/cable reserve is separate.
    return cq.Compound.makeCompound(
        [line_seg(start,end,radius) for start,end in zip(points,points[1:])]
        +[cq.Solid.makeSphere(radius,cq.Vector(*point),angleDegrees1=-90,angleDegrees2=90)
          for point in points[1:-1]])


def bounds(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s.wrapped,b,False,False)
    return b.Get()


def overlap(a,b):
    aa,bb=bounds(a),bounds(b)
    if any(min(aa[i+3],bb[i+3])<=max(aa[i],bb[i])+1e-6 for i in range(3)):
        return 0.
    return abs(a.intersect(b).Volume())


def cut_core(solid,cutter):
    remainder=solid.cut(cutter).clean()
    return max(remainder.Solids(),key=lambda s:s.Volume())


def text_hash(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return {n.name:n.shapes[0].located(n.loc) for n in cq.Assembly.importStep(str(path)).children}


@dataclass
class Part:
    shape: cq.Shape
    color: tuple
    source: str
    fixing: str
    mass: tuple
    group: str="body"
    service: bool=False


def plastic(shape,color,fixing,group="body",source="协作63参数化Brep",density=PLA):
    return Part(shape,color,source,fixing,tuple(shape.Volume()*value*.001 for value in density),group)


def item(shape,color,source,fixing,mass,group="body"):
    return Part(shape,color,source,fixing,mass,group)


def service(shape,source,fixing):
    return Part(shape,BLUE,source,fixing,(0.,0.),"service",True)


def exported(path,parts):
    model=cq.Assembly(name=path.stem)
    for name,part in parts.items():
        assert part.shape.isValid() and part.shape.Solids(),name
        model.add(part.shape,name=name,color=cq.Color(*part.color))
    model.export(str(path))
    result=read(path)
    assert set(result)==set(parts)
    for name,shape in result.items():
        assert shape.isValid() and shape.Solids(),name
        assert abs(shape.Volume()-parts[name].shape.Volume())<max(.03,.002*abs(shape.Volume())),name
    return {"components":len(result),"sha256":text_hash(path)}


def servo_geometry():
    offset=-5.6
    center_z=-14.45
    c=offset
    base=centered(0,c,-31.75,12.27,22.72,25.0)
    # The lower case dimensions are measured. The gear cap radii and shaft projection are conservative models.
    cap=cylinder((0,0,-7),(0,0,1),5.65,4.65)
    body=base.fuse(cap).clean()
    lug=centered(0,c,center_z,11.6,32.39,2.63)
    lug=lug.cut(centered(0,c,center_z-.1,14,22.62,2.83)).clean()
    for sign in (-1,1):
        lug=lug.cut(cylinder((0,c+sign*13.75,center_z-.1),(0,0,1),1.15,3))
        y=c+sign*15.6
        lug=lug.cut(centered(0,y,center_z-.1,2.25,4.1,3))
    shaft=cylinder((0,0,-3.0),(0,0,1),2.5,3).cut(
          cylinder((0,0,-2.1),(0,0,1),.75,2.2))
    base_r=box((-4.8,-4.1,-1.1),(5.2,4.1,2.0))
    tongue=box((3.9,-2.85,-1.1),(16.45,2.85,2.0))
    horn=base_r.fuse(tongue).fuse(cylinder((0,0,-3.15),(0,0,1),5.08,5.15)).cut(
        cylinder((0,0,-3.3),(0,0,1),2.54,3.3)).cut(
        cylinder((0,0,.0),(0,0,1),1.1,2.2)).clean()
    center_screw=cylinder((0,0,-2.0),(0,0,1),.68,4.3).fuse(
        cylinder((0,0,2.3),(0,0,1),2,1.3)).clean()
    tray=centered(0,c,center_z-3.8,20.5,39.3,3.8)
    tray=tray.cut(centered(0,c,center_z-4,12.67,23.12,4.2))
    screw_parts=[]
    for sign in (-1,1):
        y=c+sign*13.75
        tray=tray.cut(centered(0,y,center_z-4,2.25,3.25,4.2))
        stem=cylinder((0,y,center_z-3.2),(0,0,1),.96,5.9)
        head=cylinder((0,y,center_z+2.7),(0,0,1),2.35,1.25)
        screw_parts.append(stem.fuse(head))
    root=cable([(2,c-10.7,-26.8),(2,c-16,-26.8),(4,c-20,-24.0)],1.35)
    servo={
        "01_housing":item(body,BLACK,MG_SOURCE,"G02穿槽，外壳不靠压紧固定",(12.1,14.8)),
        "02_split_ears":item(lug,BLACK,MG_SOURCE,"实测2.63厚，螺钉轴向锁止，耳槽内端未实测",(.35,.85)),
        "03_output_shaft":item(shaft,WHITE,MG_SOURCE,"输出轴样机定位未测，假设长向偏置5.6±1.5、窄向0±0.5",(.28,.70)),
        "04_G02_mount":plastic(tray,GRAY,"两独立耳承力面，槽23.12×12.67；圆槽位置取27.5名义候选"),
        "05_supplied_horn":item(horn,GRAY,SPLINE,"通过共用平座、臂侧防转贴合和原配中心螺钉传力",(.32,.94)),
        "06_supplied_center_screw":item(center_screw,WHITE,SPLINE,"可由外侧工具直达；名义头径与长度为占位",(.08,.28)),
        "07_mount_fasteners_pair":item(cq.Compound.makeCompound(screw_parts),WHITE,FIT,
            "随附安装螺钉候选两件，已有实物与夹持长度待确认",(.18,.68)),
        "08_servo_exit":item(root,WIRE,MG_SOURCE,"已保留线根方向候选与固定、插合空间",(.03,.12)),
    }
    return servo


def xz_extrusion(points,half_width):
    path=cq.Workplane("XZ",origin=(0,-half_width,0)).polyline(points).close().val()
    return cq.Solid.extrudeLinear(path,[],cq.Vector(0,2*half_width,0))


def base_lathe_pad(diameter, x):
    radius=diameter/2
    center=sqrt(ROCKER_RADIUS**2-radius**2)
    crown=cq.Solid.makeSphere(ROCKER_RADIUS,cq.Vector(x,0,center),
                             angleDegrees1=-90,angleDegrees2=90)
    return crown.intersect(box((x-29,-29,0),(x+29,29,4.0))).clean()


def moved(part, shape, group):
    return Part(shape,part.color,part.source,part.fixing,part.mass,group,part.service)


def build_leg(spec,leg,armors):
    sgn=1 if leg in ("FR","RL") else -1
    h=tuple(HIP[leg])
    length=spec["thigh_plan_mm"]
    distal=spec["foot_outward_mm"]
    dz=KNEE_Z-h[2]
    yaw=YAW[leg]
    off=sgn*6.1
    servo=servo_geometry()
    def fixed_knee(shape):
        return shape.rotate((0,0,0),(1,0,0),-sgn*90).translate((length,0,dz))
    points=[(-6,2.1),(11,2.1),(length-4,dz+2.2),(length+2,dz+2.2),
            (length+3,dz+11.3),(length-1,dz+13.3),(10,9.6),(-6,7.1)]
    upper=xz_extrusion(points,5.6)
    top_screw=cylinder((0,0,1.5),(0,0,1),2.55,12)
    hip_cradle=box((-6.4,-5.6,1.95),(17,5.6,7.1)).cut(top_screw)
    antirotation=box((3.6,-2.95,1.5),(16.7,2.95,4.05))
    upper=upper.fuse(hip_cradle).cut(antirotation).cut(top_screw).clean()
    # Distal mounting web reaches the candidate knee servo's ear seat at tangential -14.45 mm.
    join=box((length-6.5,min(0.,-sgn*14.45),dz+3),
             (length+3.3,max(0.,-sgn*14.45),dz+10))
    cheek=box((length-11.4,min(0.,-sgn*18.15),dz+5.5),
              (length-7.05,max(0.,-sgn*18.15),dz+13.5))
    upper=upper.fuse(join).fuse(cheek).clean()
    knee_case=fixed_knee(servo["01_housing"].shape)
    upper=upper.cut(knee_case).cut(knee_case.translate((-.4,0,.25))).cut(
        knee_case.translate((.4,0,-.25))).cut(fixed_knee(servo["02_split_ears"].shape)).clean()
    upper=cut_core(upper,fixed_knee(servo["04_G02_mount"].shape))

    # Shank lies just beyond the horn on the output side. Two lengthwise ribs
    # meet the rocker pad through a broad heel, not through the decorative shell.
    raw_shin=xz_extrusion([(distal-7,3.2),(distal+8,3.2),(distal+6,10),
                            (7,31),(5.5,44),(5.5,56),(-6,56),(-8,47),(-4,32),
                            (distal-7,7)],5.0)
    shin=raw_shin.translate((0,off,0))
    horn_cradle=box((0,off-4.8,44.3),(17.5,off+4.8,51.5))
    shin=shin.fuse(horn_cradle).clean()
    ankle=base_lathe_pad(spec["pad_diameter_mm"],distal)
    access=cylinder((0,-15,47.8),(0,1,0),2.5,30)
    inside_y=sorted((-.2,sgn*2.18))
    pocket=box((3.65,inside_y[0],44.8),(16.68,inside_y[1],50.8))
    shin=shin.cut(access).cut(pocket).clean()
    horn_fit=servo["05_supplied_horn"].shape.rotate((0,0,0),(1,0,0),-sgn*90).translate((0,0,KNEE_Z))
    for dx,dy,dz_slack in ((0,0,0),(.17,0,0),(-.17,0,0),(0,0,.17),(0,0,-.17),(0,sgn*.22,0)):
        shin=shin.cut(horn_fit.translate((dx,dy,dz_slack)))
    shin=shin.clean()
    armor_name="claw" if leg[0]=="F" else "standard"
    skin=armors[armor_name]
    # The old cladding is the aesthetic source only; the carrier and rocker locate it here.
    if sgn<0:
        skin=skin.mirror("XZ")
    skin=skin.translate((distal-9,off,3.6))
    skin=cut_core(skin,shin).cut(ankle)
    skin=max(skin.Solids(),key=lambda shell:shell.Volume())
    result={}

    def local_to_world(p):
        return p.rotate((0,0,0),(0,0,1),yaw).translate(h)

    def part_put(key,part,shape,group):
        result[leg+"_"+key]=moved(part,local_to_world(shape),group)

    for post,part in servo.items():
        hip_angle=0 if leg[0]=="F" else 180
        static=post.startswith(("01","02","03","04","07","08"))
        transform=part.shape.rotate((0,0,0),(0,0,1),hip_angle if static else 0)
        part_put("HIP_"+post,part,transform,"body" if static else leg+"_yaw")
        hinge=fixed_knee(part.shape)
        part_put("KNEE_"+post,part,hinge,leg+"_pitch" if post.startswith(("05","06")) else leg+"_yaw")

    part_put("femur_load_beam",plastic(upper,GRAY,"连续上腿承力肋、髋舵盘槽、膝耳座承托；孔位待实物"),
             upper,leg+"_yaw")
    part_put("shin_load_beam",plastic(shin,GRAY,"共接口承力芯，原配舵盘臂进防转槽，中心螺钉通道"), 
             shin.translate((length,0,-h[2])),leg+"_pitch")
    part_put("heel_rocker",plastic(ankle,BLACK,"隐藏宽底，平面与侧向球冠过渡，足芯机械限位候选",density=(.85,1.24)),
             ankle.translate((length,0,-h[2])),leg+"_pitch")
    part_put("claw_armor" if leg[0]=="F" else "standard_armor",
             plastic(skin,ORANGE,"空心外甲贴合承力芯，候选两处固定面，打印后局部试扣；甲不作单独承载",density=(1.05,1.24)),
             skin.translate((length,0,-h[2])),leg+"_pitch")
    return result


def service_and_body():
    old=read(SOURCE)
    parts={
        "B01_upper_orange":plastic(old["upper_orange"],ORANGE,"Z44分件，机内搭接与晚定卡扣候选"),
        "B02_belly_black":plastic(old["belly_black"],BLACK,"包覆框架；四根出入口、底部声孔、设备维护口"),
        "E01_OLED17009":item(old["OLED17009"],BLACK,"17009真实厂家Brep、P2/P3R","58mm两座，玻璃不承力",(8.,14.)),
    }
    # Frame cross-bars bypass the battery. Two robust top rails carry shoes, rather than removing a large sector from the old tray.
    frame=centered(0,2.5,36.6,100,75,5).cut(centered(0,3,36,76,61,8))
    for y in (-9,16):
        frame=frame.fuse(centered(0,y,35,84,6,5))
    for x in (-43,43):
        for y in (-21,21):
            frame=frame.fuse(centered(x,y,39.1,14,17,17))
    shell_body=parts["B01_upper_orange"].shape
    shell_belly=parts["B02_belly_black"].shape
    frame=frame.cut(shell_body).cut(shell_belly).cut(centered(0,-26,33,24,21,10)).clean()
    frame=max(frame.Solids(),key=lambda shape:shape.Volume())
    parts["B03_internal_frame"]=plastic(frame,GRAY,"宽梁5mm绕开电池；从耳座垂肋至底部梁；板固定未实证")
    rails=[centered(x,3,60.3,7.5,61,2.8) for x in (-39,39)]
    rails.extend([centered(0,y,60.3,85.5,6,2.8) for y in (-25,31)])
    for y in (-18,25.8):
        rails.append(centered(0,y,60.3,85.5,5.5,2.8))
    tray=rails[0].fuse(*rails[1:]).clean()
    tray=tray.cut(centered(15,34,59.9,22.4,14.4,6)).clean()
    assert len(tray.Solids())==1
    parts["B04_removable_tray"]=plastic(tray,GRAY,"两纵梁+四桥梁；两侧均可抓取，拆上壳后整体抬走")
    battery=centered(0,4,40,67,37,22)
    forks=cq.Compound.makeCompound([centered(x,4,37,8,37,3) for x in (-21,21)])
    parts["B05_battery_forks"]=plastic(forks,GRAY,"底梁承接、电池宽面支撑，尾端应力释放，高边不压芯")
    strap=cq.Compound.makeCompound([centered(x,4,62,6,39,.65) for x in (-20,20)])
    parts["B06_battery_band_allowance"]=item(strap,BLACK,"已有库存/材料需提提确认",
                          "候选复用原绑带或现有料打印卡扣；紧固件可用性未确认",(.8,3.))
    parts["E02_battery_2S"]=item(battery,POWER,"亚博当前已购，67×37×22mm及约115g为归档标称",
                                   "双叉托住宽面，开盖取电池到机外充电",(105.,125.))
    s2=centered(0,-18,63.1,34.4,26.4,1.7)
    s3=centered(0,26.3,63.1,63.1,28,1.7)
    parts.update({
        "E03_S2_PCB":item(s2,GREEN,"沿现有S2安装包络+照片，精确板外廓未到","边夹支撑，板孔未冻结",(3.,6.)),
        "E04_S2_headers_components":item(cq.Compound.makeCompound([
            centered(-12,-18,64.8,3,20,7.8),centered(12,-18,64.8,3,20,7.8),
            centered(0,-7.7,64.8,9,7,3.8),centered(0,-23,64.8,11,10,3)]),WHITE,
            "归档S2板照、8针7线与USB/按键；方向暂定","随板带焊排与USB，开盖向上接近",(2.,5.)),
        "E05_S3_PCB":item(s3,GREEN,"亚博S3/N16R8官方标称包络及既有归档装配","承托台四角，保留麦克风开口方向",(11.,20.)),
        "E06_S3_connector_and_module":item(cq.Compound.makeCompound([
            centered(0,27,64.8,22,15,5.3),centered(-24,29,64.8,10,15,12),
            centered(23,36.5,64.8,15,5,4.5),centered(23,16.4,64.8,12,6,5.3)]),WHITE,
            "归档S3板照片与右COM/H4标识，接头外廓区间","保留双端USB和随附H4，开盖检查",(5.,11.)),
        "E07_speaker":item(centered(0,-27.1,39.4,35,25,6.2),BLACK,"原配标称35×25×6.2及既有H4实播",
                          "两侧固定边不压振膜，朝九个底孔",(6.,13.)),
        "E08_NKK_switch_body":item(centered(-24,47.3,46.5,24.6,17,15),BLACK,POWER_SOURCE,
                          "25×15.4名义孔卡接；含背部壳，不将开孔当本体", (6.,12.)),
        "E09_NKK_terminal_sleeves":item(cq.Compound.makeCompound([
            centered(-24+dx,36.9,49.4+z,3.2,7,2.1) for dx in (-5,5) for z in (0,5)]),
            BLACK,"协作52原厂密封JWMW图，端片位置与热缩暂定","端片绝缘，尾线松开后可拔开关",(.25,1.5)),
        "E10_fuse_holder":item(centered(15,34,41.5,45,22.5,18.5),BLACK,"XF-C506-53厂家归档，机械外廓45×22.5×18.5",
                              "靠近T端固定，翻盖检修正面",(5.,12.)),
        "E11_MINI297_fuse_in_holder":item(centered(15,34,49,10.9,4.1,9),POWER,"已购MINI，候选插入位置，余片机外",
                              "保险片包在座模型内部，标准查换片通道",(1.,3.)),
        "E12_AM1015_mated_battery_half":item(centered(-32,27.5,45,14,8,7),POWER,POWER_SOURCE,
                         "电池原端位置待物证，端接成品机侧和电池侧各一",(1.,3.8)),
        "E13_AM1015_mated_robot_half":item(centered(-18,27.5,45,14,8,7),POWER,POWER_SOURCE,
                         "机器侧实配端，插拔方向暂定X，另一端保留机外",(1.,3.8)),
        "E14_battery_DC_tail_socket":item(centered(-27,34.7,42,12,6,7),BLACK,POWER_SOURCE,
                          "成品DC尾端不用作机内充电；取出后可接原充电器",(.8,3.)),
        "E15_distribution_piece":item(centered(0,4,63.1,18,12,5.5),GREEN,
                      "沿牛牛49端接流向，按所需分电局部的候选包络","固定与隔离来自已有材料/尺寸待复核",(1.8,6.)),
    })

    for name,x in (("motor",-34),("logic",34)):
        y=-5.8
        parts[f"E16_DFR0753_{name}"]=item(cq.Compound.makeCompound([
            centered(x,y,63.1,25,20,1.5),centered(x,y,64.6,20,15,6.2)]),GREEN,
            "DFR0753厂页型号，归档同板号渠道25×20×7.7mm对版候选",
            "绝缘托鞋，散热/端接与模块本体分列",(5.,9.))
    # Brackets constrain the PCB edges geometrically. Shell engagement and available fasteners remain fit questions.
    shoe_shapes=[centered(x,y,62.6,5,8,4.7) for x,y in [
        (-19,-17),(19,-17),(-34,27),(34,27),(-49,-6),(-19,-6),(19,-6),(49,-6)]]
    parts["B07_electronics_edge_shoes"]=plastic(cq.Compound.makeCompound(shoe_shapes),GRAY,
                                               "边缘承托、导向与可拆卡扣候选")
    screen_hardware=cq.Compound.makeCompound([old[name] for name in old if name.startswith("19_")]) if any(
        name.startswith("19_") for name in old) else cq.Compound.makeCompound([
            cylinder((x,-39.3,49.64827),(0,1,0),1.,4.0).fuse(
              cylinder((x,-35.4,49.64827),(0,1,0),1.8,1.4)) for x in (-29.02242,28.97762)])
    parts["B08_OLED_M2x4_pair"]=item(screen_hardware,WHITE,"已购M2×4及P2原座","从板背固定，孔攻牙待验",(.15,.45))
    parts["B09_cover_and_tray_posts"]=plastic(cq.Compound.makeCompound([
        cylinder((x,y,40),(0,0,1),2.9,h).cut(cylinder((x,y,43),(0,0,1),1.12,h-2.8))
        for x,y,h in [(-44,-17,20),(44,-17,20),(-43,22,20),(43,22,20)]]),GRAY,
        "四隔柱托住可拆架，候选螺丝/卡扣轴向留空；库存与拉拔需核")
    parts["B10_cover_locator_tabs"]=plastic(cq.Compound.makeCompound([
        centered(x,y,42.4,9,4.6,4.2) for x,y in [(-45,29),(45,29),(-42,-25),(42,-25)]]),BLACK,
        "盖在环腰定位，导向搭接，卡合量待实物")
    for i in range(7):
        z=55.3+i*2.45
        plug=centered(32.7,-33.6,z-1.1,7,2.9,2.2)
        parts[f"W01_H7_plug_{i+1}"]=item(plug,BLACK,"现有七只母头，尺寸为待实配工程区间","沿−X套入，PCB孔定位",(.08,.22))
        parts[f"W02_H7_wire_{i+1}"]=item(cable([
            (36,-33.6,z),(40,-31,z),(37,-26,z),(17,-24,67+i*.45),(8,-19,69+i*.30)],.46),WIRE,
            "原有七线，整束转弯半径和端接方向待核","保留拆屏直拔动作；保持原线序",(.12,.45))
    routes=[
       ("W03_battery_T_lead",[(-28,16,46),(-28,22,47),(-39,24,48),(-39,27.5,48)],1.45),
       ("W04_battery_DC_lead",[(-27,17,44),(-34,24,45),(-34,31,45),(-31,34.7,45)],1.),
       ("W05_T_to_fuse",[(-11,27.5,48),(0,27,47),(15,29,48)],1.43),
       ("W06_fuse_to_NKK",[(21,29,51),(22,43,52),(-6,45,54),(-24,39,54)],1.18),
       ("W07_NKK_to_distribution",[(-24,40,51),(-29,32,54),(-21,12,57),(-9,8,61),(0,4,65)],1.14),
       ("W08_distribution_to_DFR_M",[(0,4,65),(-14,9,65),(-23,1,66),(-33,-6,66)],1.05),
       ("W09_distribution_to_DFR_L",[(1,4,66),(14,9,65),(23,2,65),(34,-6,66)],1.05),
       ("W10_logic_spur_S2_S3",[(33,-6,67),(22,-1,67),(8,2,65),(0,14,66),(0,23,66)],.78),
       ("W11_speaker_H4",[(7,-27,44),(16,-23,51),(21,-14,63),(25,8,66),(23,16,66)],.75),
       ("W12_signal_UART_route",[(9,-10,68),(5,0,69),(9,17,68),(17,24,67)],.58),
    ]
    for name,pts,r in routes:
        parts[name]=item(cable(pts,r),WIRE,POWER_SOURCE,"机械布线中心径，插头/余长和最小弯曲实物复核",(.45,3.4))

    services={
        "S01_H7_straight_unplug":service(box((32,-36,53.8),(49,-29.7,72.3)), "P3R与七线照片","已插母头沿+X直拔"),
        "S02_S2_USB_and_buttons":service(centered(0,-7.9,67,19,16,14),"S2原板照片+线材包络","掀上壳后操作"),
        "S03_S3_right_USB":service(centered(24,38,65,16,17,13),"归档右COM接口","开盖后操作"),
        "S04_microphone_and_air":service(centered(19,30,67,14,12,13),"原配板麦克风、不得覆孔","同牛牛核声路"),
        "S05_battery_vertical_lift":service(centered(0,4,40,67,37,53),"协作62/63","断电去上壳、托盘与电池接头后直上31mm"),
        "S06_switch_finger_access":service(centered(-24,63,45,34,14,20),"归档面板名义，戴手套未验","手指从背面拨开关"),
        "S07_fuse_extract":service(centered(15,34,60,22,14,22),"协作36保险座图","开盖向上拔片"),
        "S08_speaker_air":service(centered(0,-26,32,23,21,7.4),"九声孔","下沉音腔，保留振膜/隔腔"),
    }
    for name,x in (("motor",-34),("logic",34)):
        services[f"S09_DFR0753_{name}_heat_and_termination"]=service(
            centered(x,-5.8,62.8,30,38,17),"牛牛49服务区","端接和自然对流预留，非本体")
    for fixed_name in ("B05_battery_forks","B09_cover_and_tray_posts","E07_speaker","E10_fuse_holder",
                       "E12_AM1015_mated_battery_half"):
        frame=frame.cut(parts[fixed_name].shape).clean()
    parts["B03_internal_frame"]=plastic(max(frame.Solids(),key=lambda p:p.Volume()),GRAY,
                                         "独立耳座落座面，沿侧梁、尾桥和前后横梁传力")
    return parts,services


def compile_model(spec):
    body,services=service_and_body()
    armors={name:read(PARENT/f"{'前钳' if name=='claw' else '标准'}_共接口小腿.step")[name+"_shell"]
            for name in ("claw","standard")}
    result=dict(body)
    for leg in LEGS:
        new=build_leg(spec,leg,armors)
        result.update(new)
        h=HIP[leg]
        sign=1 if leg[1]=="R" else -1
        y=h[1]
        points=[(h[0],y,43),(sign*50,y,43),(sign*46,y*.63,49),(sign*30,y*.35,56),
                (sign*25,1,65)]
        result[leg+"_servo_main_bundle"]=item(cable(points,1.65),WIRE,MG_SOURCE,
             "髋膝两路预弯；分电机内余长和随动另验",(1.0,4.3))
        services[leg+"_root_wire_slack"]=service(centered(sign*51,y*.86,37,8,11,15),
                    "候选活动区","线根压弯及维护拔插预留")
        services[leg+"_KNEE_center_tool"]=service(cylinder(
            tuple(h+np.array([spec["thigh_plan_mm"]*cos(radians(YAW[leg])),
                              spec["thigh_plan_mm"]*sin(radians(YAW[leg])),
                              KNEE_Z-h[2]])),(-sin(radians(YAW[leg])),cos(radians(YAW[leg])),0),3.,23.),
                              "候选原配中心螺钉","无刷机/硬件动作")
    # Two radiused side ports per side. Use a shared contour tool across the shell parting line.
    for leg in LEGS:
        side=1 if leg[1]=="R" else -1
        front=1 if leg[0]=="R" else -1
        plane=cq.Plane(origin=(41*side,25.4*front,56),xDir=(0,1,0),normal=(side,0,0))
        cutter=cq.Workplane(plane).sketch().rect(43,46).vertices().fillet(6).finalize().extrude(54).val()
        for shell,c in (("B01_upper_orange",ORANGE),("B02_belly_black",BLACK)):
            previous=result[shell]
            trimmed=previous.shape.cut(cutter).clean()
            assert len(trimmed.Solids())==1,(leg,shell)
            result[shell]=plastic(trimmed,c,previous.fixing,source="协作62外皮，更新63四口避让")
    # Relieve only measured static intrusions from the G02 bracket and servo body.
    for shell in ("B01_upper_orange","B02_belly_black"):
        current=result[shell]
        trimmed=current.shape
        for leg in LEGS:
            for suffix in ("_HIP_01_housing","_HIP_04_G02_mount"):
                candidate=result[leg+suffix].shape
                if overlap(trimmed,candidate)<.01:
                    continue
                intrusion=trimmed.intersect(candidate)
                b=bounds(intrusion)
                local_relief=box(tuple(v-.52 for v in b[:3]),tuple(v+.52 for v in b[3:]))
                trimmed=trimmed.cut(local_relief).clean()
        assert len(trimmed.Solids())==1,shell
        result[shell]=plastic(trimmed,current.color,current.fixing,source=current.source)
    return result,services


def ledger(parts,services, spec):
    result={}
    for name,part in {**parts,**services}.items():
        s=part.shape
        count=2 if "fasteners_pair" in name or name=="B08_OLED_M2x4_pair" else 1
        result[name]={"count":count,"source_confidence":part.source,"installation_and_service":part.fixing,
                      "motion_group":part.group,"virtual_service_volume":part.service,
                      "mass_bounds_g":part.mass,"center_XYZ_mm":s.Center().toTuple(),
                      "bounds_mm":list(bounds(s)), "solid_mm3":s.Volume(),
                      "reference_axes": "X右 Y后 Z上；±脚轴按机构.py"}
    return {"dimensions":spec,"parts":result,"reference_62_sha256":text_hash(SOURCE)}


def report_geometry(parts,services):
    shell={key:value.shape for key,value in parts.items() if key.startswith(("B01_","B02_"))}
    contact=[]
    for a,pa in shell.items():
        for b,entry in parts.items():
            if b in shell:
                continue
            if (v:=overlap(pa,entry.shape))>.01:
                contact.append([a,b,round(v,4)])
    internal=[(key,p.shape) for key,p in parts.items() if key.startswith(("E","B03","B04","B05","B09"))]
    inside=[]
    for (a,pa),(b,pb) in combinations(internal,2):
        if (v:=overlap(pa,pb))>.01:
            inside.append([a,b,round(v,4)])
    battery_service=services["S05_battery_vertical_lift"].shape
    battery_overlap={}
    for n in ("B02_belly_black","B03_internal_frame","B04_removable_tray","E10_fuse_holder"):
        battery_overlap[n]=round(overlap(battery_service,parts[n].shape),5)
    return {"maximum_standing_Z_mm":max(bounds(p.shape)[5] for p in parts.values()),
            "shell_contacts_mm3":sorted(contact,key=lambda row:-row[-1]),
            "body_internal_contacts_mm3":sorted(inside,key=lambda row:-row[-1]),
            "battery_path_contacts_mm3":battery_overlap}


def main():
    import sys
    selected=sys.argv[1] if len(sys.argv)>1 else "compact"
    inventories={}
    for name,spec in CANDIDATES.items():
        parts,services=compile_model(spec)
        inventories[name]=ledger(parts,services,spec)
        (OUT/f"零件台账_{name}.json").write_text(
            json.dumps(inventories[name],ensure_ascii=False,indent=2),encoding="utf-8")
        print("Ledger",name,len(parts),flush=True)
        if name!=selected:
            continue
        report=report_geometry(parts,services)
        report["selected_for_CAD"]=name
        (OUT/"装配回读与静态碰撞.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print("Fit checks finished",flush=True)
        report["files"]={}
        containers={
            "方案A全零件_审核装配.step":parts,
            "内部布局与维修区.step":{**{n:p for n,p in parts.items() if n[:2] not in LEGS},**services},
            "前钳承力全腿.step":{n:p for n,p in parts.items() if n.startswith("FR_")},
            "后足承力全腿.step":{n:p for n,p in parts.items() if n.startswith("RR_")},
        }
        for filename,contents in containers.items():
            report["files"][filename]=exported(OUT/filename,contents)
            print("STEP read back",filename,len(contents),flush=True)
        (OUT/"装配回读与静态碰撞.json").write_text(
           json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
