"""Paid empirical scheduling on fixed finite multisets. Standard library only.

All reads of an unrevealed duration occur in the environment's test function.
The known-proportions control is explicitly given initial class laws.
"""
from pathlib import Path
from collections import defaultdict
from itertools import product
import csv
import hashlib
import heapq
import json
import math
import platform
import random
import statistics
import time

ROOT = Path(__file__).resolve().parent


def root_from_sample(sample):
    """Unique root of average (x-p)+ = 1, valid for arbitrary bounded values."""
    values = sorted(sample)
    total = 0.0
    for j, value in enumerate(values, 1):
        total += value
        x = (len(values) + total) / j
        if j == len(values) or x <= values[j]:
            return x
    raise AssertionError("No stop-loss root")


class Machine:
    def __init__(self, lengths, caps):
        self._hidden = tuple(lengths)
        self.caps = tuple(caps)
        self.observed = {}
        self.completed = set()
        self.clock = 0.0
        self.cost = 0.0
        self.tests = 0
        self.trace = []

    def test(self, i):
        assert i not in self.observed and i not in self.completed
        self.clock += 1
        self.tests += 1
        self.observed[i] = self._hidden[i]
        self.trace.append((i, "test", self.clock, self._hidden[i]))
        return self.observed[i]

    def execute(self, i):
        assert i not in self.completed
        duration = self.observed[i] if i in self.observed else self.caps[i]
        self.clock += duration
        self.cost += self.clock
        self.completed.add(i)
        self.trace.append((i, "execute" if i in self.observed else "raw", self.clock, duration))


def run(lengths, caps, groups, order, method, k=0, supplied=None):
    env = Machine(lengths, caps)
    n = len(lengths)
    rank = {i: r for r, i in enumerate(order)}
    class_order = sorted(range(len(groups)), key=lambda c: min(rank[i] for i in groups[c]))
    if method == "raw":
        for i in order:
            env.execute(i)
        return env
    if method == "test_defer":
        for i in order:
            if env.test(i) == 0:
                env.execute(i)
        for i in sorted(env.observed, key=lambda i: (env.observed[i], rank[i])):
            if i not in env.completed:
                env.execute(i)
        return env

    samples = {}
    if method != "known_proportions":
        for c in class_order:
            # Label order is independent of within-class hidden assignment.
            chosen = sorted(groups[c], key=rank.__getitem__)[:k]
            samples[c] = []
            for i in chosen:
                p = env.test(i)
                samples[c].append(p)
                if method == "completed" or p == 0:
                    env.execute(i)
        if method == "pooled":
            pool = [p for c in class_order for p in samples[c]]
            samples = {c: pool for c in class_order}
    else:
        assert supplied is not None
        samples = supplied

    queue = []
    for c in class_order:
        x = root_from_sample(samples[c])
        for i in groups[c]:
            if i in env.completed:
                continue
            if i in env.observed:
                heapq.heappush(queue, (env.observed[i], 0, rank[i], i, "execute"))
            elif x < caps[i]:
                heapq.heappush(queue, (x, 1, rank[i], i, "test"))
            else:
                heapq.heappush(queue, (caps[i], 0, rank[i], i, "raw"))
    while queue:
        _, _, r, i, op = heapq.heappop(queue)
        if op == "test":
            p = env.test(i)
            heapq.heappush(queue, (p, 0, r, i, "execute"))
        else:
            env.execute(i)
    assert len(env.completed) == n
    return env


def make_case(family, K, m, seed):
    rng = random.Random(seed)
    groups = [list(range(c*m, (c+1)*m)) for c in range(K)]
    probabilities = {
        "homogeneous": (1, 0), "mixed": (.75, .25),
        "near_threshold": (.5625, .4375), "balanced": (.5, .5),
        "all_long": (0, 0), "all_short": (1, 1),
    }[family]
    lengths = []
    supplied = {}
    for c in range(K):
        nz = round(m*probabilities[c % 2])
        assert nz == m*probabilities[c % 2]
        sample = [0]*nz + [2]*(m-nz)
        supplied[c] = sample[:]
        rng.shuffle(sample)
        lengths.extend(sample)
    # Private tie order and pilot class order are independent of hidden lengths.
    order_rng = random.Random(seed ^ 0x5AB137)
    cs = list(range(K)); order_rng.shuffle(cs)
    order = []
    for c in cs:
        labels = groups[c][:]; order_rng.shuffle(labels); order.extend(labels)
    return lengths, [2]*len(lengths), groups, order, supplied


def clairvoyant(lengths, caps):
    ds = sorted(min(u, 1+p) for u, p in zip(caps, lengths))
    return sum((len(ds)-j)*d for j, d in enumerate(ds))


