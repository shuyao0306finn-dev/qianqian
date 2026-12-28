"""钳钳离线分派回归。只处理合成意图，无音频、串口、网络、执行器或内嵌角度。"""
from dataclasses import dataclass,field
from pathlib import Path
import json
PLAY={'ACT_IDLE_BREATHE':'a6','ACT_COMFORT_NOD':'b1','ACT_CURIOUS_TILT':'a0','ACT_WAVE_RIGHT':'wave_visual','ACT_SHY_TUCK':'a7'}
# Local preview names only. Physical outputs always inhibited.
PLAY.update({'PREVIEW_SIDE_A':'Side A','PREVIEW_SIDE_B':'Side B','PREVIEW_TURN_CW':'Turn CW 1',
             'PREVIEW_TURN_CCW':'Turn CCW 1','PREVIEW_WAVE_A':'Wave A','PREVIEW_WAVE_B':'Wave B','PREVIEW_FORWARD':'Forward'})
STOP='ACT_STOP_HOLD'
@dataclass
class DryRun:
    current:str=''
    stop_id:str=''
    fault:bool=False
    seen:set=field(default_factory=set)
    def handle(self,kind,rid='',ttl=500,authenticated=True):
        if not authenticated:return 'UNTRUSTED'
        if kind in {'OFFLINE','POWER_FAULT'}:
            self.fault=True
            self.current=self.stop_id=''
            return 'CANCEL_AND_LATCH'
        if self.fault:return 'LOCKED'
        if kind==STOP:
            self.current=''
            if rid and rid not in self.seen:
                self.stop_id=rid
                self.seen.add(rid)
            elif not self.stop_id:
                self.fault=True
                return 'CANCEL_AND_LATCH'
            return 'CANCEL_NOW'
        if ttl<=0 or not rid:return 'INVALID'
        if kind=='STOP_DONE':
            if self.stop_id!=rid:return 'STALE'
            self.stop_id=''
            return 'STOP_CONFIRMED'
        if kind=='ACK':return 'NO_COMPLETION'
        if kind=='DONE':
            if self.current!=rid:return 'STALE'
            self.current=''
            return 'FINISHED'
        if kind=='ACT_NONE':return 'NO_NEW_MOTION'
        if rid in self.seen:return 'DUPLICATE'
        self.seen.add(rid)
        if self.stop_id:return 'WAIT_STOP'
        if self.current:return 'BUSY'
        if kind not in PLAY:return 'UNREGISTERED_OR_HELD'
        self.current=rid
        return 'PREVIEW_'+PLAY[kind]
def run():
    trace=[]
    def step(event,expected):
        result=sim.handle(*event)
        assert result==expected,(event,expected,result)
        trace.append(dict(event=event,result=result,active=sim.current,waiting=sim.stop_id,physical_output='ACT_NONE'))
    sim=DryRun()
    for i,k in enumerate(PLAY):
        rid=f't{i}'
        step((k,rid),'PREVIEW_'+PLAY[k])
        step((k,rid),'DUPLICATE')
        step(('ACT_NONE','n'),'NO_NEW_MOTION')
        assert sim.current==rid
        step(('DONE',rid),'FINISHED')
    for i,k in enumerate(list(PLAY)[5:]):
        step((k,'m'+str(i)),'PREVIEW_'+PLAY[k])
        s='s'+str(i)
        step((STOP,s),'CANCEL_NOW')
        step(('ACK',s),'NO_COMPLETION')
        step(('STOP_DONE',s,50,False),'UNTRUSTED')
        step(('STOP_DONE','stale'),'STALE')
        step(('PREVIEW_FORWARD','p'+str(i)),'WAIT_STOP')
        step(('STOP_DONE',s),'STOP_CONFIRMED')
        step(('PREVIEW_FORWARD','p'+str(i)),'DUPLICATE')
    for event,result in [
        (('ACT_HAPPY_BOUNCE','a'),'UNREGISTERED_OR_HELD'),
        (('ACT_CELEBRATE_CLAWS','b'),'UNREGISTERED_OR_HELD'),
        (('ACT_SLEEP_SETTLE','c'),'UNREGISTERED_OR_HELD'),
        (('angles:90','d'),'UNREGISTERED_OR_HELD'),
        (('ACT_WAVE_RIGHT','e',0),'INVALID'),
        (('ACT_WAVE_RIGHT','f'),'PREVIEW_wave_visual'),
        (('ACT_CURIOUS_TILT','g'),'BUSY'),
        ((STOP,'s'),'CANCEL_NOW'),
        (('DONE','f'),'STALE'),
        (('ACK','s'),'NO_COMPLETION'),
        (('WALK_FORWARD','next'),'WAIT_STOP'),
        (('STOP_DONE','s',100,False),'UNTRUSTED'),
        (('STOP_DONE','other'),'STALE'),
        (('STOP_DONE','s',0),'INVALID'),
        (('STOP_DONE','s'),'STOP_CONFIRMED'),
        (('WALK_FORWARD','next'),'DUPLICATE'),
        (('WALK_FORWARD','new'),'UNREGISTERED_OR_HELD'),
        (('ACT_COMFORT_NOD','live'),'PREVIEW_b1'),
        (('OFFLINE','loss'),'CANCEL_AND_LATCH'),
        (('ACT_COMFORT_NOD','late'),'LOCKED')]:step(event,result)
    sim=DryRun()
    step(('POWER_FAULT','f'),'CANCEL_AND_LATCH')
    step(('ACT_IDLE_BREATHE','late'),'LOCKED')
    Path(__file__).with_suffix('.json').write_text(json.dumps(trace,indent=1),encoding='utf8')
    print('checks',len(trace))
if __name__=='__main__':run()



