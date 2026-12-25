"""Summarize genuine Webots CSV logs without conflating physical/kinematic tests."""
from pathlib import Path
import csv, statistics, math
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[1]
SIM=ROOT/'evidence/simulation'
results=[]
for mode in ('m2','m3'):
    if not (SIM/f'{mode}_trials.csv').exists(): continue
    trials=list(csv.DictReader((SIM/f'{mode}_trials.csv').open()))
    traces=defaultdict(list)
    for row in csv.DictReader((SIM/f'{mode}_trace.csv').open()): traces[row['trial']].append(row)
    assert len(trials)==(1 if mode=='m2' else 12)
    assert set(traces)=={r['trial'] for r in trials}
    for r in trials:
        t=traces[r['trial']]
        last=t[-1]
        elapsed=float(r['elapsed_s'])
        final=float(r['final_center_m'])
        success=r['state']=='BLOCKED' and final<=0.48 and elapsed<=60
        assert int(r['virtual_success'])==int(success)
        assert all(float(b['elapsed_s'])>float(a['elapsed_s']) for a,b in zip(t,t[1:]))
        assert all(math.isfinite(float(z['range_cm'])) for z in t)
        if r['state']=='BLOCKED':
            assert last['state']=='BLOCKED' and float(last['range_cm'])<=25
            assert int(last['left_pwm'])==int(last['right_pwm'])==0
        if r['state']=='TIMEOUT': assert float(last['elapsed_s'])>=60
        results.append(dict(mode=mode,trial=r['trial'],profile=r['profile'],elapsed_s=elapsed,final_center_m=final,terminal_range_cm=float(last['range_cm']),state=r['state'],virtual_success=int(success),logged_cycles=len(t)))
with (SIM/'webots_audit.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=results[0].keys());w.writeheader();w.writerows(results)
for mode,profile in [('m2','baseline'),('m3','baseline'),('m3','tuned')]:
    rs=[r for r in results if (r['mode'],r['profile'])==(mode,profile)]
    if not rs: continue
    passed=[r for r in rs if r['virtual_success']]
    print(f"{mode.upper()} {profile}: {len(passed)}/{len(rs)} passed; {len(rs)-len(passed)} failed; {sum(r['logged_cycles'] for r in rs)} recorded cycles")
    if passed:
        print(f"  successful elapsed: {min(r['elapsed_s'] for r in passed):.3f}–{max(r['elapsed_s'] for r in passed):.3f} s; mean {statistics.mean(r['elapsed_s'] for r in passed):.3f} s")
        print(f"  successful source center: {min(r['final_center_m'] for r in passed):.3f}–{max(r['final_center_m'] for r in passed):.3f} m; terminal sonar {min(r['terminal_range_cm'] for r in passed):.3f}–{max(r['terminal_range_cm'] for r in passed):.3f} cm")
print("PASS: raw Webots trace/summary consistency checks; physical results remain NOT RUN.")
