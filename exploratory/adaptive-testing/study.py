"""Exact finite-workload diagnostic. Standard library, no training."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product, combinations
from pathlib import Path
import gc
import hashlib
import json
import math
import time

ROOT = Path(__file__).resolve().parent


def prior(m, cap, family):
    counts = {
        'pure': [0, m],
        'uniform_count': list(range(m + 1)),
        'interior': [1, m - 1],
        'threshold': [max(0, math.ceil(m / cap) - 1),
                      min(m, math.ceil(m / cap) + 1)],
    }[family]
    weights = {}
    for k in counts:
        weights[k] = weights.get(k, F(0)) + F(1, len(counts))
    return tuple(sorted(weights.items()))


def falling(n, k):
    if k > n:
        return 0
    return math.factorial(n) // math.factorial(n - k)


class Limit(Exception):
    pass


class Model:
    def __init__(self, sizes, caps, priors, seconds=90, state_limit=250000):
        self.sizes, self.caps, self.priors = tuple(sizes), tuple(caps), priors
        self.n, self.K = sum(sizes), len(sizes)
        self.start = time.perf_counter()
        self.deadline, self.state_limit = self.start + seconds, state_limit
        self.states = set()
        self.initial = ((0, 0, 0, 0),) * self.K
        # Each class state is (raw completions, tested zeros, tested longs,
        #                      tested longs still waiting for execution).
        self.posterior = lru_cache(None)(self._posterior)
        self.value = lru_cache(None)(self._value)
        self.action = lru_cache(None)(self._action)
        self.look = lru_cache(None)(self._look)

    def check(self, state):
        self.states.add(state)
        if len(self.states) > self.state_limit:
            raise Limit('state cap')
        if time.perf_counter() > self.deadline:
            raise Limit('time cap')

    def _posterior(self, c, s, l):
        m = self.sizes[c]
        weights = [(z, w * falling(z, s) * falling(m-z, l))
                   for z, w in self.priors[c]]
        norm = sum(w for _, w in weights)
        assert norm > 0
        return tuple((z, w / norm) for z, w in weights if w)

    def q(self, state, c):
        _, s, l, _ = state[c]
        m = self.sizes[c]
        assert m > s + l
        # Unobserved raw removals do not add evidence. Marginalizing their
        # durations leaves the predictive denominator m-s-l, not untested.
        return sum(w * F(z-s, m-s-l) for z, w in self.posterior(c, s, l))

    def untested(self, state, c):
        r, s, l, _ = state[c]
        return self.sizes[c] - r - s - l

    def unfinished(self, state):
        return sum(self.untested(state, c) + state[c][3] for c in range(self.K))

    def actions(self, state):
        # Fixed ties prefer execution, then raw execution, then testing.
        return tuple((kind, c) for kind in ('E', 'R', 'T') for c in range(self.K)
                     if (state[c][3] if kind == 'E' else self.untested(state, c)))

    def outcomes(self, state, action):
        kind, c = action
        r, s, l, d = state[c]
        def change(row):
            return state[:c] + (row,) + state[c+1:]
        N = self.unfinished(state)
        if kind == 'R':
            return N*self.caps[c], ((F(1), change((r+1, s, l, d))),)
        if kind == 'E':
            return N*self.caps[c], ((F(1), change((r, s, l, d-1))),)
        q = self.q(state, c)
        branches = []
        if q:
            branches.append((q, change((r, s+1, l, d))))
        if q < 1:
            branches.append((1-q, change((r, s, l+1, d+1))))
        return N, tuple(branches)

    def score(self, state, action, continuation):
        cost, branches = self.outcomes(state, action)
        return cost + sum(p*continuation(s) for p, s in branches)

    def index_action(self, state, optimistic=False):
        scored = []
        for action in self.actions(state):
            kind, c = action
            cap = self.caps[c]
            if kind == 'E':
                scored.append((F(cap), action))
            elif kind == 'R':
                scored.append((F(cap), action))
            else:
                q = self.q(state, c)
                if optimistic:
                    _, s, l, _ = state[c]
                    m, t = self.sizes[c], s+l
                    eps = math.sqrt(math.log(2*self.K*self.n/0.05)/(2*t)) if t else 1
                    possible = [z for z, _ in self.posterior(c, s, l)
                                if not t or abs(z/m-s/t) <= eps + 1e-14]
                    if possible:
                        q = max(F(z-s, m-t) for z in possible)
                # Binary stop-loss index below cap is 1/q. Otherwise raw
                # execution dominates this index choice, including ties.
                if q and 1/q < cap:
                    scored.append((1/q, action))
        return min(scored)[1]

    def _look(self, state, depth):
        self.check(state)
        if not self.unfinished(state):
            return F(0)
        if depth == 0:
            return self.value(state, 'posterior_index')
        return min(self.score(state, a, lambda s: self.look(s, depth-1))
                   for a in self.actions(state))

    def _action(self, state, method):
        if method == 'optimal':
            return min(self.actions(state), key=lambda a:
                       self.score(state, a, lambda s: self.value(s, method)))
        if method in ('one_step_rollout', 'two_step_rollout'):
            depth = 1 if method.startswith('one') else 2
            return min(self.actions(state), key=lambda a:
                       self.score(state, a, lambda s: self.look(s, depth-1)))
        if method.startswith('fixed_pilot_'):
            k = int(method.split('_')[2])
            completed = method.endswith('_completed')
            if completed:
                # Pilots finish the last revealed long job before sampling on.
                for c in range(self.K):
                    if state[c][3] and any(state[j][1]+state[j][2] < min(k,self.sizes[j])
                                          for j in range(self.K)):
                        return ('E', c)
            for c in range(self.K):
                if state[c][1] + state[c][2] < min(k, self.sizes[c]):
                    return ('T', c)
            if completed:
                # Complete the final pilot long as well.
                for c in range(self.K):
                    if state[c][3] and all(state[j][1]+state[j][2] == min(k,self.sizes[j])
                                          for j in range(self.K)):
                        return ('E', c)
        return self.index_action(state, method == 'finite_population_optimism')

    def _value(self, state, method):
        self.check(state)
        if not self.unfinished(state):
            return F(0)
        a = self.action(state, method)
        assert a in self.actions(state)
        return self.score(state, a, lambda s: self.value(s, method))


def worlds(model):
    per_class = []
    for c, m in enumerate(model.sizes):
        options = []
        for z, weight in model.priors[c]:
            for zeros in combinations(range(m), z):
                row = tuple(0 if i in zeros else model.caps[c] for i in range(m))
                options.append((row, weight / math.comb(m, z)))
        per_class.append(options)
    result = []
    for parts in product(*per_class):
        row, weight = (), F(1)
        for values, w in parts:
            row += values
            weight *= w
        result.append((row, weight))
    assert sum(w for _, w in result) == 1
    return result


def labelled_optimum(model, population):
    """Independent labelled-state Bellman calculation by filtering full worlds."""
    classes = tuple(c for c, m in enumerate(model.sizes) for _ in range(m))
    # statuses 0 untested, 1 raw done, 2 tested-zero done, 3 tested-long pending,
    # 4 tested-long done. Status 1 never filters the world distribution.
    @lru_cache(None)
    def solve(status):
        N = sum(x in (0, 3) for x in status)
        if not N:
            return F(0)
        compatible = [(row,w) for row,w in population if all(
            st not in (2,3,4) or (row[i] == 0) == (st == 2)
            for i,st in enumerate(status))]
        norm = sum(w for _,w in compatible)
        choices = []
        for i, st in enumerate(status):
            cap = model.caps[classes[i]]
            def replace(v):
                return status[:i] + (v,) + status[i+1:]
            if st == 3:
                choices.append(N*cap + solve(replace(4)))
            if st == 0:
                choices.append(N*cap + solve(replace(1)))
                q = sum(w for row,w in compatible if row[i] == 0) / norm
                v = F(N)
                if q:
                    v += q*solve(replace(2))
                if q < 1:
                    v += (1-q)*solve(replace(3))
                choices.append(v)
        return min(choices)
    return solve((0,)*model.n)


def replay(model, population, method):
    """Evaluate chosen policy via completion timestamps on every labelled world."""
    expected = F(0)
    for row, weight in population:
        state = model.initial
        untested, pending = [], [[] for _ in model.sizes]
        offset = 0
        for m in model.sizes:
            untested.append(list(range(offset, offset+m)))
            offset += m
        clock, completions = 0, []
        while model.unfinished(state):
            kind,c = model.action(state,method)
            r,s,l,d = state[c]
            if kind == 'R':
                untested[c].pop(0)
                clock += model.caps[c]
                completions.append(clock)
                new = r+1,s,l,d
            elif kind == 'E':
                i = pending[c].pop(0)
                clock += row[i]
                completions.append(clock)
                new = r,s,l,d-1
            else:
                i = untested[c].pop(0)
                clock += 1
                if row[i] == 0:
                    completions.append(clock)
                    new = r,s+1,l,d
                else:
                    pending[c].append(i)
                    new = r,s,l+1,d+1
            state = state[:c]+(new,)+state[c+1:]
        assert len(completions) == model.n
        expected += weight*sum(completions)
    return expected


def checks(methods):
    count = 0
    for family in ('pure','uniform_count','interior','threshold'):
        sizes, caps = (2,2), (2,4)
        m = Model(sizes,caps,tuple(prior(a,b,family) for a,b in zip(sizes,caps)))
        pop = worlds(m)
        assert m.value(m.initial,'optimal') == labelled_optimum(m,pop)
        count += 1
        for method in ['optimal']+methods:
            assert m.value(m.initial,method) == replay(m,pop,method), method
            count += 1
    for z in (0,3):
        m = Model((3,), (4,), (((z,F(1)),),))
        assert m.value(m.initial,'optimal') == (6 if z == 3 else 24)
        count += 1
    m = Model((3,), (4,), (((0,F(1,2)),(3,F(1,2))),))
    assert m.q(m.initial,0) == m.q(((1,0,0,0),),0) == F(1,2)
    assert m.q(((0,1,0,0),),0) == 1
    assert m.q(((0,0,1,1),),0) == 0
    count += 3
    return {'passed':count, 'independent_labelled_optima':4,
            'independent_timestamp_replays':4*(len(methods)+1)}


def fraction_record(v):
    return {'fraction':str(v),'value':float(v)}


def main():
    protocol = json.loads((ROOT/'protocol.json').read_text())
    methods = protocol['controls']
    start = time.perf_counter()
    verification = checks(methods)
    (ROOT/'checks.json').write_text(json.dumps(verification,indent=2)+'\n')
    rows = []
    for config in protocol['configurations']:
        for family in protocol['prior_families']:
            if time.perf_counter()-start > protocol['bounds']['seconds_total']:
                raise Limit('total time cap')
            sizes,caps = config['sizes'],config['caps']
            model = Model(sizes,caps,tuple(prior(a,b,family) for a,b in zip(sizes,caps)))
            row = {'sizes':sizes,'caps':caps,'family':family,'costs':{},'timing_seconds':{}}
            try:
                for method in ['optimal']+methods:
                    t = time.perf_counter()
                    v = model.value(model.initial,method)
                    row['timing_seconds'][method] = time.perf_counter()-t
                    row['costs'][method] = fraction_record(v)
                opt = model.value(model.initial,'optimal')
                best_name = min(methods,key=lambda x:model.value(model.initial,x))
                best = model.value(model.initial,best_name)
                row['best_control'] = best_name
                row['relative_gap'] = fraction_record((best-opt)/best)
                assert all(F(x['fraction']) >= opt for x in row['costs'].values())
                for method in ('one_step_rollout','two_step_rollout'):
                    assert model.value(model.initial,method) <= model.value(model.initial,'posterior_index')
                row['initial_actions'] = {a:model.action(model.initial,a) for a in ['optimal']+methods}
                row['status'] = 'complete'
            except Limit as e:
                row['status'] = str(e)
            row['states'] = len(model.states)
            row['elapsed_seconds'] = time.perf_counter()-model.start
            rows.append(row)
            (ROOT/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
            print(json.dumps({k:row[k] for k in ['sizes','caps','family','status','states']} |
                             {'gap':row.get('relative_gap',{}).get('value')}),flush=True)
            # Explicitly discard recursive caches between independent cases.
            for cache in (model.posterior,model.value,model.action,model.look):
                cache.cache_clear()
            del model
            gc.collect()
    manifest = {'elapsed_seconds':time.perf_counter()-start,'cases':len(rows),
                'sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                          for name in ['protocol.json','study.py','checks.json','results.json']}}
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__ == '__main__':
    main()
