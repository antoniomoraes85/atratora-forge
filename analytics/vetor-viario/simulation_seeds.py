import json
from pathlib import Path
from prevention_sim import experiment
from statistics import mean

def run():
    folder=Path(__file__).resolve().parent
    root=folder.parents[1]
    first=json.loads((root/'public/vetor-viario/pesquisa/simulacao.json').read_text(encoding='utf8'))
    work=folder/'outputs/sim-seeds'
    work.mkdir(exist_ok=True,parents=True)
    summary=[]
    for e in ['0','0.1','0.2']:
        trials=[first[e]]
        for seed in [73,101]:
            file=work/f'{seed}-{e}.json'
            if not file.exists():
                file.write_text(json.dumps(experiment(float(e),train_seed=seed+940,evaluation_seed=seed)),encoding='utf8')
            trials.append(json.loads(file.read_text(encoding='utf8')))
        for policy in first[e]:
            costs=[x[policy]['mean'] for x in trials]
            summary.append(dict(effect=float(e),policy=policy,mean=mean(costs),minimum=min(costs),maximum=max(costs)))
    (root/'src/modules/vetor-viario/data/sim-seeds.json').write_text(json.dumps(summary,ensure_ascii=False),encoding='utf8')

if __name__=='__main__':
    run()
