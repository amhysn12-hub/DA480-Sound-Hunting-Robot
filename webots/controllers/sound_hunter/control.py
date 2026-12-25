"""Mirror of firmware/control.h; RMS counts, not SPL."""
import math
PROFILES={"baseline":(18,.09,.78,110,105),"tuned":(24,.14,.85,100,95)}
def decide(l,f,r,cm,valid,armed,profile):
    gate,contrast,ratio,drive,turn=PROFILES[profile]
    if not armed: return "IDLE",0,0
    if not valid or not all(math.isfinite(x) for x in (l,f,r,cm)) or cm<=0 or min(l,f,r)<0: return "SENSOR_FAULT",0,0
    if cm<=25: return "BLOCKED",0,0
    if max(l,f,r)<gate: return "LISTEN",0,0
    delta=(l-r)/max(l+r,1)
    if delta>contrast: return "TURN_LEFT",-turn,turn
    if delta < -contrast: return "TURN_RIGHT",turn,-turn
    if f>=ratio*max(l,r): return "ADVANCE",drive,drive
    return "LISTEN",0,0
