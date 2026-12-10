"""Post hoc tie and lookahead-depth checks on the frozen cases with nonzero gap."""
from fractions import Fraction as F
import json
import time
import gc
from study import ROOT, Model, prior, worlds, labelled_optimum, replay, fraction_record


class Diagnostic(Model):
    def __init__(self, sizes, caps, priors, test_ties=False):
        super().__init__(sizes,caps,priors)
        self.test_ties = test_ties

    def actions(self,state):
        actions = super().actions(state)
        if self.test_ties:
            order = {'E':0,'T':1,'R':2}
            return tuple(sorted(actions,key=lambda a:(order[a[0]],a[1])))
        return actions

    def index_action(self,state,optimistic=False):
        if not self.test_ties or optimistic:
            return super().index_action(state,optimistic)
        scores = []
        for action in self.actions(state):
            kind,c=action
            cap=self.caps[c]
            q=self.q(state,c) if kind == 'T' else F(0)
            if kind != 'T':
                scores.append((F(cap),action))
            elif q and 1/q <= cap:
                scores.append((1/q,action))
        # Stable tie order is inherited from actions rather than lexical kind.
        return min(scores,key=lambda item:item[0])[1]

    def _action(self,state,method):
        if method in ('depth_3','depth_4'):
            d=int(method[-1])
            return min(self.actions(state),key=lambda a:
                       self.score(state,a,lambda s:self.look(s,d-1)))
        return super()._action(state,method)


def new_model(row,test_ties=False):
    sizes,caps=row['sizes'],row['caps']
    return Diagnostic(sizes,caps,tuple(prior(m,u,row['family'])
                      for m,u in zip(sizes,caps)),test_ties)


def main():
    primary=json.loads((ROOT/'results.json').read_text())
    results=[]
    for row in primary:
        if F(row['relative_gap']['fraction']) == 0:
            continue
        record={k:row[k] for k in ['sizes','caps','family']}
        record['policies']={}
        significant=F(row['relative_gap']['fraction']) >= F(1,50)
        for ties in (False,True):
            model=new_model(row,ties)
            opt=model.value(model.initial,'optimal')
            assert opt == F(row['costs']['optimal']['fraction'])
            if significant and not ties:
                t=time.perf_counter()
                independent=labelled_optimum(model,worlds(model))
                assert independent == opt
                record['labelled_optimum']=fraction_record(independent)
                record['labelled_check_seconds']=time.perf_counter()-t
            for method in ['posterior_index','one_step_rollout','two_step_rollout','depth_3','depth_4']:
                name=method+('_test_ties' if ties else '_raw_ties')
                value=model.value(model.initial,method)
                record['policies'][name]=fraction_record(value)
                if significant:
                    assert replay(model,worlds(model),method)==value
            for cache in (model.posterior,model.value,model.action,model.look):
                cache.cache_clear()
            del model
            gc.collect()
        record['cold_seconds']={}
        if significant:
            for method in ['optimal','posterior_index','two_step_rollout','depth_3','depth_4']:
                model=new_model(row)
                t=time.perf_counter()
                value=model.value(model.initial,method)
                record['cold_seconds'][method]=time.perf_counter()-t
                del model
                gc.collect()
        results.append(record)
        (ROOT/'diagnostic-results.json').write_text(json.dumps(results,indent=2)+'\n')
        print(json.dumps(record),flush=True)


if __name__=='__main__':
    main()
