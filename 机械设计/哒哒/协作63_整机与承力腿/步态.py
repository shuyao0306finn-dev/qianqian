"""Bounded, slow candidate paths. All angles are mechanical coordinates."""
import json
from math import cos, hypot, radians, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from 机构 import (LEGS,HIP,YAW,CANDIDATES,body_rotation,foot_world,contact_local,
                 leg_pose,neutral_feet,HIP_TRAVEL,KNEE_TRAVEL,BODY_SKIN_HIGH_Z)

OUT=Path(__file__).resolve().parent
BODY_LO=np.array([-35,-35,-7,-5,-5,-5.])
BODY_HI=np.array([35,35,1,5,5,5.])
LOW=np.r_[BODY_LO,np.tile([HIP_TRAVEL[0],KNEE_TRAVEL[0]],4)]
HIGH=np.r_[BODY_HI,np.tile([HIP_TRAVEL[1],KNEE_TRAVEL[1]],4)]
FORWARD=np.array([0.,-1.])
FRACTIONS=(.25,.5,.75,1.)
IDX={leg:6+2*i for i,leg in enumerate(LEGS)}


def joints(state,leg):
    i=IDX[leg]
    return state[i:i+2]


def feet(spec,state):
    rot=body_rotation(state[:6])
    result={}
    for leg in LEGS:
        _,_,foot,_,shin=leg_pose(spec,leg,*joints(state,leg))
        result[leg]=rot@foot+state[:3],rot@shin
    return result


def support_point(spec, center, shin):
    return center+shin@contact_local(shin,spec["pad_diameter_mm"])


def outline_height(state):
    # A conservative section envelope. Exact transformed STEP is checked separately.
    rz=body_rotation(state[:6])[2]
    rows=((60,78,63),(74,76,63),(81,73,61),(86.4,66,55),
          (89.6,50,43),(91.4,30,28))
    return state[2]+max(rz[2]*z+rz[1]*4+hypot(rz[0]*x,rz[1]*y) for z,x,y in rows)


def support_samples(spec, previous, state, stance):
    prior,now=feet(spec,previous),feet(spec,state)
    for leg in stance:
        center,rot=now[leg]
        old,rot_old=prior[leg]
        sample = contact_local((rot + rot_old)/2,spec["pad_diameter_mm"])
        stick_displacement=center-old+(rot-rot_old)@sample
        height=support_point(spec,center,rot)[2]
        yield leg,stick_displacement[:2],height


def phase_row(spec, phase, previous, state, stance, airborne=None):
    geometry=feet(spec,state)
    points={n:support_point(spec,*geometry[n]) for n in LEGS}
    slips={n:float(np.linalg.norm(xy)) for n,xy,_ in support_samples(spec,previous,state,stance)}
    return {"phase":phase,"body_XYZ_RPY":state[:6].tolist(),
            "angles_deg":{leg:joints(state,leg).tolist() for leg in LEGS},
            "stance":list(stance),"swing":airborne,
            "feet_contact_XYZ":{n:p.tolist() for n,p in points.items()},
            "stance_slip_residual_mm":slips,
            "stance_height_residual_mm":max(abs(points[leg][2]) for leg in stance),
            "envelope_high_Z_mm":outline_height(state)}


def balance(spec, state, stance, target_xy, swing=None, target_joints=None):
    old=state.copy()
    prev=feet(spec,old)
    free=[0,1,2,3,4,5]+[IDX[leg]+k for leg in stance for k in range(2)]
    locked=old.copy()
    if swing is not None:
        locked[IDX[swing]:IDX[swing]+2]=target_joints

    def at(vars):
        s=locked.copy()
        s[free]=vars
        return s

    def residual(vars):
        s=at(vars)
        current=feet(spec,s)
        res=list(2*(s[:2]-target_xy))
        res.extend([.12*s[2],.12*s[3],.12*s[4],.14*s[5],
                    60*max(0,outline_height(s)-91.8)])
        res.extend(.015*(s[6:]-old[6:]))
        for leg in stance:
            center,rot=current[leg]
            pos,r=prev[leg]
            slope=(rot+r)/2
            p=contact_local(slope,spec["pad_diameter_mm"])
            dx=center-pos+(rot-r)@p
            res.extend(40*dx[:2])
            res.append(65*support_point(spec,center,rot)[2])
        return np.array(res)

    fit=least_squares(residual,old[free],bounds=(LOW[free],HIGH[free]),
                      max_nfev=76,ftol=2e-7,xtol=2e-7)
    return at(fit.x)


def solve_landing(spec, state, leg, desire_y):
    """Two constraints for two DOF; cross-track error remains as a reported result."""
    def residual(q):
        return (support_point(spec,*foot_world(spec,leg,state[:6],q))[[1,2]]-
                [desire_y,0.])
    opt=least_squares(residual,joints(state,leg),
                      bounds=([HIP_TRAVEL[0],KNEE_TRAVEL[0]],[HIP_TRAVEL[1],KNEE_TRAVEL[1]]),
                      max_nfev=55,ftol=1e-9,xtol=1e-9)
    return opt.x, float(np.linalg.norm(residual(opt.x)))


