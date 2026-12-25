"""Analyze completed run summaries; blank trials are never treated as failed or passed."""
import argparse,csv,collections,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('--kind',choices=['physical','simulation'],required=True);p.add_argument('--out',required=True);a=p.parse_args()
rows=list(csv.DictReader(open(a.csv,encoding='utf-8-sig')))
key='success' if a.kind=='physical' else 'virtual_pass'
groups=collections.defaultdict(list);seen=set()
for r in rows:
    if not r.get('trial') or not r.get(key):continue
    if r['trial'] in seen:raise ValueError('Duplicate trial ID')
    seen.add(r['trial'])
    if r[key] not in ('0','1'):raise ValueError('Success must be 0 or 1')
    if a.kind=='physical' and (not r.get('trace_file') or not r.get('operator') or not r.get('date')):raise ValueError('Missing physical evidence metadata')
    groups[(r['profile'],r['scenario'])].append(int(r[key]))
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
summary=[{'profile':k[0],'scenario':k[1],'attempts':len(v),'passes':sum(v),'pass_rate_pct':round(100*sum(v)/len(v),2)} for k,v in sorted(groups.items())]
(out/'summary.json').write_text(json.dumps({'type':a.kind,'completed_runs':len(seen),'groups':summary},indent=2))
print(json.dumps(summary,indent=2))
if summary:
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(10,5));labels=[f"{x['profile']}\n{x['scenario']}" for x in summary]
    ax.bar(labels,[x['pass_rate_pct'] for x in summary],color=['#197d85' if x['profile']=='baseline' else '#d88a39' for x in summary]);ax.set_ylim(0,110);ax.set_ylabel('Pass rate (%)');ax.set_title(a.kind.upper()+' - completed runs only')
    for i,x in enumerate(summary): ax.text(i,x['pass_rate_pct']+2,f"{x['passes']}/{x['attempts']}",ha='center')
    fig.tight_layout();fig.savefig(out/'pass_rates.png',dpi=150);plt.close(fig)
