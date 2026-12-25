"""Deterministic differential-drive kinematic simulation; not Webots or hardware."""
import csv, math, random, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'webots/controllers/sound_hunter'))
from control import decide
OUT=ROOT/'evidence/simulation'
def wrap(a):return math.atan2(math.sin(a),math.cos(a))
def ray(x,y,a,rect):
    lo,hi=0.,4.
    for p,v,mn,mx in [(x,math.cos(a),rect[0],rect[1]),(y,math.sin(a),rect[2],rect[3])]:
        if abs(v)<1e-9:
            if not mn<=p<=mx:return 4.
        else:
            t1,t2=sorted(((mn-p)/v,(mx-p)/v));lo=max(lo,t1);hi=min(hi,t2)
            if lo>hi:return 4.
    return lo if hi>=0 else 4.
def run(writer,profile,trial,y,a,seed,scenario='tracking'):
    rng=random.Random(seed);x=-.9
    state='LISTEN'; t=0.;false_moves=0; minrange=400.
    rects=[(.925,1.075,-.175,.175),(1.81,1.89,-1.5,1.5)]
    if scenario=='obstacle':rects.append((-.35,-.25,-.3,.3))
    for i in range(235):
        t=i*.256
        dist=math.hypot(1-x,y);rel=wrap(math.atan2(-y,1-x)-a)
        loud=85/max(.4,dist)
        vals=[max(0,loud*(.22+.78*max(0,math.cos(rel-offset))**4)+rng.gauss(0,2)) for offset in (math.pi/3,0,-math.pi/3)]
        if scenario=='noise': vals=[rng.uniform(16,23) for _ in range(3)]
        cm=100*min(ray(x+.09*math.cos(a),y+.09*math.sin(a),a,rect) for rect in rects);minrange=min(minrange,cm)
        valid=scenario!='fault'
        state,l,r=decide(*vals,cm,valid,True,profile)
        false_moves+=int(scenario=='noise' and (l!=0 or r!=0))
        writer.writerow([trial,profile,scenario,round(t,3),*[round(v,3) for v in vals],round(cm,3),state,l,r,round(x,4),round(y,4),round(dist,4),round(math.degrees(rel),2)])
        if state in ('BLOCKED','SENSOR_FAULT'): break
        vl=l/255*.192;vr=r/255*.192
        # 160 ms motion burst; 96 ms stopped sensing
        for _ in range(5):
            a=wrap(a+(vr-vl)/.132*.032);x+=(vl+vr)/2*math.cos(a)*.032;y+=(vl+vr)/2*math.sin(a)*.032
    dist=math.hypot(1-x,y)
    success=(state=='BLOCKED' and dist<=.48) if scenario=='tracking' else ((state=='BLOCKED' and dist>.48) if scenario=='obstacle' else (state=='SENSOR_FAULT' if scenario=='fault' else false_moves==0))
    return [trial,profile,scenario,seed,round(t,3),round(dist,3),round(minrange,3),state if i<234 else 'TIMEOUT',false_moves,int(success)]
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    scenarios=[(0,0),(.35,.25),(-.35,-.25),(.2,-.3),(-.2,.3),(0,.45),(.4,-.5),(-.4,.5),(.15,.5),(-.15,-.5)]
    with (OUT/'kinematic_trace.csv').open('w',newline='') as tf,(OUT/'kinematic_trials.csv').open('w',newline='') as sf:
        w=csv.writer(tf);s=csv.writer(sf)
        w.writerow('trial,profile,scenario,elapsed_s,left_rms,front_rms,right_rms,range_cm,state,left_pwm,right_pwm,x_m,y_m,source_center_m,relative_deg'.split(','))
        s.writerow('trial,profile,scenario,seed,elapsed_s,final_center_m,min_range_cm,state,false_motion_cycles,virtual_pass'.split(','))
        for p in ('baseline','tuned'):
            for i,(y,a) in enumerate(scenarios):
                s.writerow(run(w,p,f'{p}-{i+1:02}',y,a,42+i))
            for i,sc in enumerate(('noise','fault','obstacle')):
                s.writerow(run(w,p,f'{p}-{sc}',0,0,90+i,sc))
if __name__=='__main__':main()