def check():
    assert abs(root_from_sample([0,0,0,2])-4/3) < 1e-12
    assert root_from_sample([0,2,2,2]) == 2.5
    assert root_from_sample([0,2]) == 2
    # A two-job decision with a known {0,2} multiset has mean cost five.
    costs=[]
    for lengths in ([0,2],[2,0]):
        e=Machine(lengths,[2,2]); p=e.test(0)
        if p == 0:
            e.execute(0); e.execute(1)
        else:
            e.test(1); e.execute(1); e.execute(0)
        costs.append(e.cost)
    assert statistics.mean(costs)==5
    # Recompute completion times and area-under-unfinished-jobs independently.
    cases = 0
    for lengths in product((0,2),repeat=4):
        for method in ("raw","test_defer","completed","deferred","pooled","known_proportions"):
            groups=[[0,1],[2,3]]
            e=run(lengths,[2]*4,groups,[2,3,0,1],method,k=1,
                  supplied={0:list(lengths[:2]),1:list(lengths[2:])})
            unfinished=4; prev=0; area=0; completions=[]; tested=set()
            for i,op,t,p in e.trace:
                area += unfinished*(t-prev); prev=t
                if op=="test":
                    assert i not in tested; tested.add(i)
                else:
                    completions.append(t); unfinished-=1
            assert unfinished==0 and area==e.cost==sum(completions)
            assert e.cost>=clairvoyant(lengths,[2]*4)
            cases+=1
    # Census and all-long edge cases charge every paid pilot test.
    for method in ("completed","deferred"):
        e=run([2]*8,[2]*8,[list(range(8))],list(range(8)),method,8)
        assert e.tests==8
    return {"passed":True,"exhaustive_trace_cases":cases,"worked_decision_cost":5,
            "limits":"Accounting checks, not a proof of scheduling optimality"}


def describe(values):
    mean=statistics.mean(values)
    se=statistics.stdev(values)/math.sqrt(len(values)) if len(values)>1 else 0
    return {"mean":mean,"mcse":se,"interval":[mean-1.96*se,mean+1.96*se]}


def main():
    spec=json.loads((ROOT/'protocol.json').read_text())
    checks=check()
    (ROOT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    started=time.perf_counter(); rows=[]
    settings=[('pilot',f,spec['sweep_class_size']) for f in spec['families']]
    settings += [('scaling',f,m) for f in spec['scaling_families'] for m in spec['scaling_class_sizes']]
    for si,(study,family,m) in enumerate(settings):
        K=spec['sweep_classes']; theory=math.ceil(m**(2/3))
        methods=[('raw','raw',0),('known_proportions','known_proportions',0),('pooled_deferred_4','pooled',4)]
        if study=='pilot':
            methods += [('test_defer','test_defer',0)]
            methods += [(f'{v}_{k}',v,k) for k in spec['pilot_sizes'] for v in ('completed','deferred')]
        else:
            methods += [(f'{v}_{tag}',v,k) for tag,k in [('4',4),('theory',theory)] for v in ('completed','deferred')]
        for rep in range(spec['replicates']):
            seed=spec['seed_base']+si*10000+rep
            lengths,caps,groups,order,supplied=make_case(family,K,m,seed)
            lower=clairvoyant(lengths,caps)
            for name,method,k in methods:
                result=run(lengths,caps,groups,order,method,k,supplied)
                rows.append(dict(study=study,family=family,n=K*m,K=K,m=m,rep=rep,seed=seed,
                                 method=name,k=k,cost=result.cost,tests=result.tests,lower_bound=lower,
                                 normalized_cost=result.cost/lower))
        print(study,family,m,'complete',flush=True)
    with (ROOT/'rows.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    groups=defaultdict(list)
    for row in rows: groups[(row['study'],row['family'],row['m'],row['method'])].append(row)
    summary=[]
    for key,rs in sorted(groups.items()):
        summary.append(dict(zip(('study','family','m','method'),key),cost=describe([r['cost'] for r in rs]),
                            normalized=describe([r['normalized_cost'] for r in rs]),
                            tests=describe([r['tests'] for r in rs])))
    contrasts=[]
    for study,family,m in settings:
        tags=[str(k) for k in spec['pilot_sizes']] if study=='pilot' else ['4','theory']
        for tag in tags:
            a=groups[(study,family,m,'deferred_'+tag)];b=groups[(study,family,m,'completed_'+tag)]
            assert [r['seed'] for r in a]==[r['seed'] for r in b]
            contrasts.append(dict(study=study,family=family,m=m,pilot=tag,
                difference=describe([x['normalized_cost']-y['normalized_cost'] for x,y in zip(a,b)])))
    (ROOT/'summary.json').write_text(json.dumps(dict(summary=summary,contrasts=contrasts),indent=2)+'\n')
    (ROOT/'manifest.json').write_text(json.dumps(dict(episodes=len(rows),elapsed_seconds=time.perf_counter()-started,
        python=platform.python_version(),platform=platform.platform(),
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'study.py',ROOT/'protocol.json',ROOT/'rows.csv']},
        scope=spec['inference']),indent=2)+'\n')


if __name__=='__main__':main()
