"""Extract a worked decision from the largest predeclared gap."""
import json
from fractions import Fraction as F
from study import ROOT, Model, prior, fraction_record, worlds

model=Model((4,4),(2,4),tuple(prior(4,u,'interior') for u in (2,4)))
state=model.initial
rows=[]
for action in model.actions(state):
    row={'action':action}
    row['optimal_continuation']=fraction_record(model.score(
        state,action,lambda s:model.value(s,'optimal')))
    for depth in (1,2,3):
        row[f'lookahead_{depth}']=fraction_record(model.score(
            state,action,lambda s:model.look(s,depth-1)))
    rows.append(row)
parity=Model((4,),(2,),(prior(4,2,'interior'),))
pop=worlds(parity)
assert len(pop)==8 and all(w==F(1,8) for _,w in pop)
assert all(sum(x==0 for x in vals)%2==1 for vals,_ in pop)
record={'family':'interior','sizes':[4,4],'caps':[2,4],
        'root_action_values':rows,
        'class_zero_probability_after_successive_zeros':[
            fraction_record(parity.q(((0,s,0,0),),0)) for s in range(4)],
        'parity_world_count':len(pop),'parity_world_weight':'1/8'}
(ROOT/'worked-decision.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
