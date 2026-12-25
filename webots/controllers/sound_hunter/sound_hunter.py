"""Webots wheel physics + actual virtual range sensor + synthetic acoustic model.
No actual microphone simulation; virtual RMS follows source angle/distance and noise.
"""
from controller import Supervisor
from pathlib import Path
import csv, math, random, sys, os
from control import decide
robot=Supervisor()
dt=int(robot.getBasicTimeStep())
root=Path(__file__).resolve().parents[3]
out=root/'evidence'/'simulation'; out.mkdir(parents=True,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'm3'
record=mode in ('m2_demo','m3_demo')
if record:
    robot.setLabel(0,'DA480 | SOUND HUNTING ROBOT | WEBOTS SIMULATION',0.02,0.025,0.095,0x102f3c,0,'Arial')
    robot.setLabel(1,'Virtual directional microphone model; wheel physics and range sensor in Webots',0.02,0.105,0.056,0x102f3c,0,'Arial')
    robot.movieStartRecording(str(out/f'{mode}.mp4'),960,540,0,80,4,False)
node=robot.getSelf(); source=robot.getFromDef("SOURCE")
left=robot.getDevice("left wheel"); right=robot.getDevice("right wheel")
for motor in (left,right): motor.setPosition(float('inf'));motor.setVelocity(0)
sonar=robot.getDevice("obstacle");sonar.enable(dt)
def move(l,r):
    left.setVelocity(l/255*6);right.setVelocity(r/255*6)
def step(n):
    for _ in range(n):
        if robot.step(dt)==-1: raise SystemExit
def angle(a):return math.atan2(math.sin(a),math.cos(a))
def run(trial,profile,y,yaw,seed):
    if record:
        robot.setLabel(2,f'{trial} | {profile.upper()} | repeated sound source',0.02,0.18,0.075,0x102f3c,0,'Arial')
    rng=random.Random(seed)
    move(0,0);node.getField('translation').setSFVec3f([-.9,y,.032]);node.getField('rotation').setSFRotation([0,0,1,yaw]);node.resetPhysics();step(12)
    t0=robot.getTime(); state='LISTEN'; blocked=False
    for _ in range(280):
        move(0,0);step(3)
        p=node.getPosition(); ori=node.getOrientation(); heading=math.atan2(ori[3],ori[0])
        target=source.getPosition(); dx,dy=target[0]-p[0],target[1]-p[1]
        dist=math.hypot(dx,dy); rel=angle(math.atan2(dy,dx)-heading)
        # virtual directional baffles, inverse distance, noise, and repeated sound windows
        loud=85/max(.4,dist)
        vals=[max(0, loud*(.22+.78*max(0,math.cos(rel-a))**4)+rng.gauss(0,2)) for a in (math.pi/3,0,-math.pi/3)]
        cm=sonar.getValue()
        state,l,r=decide(*vals,cm,cm>0,True,profile)
        elapsed=robot.getTime()-t0
        trace.writerow([trial,profile,round(elapsed,3),*map(lambda v:round(v,3),vals),round(cm,3),state,l,r,round(p[0],4),round(p[1],4),round(dist,4),round(math.degrees(rel),2)])
        if record:
            robot.setLabel(3,f'{state} | range {cm:.1f} cm | elapsed {elapsed:.1f} s',0.02,0.87,0.075,0x102f3c,0,'Arial')
        if state in ('BLOCKED','SENSOR_FAULT'):blocked=state=='BLOCKED';break
        if elapsed>=60:state='TIMEOUT';break
        move(l,r);step(5)
    move(0,0);step(6)
    p=node.getPosition();target=source.getPosition();dist=math.hypot(target[0]-p[0],target[1]-p[1])
    success=blocked and dist<=.48
    summary.writerow([trial,profile,y,yaw,seed,round(robot.getTime()-t0,3),round(dist,3),state,int(success)])
    sf.flush();tf.flush()
    if record:
        robot.setLabel(3,f'{state} | source center {dist:.3f} m | virtual success: {success}',0.02,0.87,0.075,0x102f3c,0,'Arial')
        step(32)
    print(f"{mode} {trial} {profile}: {state}, distance={dist:.3f}m, virtual success={success}",flush=True)
with (out/f'{mode}_trace.csv').open('w',newline='') as tf,(out/f'{mode}_trials.csv').open('w',newline='') as sf:
    trace=csv.writer(tf);summary=csv.writer(sf)
    trace.writerow('trial,profile,elapsed_s,left_rms,front_rms,right_rms,range_cm,state,left_pwm,right_pwm,x_m,y_m,source_center_m,relative_deg'.split(','))
    summary.writerow('trial,profile,start_y_m,start_yaw_rad,seed,elapsed_s,final_center_m,state,virtual_success'.split(','))
    scenarios=[(0,0),(.35,.25),(-.35,-.25),(.2,-.3),(-.2,.3),(0,.45)]
    if mode in ('m2','m2_demo'):run('M2-01','baseline',0,0,42)
    elif mode=='m3_demo':
        run('tuned-02','tuned',.35,.25,43)
        run('tuned-03','tuned',-.35,-.25,44)
    else:
       for profile in ('baseline','tuned'):
          for i,(y,a) in enumerate(scenarios):run(f'{profile}-{i+1:02}',profile,y,a,42+i)
if record:
    robot.movieStopRecording()
    for _ in range(2000):
        if robot.movieIsReady():break
        step(1)
    print(f'VIDEO_READY={robot.movieIsReady()} VIDEO_FAILED={robot.movieFailed()}',flush=True)
    if not robot.movieIsReady() or robot.movieFailed():robot.simulationQuit(1);raise SystemExit(1)
robot.simulationQuit(0)
