import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from stress import compare

def run(folder, workers=4):
    jobs = [(False,i+1,None) for i in range(36)]
    jobs += [(True,20261129,m) for m in [.55,.75,1.,1.25,1.5]]
    with ProcessPoolExecutor(workers) as pool:
        for result in pool.map(compare,jobs):
            name = ('scale-'+str(result['multiplier']) if result['multiplier'] else 'trial-%02d'%result['trial'])
            (folder/(name+'.json')).write_text(json.dumps(result,indent=2))
            print(name,len(result['fold']['ode']),result['width'],flush=True)

if __name__ == '__main__':
    folder = Path('results/runs')
    folder.mkdir(parents=True,exist_ok=True)
    run(folder)
