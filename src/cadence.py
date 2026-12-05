"""Analyze a completed real/generated DXGI-S_OK trace. No ETW, GPU, game, or dependencies.

Accepted flip submissions are not panel scanout, game FPS, or measured input lag.
"""
from __future__ import annotations
import argparse,csv,json,math,statistics,sys
from collections import Counter


def quantile(values, p):
    if not values: return None
    t=sorted(values);x=p*(len(t)-1);lo=math.floor(x);hi=math.ceil(x)
    return round(t[lo]+(t[hi]-t[lo])*(x-lo),4)


def analyze(rows,start_us=60_000_000,end_us=100_000_000):
    if not 0<=start_us<end_us: raise ValueError('bad window')
    events=[];holes=0;prev=None
    for row in rows:
        e,t,k=int(row['event']),int(row['elapsed_us']),row['kind']
        if e<=0 or t<0 or k not in ('generated','real'): raise ValueError('invalid present event')
        if prev:
            if e<=prev[0] or t<prev[1]: raise ValueError('event order reversed or duplicated')
            if e!=prev[0]+1:holes+=1
        events.append((e,t,k));prev=events[-1]
    selected=[r for r in events if start_us<=r[1]<end_us];counts=Counter(r[2] for r in selected)
    real_indexes=[j for j,r in enumerate(events) if r[2]=='real' and start_us<=r[1]<end_us]
    pos=[];before=[];after=[];out=Counter();interval=[]
    for a,b in zip(real_indexes,real_indexes[1:]):
        left,right=events[a],events[b]
        if right[0]-left[0]!=b-a:out['missing_event_id']+=1;continue
        if b-a!=2:out['no_generated' if a+1==b else 'multiple_generated']+=1;continue
        mid=events[a+1];span=right[1]-left[1]
        if span==0:out['no_elapsed_time']+=1;continue
        pre=mid[1]-left[1];post=right[1]-mid[1];pos.append(pre/span);before.append(pre/1000);after.append(post/1000);interval.append(span/1000)
    sec=(end_us-start_us)*1e-6;full=bool(events and events[0][1]<=start_us and events[-1][1]>=end_us)
    return {'measurement':'successful DXGI acceptance timestamps; not scanout / guest FPS / input latency',
      'window_s':[start_us*1e-6,end_us*1e-6],'spans_window':full,'trace_id_holes':holes,
      'accepted_real':counts['real'],'accepted_generated':counts['generated'],'submissions_per_s':round(len(selected)/sec,3) if full else None,
      'complete_real_gen_real':len(pos),'excluded_complete_real_intervals':dict(out),
      'generated_at_fraction_median':quantile(pos,.5),
      'fraction_middle_35_to_65':round(sum(.35<=p<=.65 for p in pos)/len(pos),4) if pos else None,
      'previous_real_to_gen_ms_median':quantile(before,.5),'gen_to_next_real_ms_median':quantile(after,.5),
      'real_to_real_ms_p95':quantile(interval,.95),'gen_to_real_le_5ms_fraction':round(sum(p<=5 for p in after)/len(pos),4) if pos else None,
      'eligible_for_cadence_comparison':full and not holes and len(pos)>=30 and len(pos)>=.8*max(1,len(real_indexes)-1)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('trace');p.add_argument('--window',type=float,nargs=2,default=(60,100),metavar=('START_S','END_S'));a=p.parse_args()
    with open(a.trace,newline='',encoding='utf-8-sig') as f:res=analyze(csv.DictReader(f),*(round(v*1e6) for v in a.window))
    print(json.dumps(res,indent=2));return 0 if res['eligible_for_cadence_comparison'] else 1
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,KeyError) as e:sys.exit('Invalid trace: '+str(e))
