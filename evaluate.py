"""Compare paired retrieval predictions with a bootstrap confidence interval."""
import argparse
import json
import math
import random
from pathlib import Path
from statistics import mean


def interval(deltas, trials=2000, seed=42):
    rng = random.Random(seed)
    draws = sorted(mean(rng.choices(deltas, k=len(deltas))) for _ in range(trials))
    return [draws[int(trials*.025)], draws[int(trials*.975)-1]]


def evaluate(rows, k=3, budget=500, tolerance=0.02):
    if not rows or k < 1 or budget <= 0 or not 0 <= tolerance <= 1:
        raise ValueError('Invalid dataset or configuration')
    seen, deltas, latencies, regressions, slices = set(), [], [], [], {}
    for row in rows:
        qid = row['id']
        if not isinstance(qid, str) or not qid.strip() or qid in seen:
            raise ValueError('Expected unique nonempty query IDs')
        seen.add(qid)
        for key in ['relevant','baseline','candidate']:
            ids = row[key]
            if (not isinstance(ids, list) or any(not isinstance(x,str) or not x.strip() for x in ids)
                    or len(set(ids)) != len(ids)):
                raise ValueError('Expected unique document IDs per list')
        relevant = set(row['relevant'])
        if not relevant:
            raise ValueError('Missing labels')
        def rr(field):
            return next((1/i for i,x in enumerate(row[field][:k],1) if x in relevant),0)
        delta = rr('candidate') - rr('baseline')
        deltas.append(delta)
        slices.setdefault(row.get('group','other'), []).append(delta)
        if delta < 0:
            regressions.append(qid)
        ms = row['candidate_ms']
        if not math.isfinite(ms) or ms < 0:
            raise ValueError('Invalid latency')
        latencies.append(ms)
    p95 = sorted(latencies)[math.ceil(len(rows)*.95)-1]
    low, high = interval(deltas)
    decision = 'hold' if p95 > budget or high < -tolerance else (
        'review' if low < -tolerance or len(rows)<30 else 'pass')
    return dict(decision=decision, queries=len(rows), k=k, delta_mrr=mean(deltas),
                ci95=[low,high], candidate_p95_ms=p95, regressions=regressions,
                groups={g:dict(n=len(v),delta_mrr=mean(v)) for g,v in slices.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file',type=Path)
    parser.add_argument('-k',type=int,default=3)
    parser.add_argument('--budget',type=int,default=500)
    parser.add_argument('--tolerance',type=float,default=.02)
    args = parser.parse_args()
    result = evaluate(json.loads(args.file.read_text()),args.k,args.budget,args.tolerance)
    print(json.dumps(result, indent=2))
    raise SystemExit({'pass':0,'hold':1,'review':2}[result['decision']])
