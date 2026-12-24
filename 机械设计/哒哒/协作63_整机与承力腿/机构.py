"""Scheme-A mechanism coordinates and shapes shared by the CAD and analysis."""
from math import cos, radians, sin, sqrt

import numpy as np
from scipy.spatial.transform import Rotation

LEGS = ("FL", "FR", "RR", "RL")
HIP = {leg: np.array([55.5 if leg[1]=="R" else -55.5,
                       -22.5 if leg[0]=="F" else 22.5, 69.5]) for leg in LEGS}
YAW = {"FR":-39., "FL":-141., "RR":39., "RL":141.}
KNEE_Z = 47.8
HIP_TRAVEL = (-20.,20.)
KNEE_TRAVEL = (-28.,18.)
CANDIDATES = {
    "compact": {"thigh_plan_mm":35., "foot_outward_mm":14., "pad_diameter_mm":14.},
    "splayed": {"thigh_plan_mm":41., "foot_outward_mm":19., "pad_diameter_mm":18.},
}
ROCKER_RADIUS = 27.
BODY_SKIN_HIGH_Z = 91.4
BODY_BELLY_LOW_Z = 30.7
TOP_PLANE_LIMIT_Z = 91.99


def rot_y(angle):
    a = radians(angle)
    c,s=cos(a),sin(a)
    return np.array(((c,0,s),(0,1,0),(-s,0,c)))


def rot_z(angle):
    a = radians(angle)
    c,s=cos(a),sin(a)
    return np.array(((c,-s,0),(s,c,0),(0,0,1)))


def body_rotation(pose):
    return Rotation.from_euler("xyz",pose[3:],degrees=True).as_matrix()


def leg_pose(spec, leg, yaw, pitch):
    hip=HIP[leg]
    thigh=rot_z(YAW[leg]+yaw)
    knee=hip+thigh@np.array([spec["thigh_plan_mm"],0.,KNEE_Z-hip[2]])
    shin=thigh@rot_y(pitch)
    foot=knee+shin@np.array([spec["foot_outward_mm"],0.,-KNEE_Z])
    return hip,knee,foot,thigh,shin


def contact_local(shin, pad_diameter):
    """Lowest material point of a round-crowned pad with a flat end face."""
    down=shin[2]
    s=sqrt(down[0]**2+down[1]**2)
    if s<1e-9:
        return np.zeros(3)
    r=pad_diameter/2
    center=sqrt(ROCKER_RADIUS**2-r*r)
    spherical=np.array([0,0,center])-ROCKER_RADIUS*down
    if spherical[2]>=0:
        return spherical
    return np.array([-r*down[0]/s,-r*down[1]/s,0.])


def foot_world(spec, leg, body, joint):
    rot=body_rotation(body)
    _,_,foot,_,shin=leg_pose(spec,leg,*joint)
    return rot@foot+body[:3],rot@shin


def neutral_feet(spec):
    return {leg:leg_pose(spec,leg,0,0)[2] for leg in LEGS}
