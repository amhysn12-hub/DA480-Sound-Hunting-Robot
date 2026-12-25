"""Compare matched Webots runs. Count logged turn decisions, including timeout samples."""
import csv
from collections import Counter
from pathlib import Path

folder = Path(__file__).resolve().parents[1] / "evidence" / "simulation"

def read(name):
    with (folder / name).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))

trials = read("m3_trials.csv")
trace = read("m3_trace.csv")
turns = Counter(r["trial"] for r in trace if r["state"] in {"TURN_LEFT", "TURN_RIGHT"})
poses = {}
for profile in ("baseline", "tuned"):
    selected = [r for r in trials if r["profile"] == profile]
    poses[profile] = {(r["seed"], r["start_y_m"], r["start_yaw_rad"]) for r in selected}
    assert len(selected) == len(poses[profile]) == 6
assert poses["baseline"] == poses["tuned"]

for row in trials:
    row["turn_decisions"] = turns[row["trial"]]
with (folder / "steering_comparison.csv").open("w", newline="") as stream:
    writer = csv.DictWriter(stream, fieldnames=list(trials[0]))
    writer.writeheader()
    writer.writerows(trials)

for profile in poses:
    group = [r for r in trials if r["profile"] == profile]
    passed = sum(int(r["virtual_success"]) for r in group)
    count = sum(r["turn_decisions"] for r in group)
    cycles = sum(r["profile"] == profile for r in trace)
    print(f"{profile}: {passed}/{len(group)} passed, {count}/{cycles} turn decisions ({count/cycles:.1%})")
