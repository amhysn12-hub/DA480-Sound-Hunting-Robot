"""Capture actual ESP32 CSV; connect/disconnect explicitly. No generated rows."""
import argparse,csv,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--port',required=True);p.add_argument('--output',required=True);p.add_argument('--seconds',type=float,default=90);a=p.parse_args()
import serial
header='ms,profile,left_rms,front_rms,right_rms,distance_cm,valid,armed,state,left_pwm,right_pwm'
path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
with serial.Serial(a.port,115200,timeout=1) as ser,path.open('x',encoding='utf8',newline='') as f:
    f.write(header+'\n');end=time.monotonic()+a.seconds;count=0
    while time.monotonic()<end:
        line=ser.readline().decode('utf-8',errors='replace').strip()
        fields=line.split(',')
        if len(fields)==11 and fields[0].isdigit() and fields[1] in ('baseline','tuned'):
            f.write(line+'\n');f.flush();count+=1
    print(f'Captured {count} actual rows')