def triangle_against(spec,state,swing):
    before=feet(spec,state)
    triangle=np.array([support_point(spec,*before[leg])[:2] for leg in LEGS if leg!=swing])
    edge=np.roll(triangle,-1,axis=0)-triangle
    signed=np.sum(triangle[:,0]*np.roll(triangle[:,1],-1)-triangle[:,1]*np.roll(triangle[:,0],-1))
    normals=np.c_[-edge[:,1],edge[:,0]]/np.linalg.norm(edge,axis=1)[:,None]
    if signed<0:
        normals*=-1
    return normals,triangle


def transfer(spec,state,swing,desired_mm,label,opposite):
    start=state.copy()
    records=[]
    for fraction in FRACTIONS:
        trial=balance(spec,state,LEGS,start[:2]+fraction*desired_mm*opposite)
        records.append(phase_row(spec,label,state,trial,LEGS))
        state=trial
    return state,records


def move_single(spec, current, limb, walking):
    initial=current.copy()
    normals,triangle=triangle_against(spec,current,limb)
    proxy_cg=np.asarray(current[:2])+[0.,2.]
    diagonal=normals[np.argmin(np.einsum("ij,ij->i",normals,proxy_cg-triangle))]
    toward_center=-HIP[limb][:2]/np.linalg.norm(HIP[limb][:2])
    # Keeping one transfer rule for the two geometric candidates makes the
    # comparison reproducible. A larger diagonal attempt improved a free
    # wave, but reduced the margin later in the cyclic walking sequence.
    direction=toward_center if walking else diagonal
    state,rows=transfer(spec,current,limb,8.6,"transfer",direction)
    stance=[leg for leg in LEGS if leg!=limb]
    lock=state[:2].copy()
    q0=joints(state,limb).copy()
    initial_pad=support_point(spec,*foot_world(spec,limb,state[:6],q0))
    if walking:
        q1,landing_solver_error=solve_landing(spec,state,limb,initial_pad[1]-3.)
        # A small longitudinal swing, two pitch-change segments and one landing solve.
        pitch_lift=min(q0[1],q1[1])-17
        key=[("lift",[q0[0],pitch_lift]),("forward_swing",[q1[0],pitch_lift]),
             ("land",q1)]
    else:
        sign=1 if limb=="FR" else -1
        pitch_lift=q0[1]-17
        key=[("lift",[q0[0],pitch_lift]),
             ("wave_out",[q0[0]+sign*4,pitch_lift-3]),
             ("wave_back",[q0[0]-sign*4,pitch_lift]),
             ("land",q0)]
        landing_solver_error=0.
    for label,goal in key:
        self_start=joints(state,limb).copy()
        for fraction in FRACTIONS:
            moving=self_start+fraction*(np.array(goal)-self_start)
            moving=np.clip(moving,[HIP_TRAVEL[0],KNEE_TRAVEL[0]],[HIP_TRAVEL[1],KNEE_TRAVEL[1]])
            if label=="land":
                # Solve again in the actual body pose, because the support solve can shift the shell.
                desired_y=initial_pad[1]-3 if walking else initial_pad[1]
                landed,landing_solver_error=solve_landing(spec,state,limb,desired_y)
                moving=self_start+fraction*(landed-self_start)
            trial=balance(spec,state,stance,lock,limb,moving)
            rows.append(phase_row(spec,label,state,trial,stance,limb))
            state=trial
    landed_point=support_point(spec,*foot_world(spec,limb,state[:6],joints(state,limb)))
    landing=phase_row(spec,"four_contact",state,state,LEGS)
    rows.append(landing)
    recovery=initial[:2]+(1.2*FORWARD if walking else 0)
    start=state[:2].copy()
    for fraction in FRACTIONS:
        trial=balance(spec,state,LEGS,start+fraction*(recovery-start))
        rows.append(phase_row(spec,"recover",state,trial,LEGS))
        state=trial
    return state,rows,{"lifted_leg":limb,"landing_solver_error_mm":landing_solver_error,
                      "foot_change_XYZ_mm":(landed_point-initial_pad).tolist(),
                      "body_change_XYZ_mm":(state[:3]-initial[:3]).tolist()}


def show(spec,name):
    state=np.zeros(14)
    four=phase_row(spec,"standing",state,state,LEGS)
    steps=[]
    for limb in ("FR","RL","FL","RR"):
        state,rows,info=move_single(spec,state,limb,True)
        steps.append({"summary":info,"frames":rows})
    waves={}
    for limb in ("FL","FR"):
        _,rows,info=move_single(spec,np.zeros(14),limb,False)
        waves[limb]={"summary":info,"frames":rows}
    output={"neutral":four,"crawl":steps,"wave":waves,"candidate":spec,
            "end_body_XYZ_RPY":state[:6].tolist(),
            "method":"All support constraints enforced in coupled 6-body/8-joint bounds. "
                     "Rocker point derives from solid circular flat and spherical profile; incremental no-slip residual "
                     "uses the material point on the intermediate sole. This is not an exact continuous rolling proof."}
    (OUT/f"运动轨迹_{name}.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(name,"end body",state[:3],flush=True)


if __name__=="__main__":
    for name,spec in CANDIDATES.items():
        show(spec,name)
