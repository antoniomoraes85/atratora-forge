"""Simulador sintético de educação viária. Nenhum parâmetro estima efeito real."""
import json
from functools import lru_cache
from pathlib import Path
import argparse
import numpy as np

HORIZON = 8
BUDGET = 3


def outcomes(state, action, effect):
    high = np.clip(.25 + .35*state - effect*action, .02, .98)
    return np.array([1-high, high])


def cost(next_state, action):
    return 1 + 4*next_state + .2*action


def experiment(effect, train_seed=982, evaluation_seed=42):
    @lru_cache(None)
    def mpc(state, budget, steps):
        if steps == 0:
            return 0, 0
        values = []
        for a in range(min(1,budget)+1):
            probs = outcomes(state,a,effect)
            values.append(sum(p*(cost(s,a)+mpc(s,budget-a,steps-1)[0]) for s,p in enumerate(probs)))
        return min(values), int(np.argmin(values))

    rng = np.random.default_rng(train_seed)
    q = np.zeros((HORIZON+1,2,BUDGET+1,2))
    for episode in range(12000):
        b, s = BUDGET, episode%2
        for t in range(HORIZON,0,-1):
            actions = 1+int(b>0)
            a = rng.integers(actions) if rng.random()<.25 else q[t,s,b,:actions].argmin()
            ns = int(rng.random()<outcomes(s,a,.20)[1])
            future = q[t-1,ns,b-a,:1+int(b>a)].min()
            q[t,s,b,a] += .04*(cost(ns,a)+future-q[t,s,b,a])
            b,s=b-a,ns

    scores={}
    for policy in ['inativa','heurística','MPC','Q-learning','híbrida']:
        rng=np.random.default_rng(evaluation_seed)
        costs=[]
        for i in range(1000):
            b,s,total=BUDGET,i%2,0
            for t in range(HORIZON,0,-1):
                learned=int(q[t,s,b,:1+int(b>0)].argmin())
                planned=mpc(s,b,min(3,t))[1]
                a={'inativa':0,'heurística':int(s and b>0),'MPC':planned,'Q-learning':learned,'híbrida':min(planned,learned)}[policy]
                s=int(rng.random()<outcomes(s,a,effect)[1])
                total+=cost(s,a)
                b-=a
            costs.append(total)
        scores[policy]={'mean':float(np.mean(costs)),'mc_se':float(np.std(costs,ddof=1)/np.sqrt(len(costs)))}
    return scores


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    args.out.write_text(json.dumps({e:experiment(e) for e in [0,.1,.2]},indent=2,ensure_ascii=False),encoding='utf8')
