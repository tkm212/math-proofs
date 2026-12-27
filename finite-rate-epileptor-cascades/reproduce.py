"""Replay the supplied experiments, then check them with a separate implementation."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import json
import tempfile

os.environ['OPENBLAS_NUM_THREADS'] = '1'
from batch import run

ROOT = Path(__file__).resolve().parent

def check(condition, message):
    if not condition:
        raise ValueError(message)

def verify(folder):
    replay = folder/'replay'
    raw = (replay/'results.txt').read_text().splitlines()
    old = (ROOT/'original/results.txt').read_text().splitlines()
    import numpy as np
    import re
    # Ignore elapsed seconds and solver evaluation counts. Keep the numerical results.
    def numbers(line):
        return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?',line.replace('np.float64',''))]
    check(len(raw)==len(old),'Missing experiment output')
    for a,b in zip(raw,old):
        n = -3 if b.startswith('large scale') else None
        check(a.split()[0]==b.split()[0],b)
        np.testing.assert_allclose(numbers(a)[:n],numbers(b)[:n],atol=1e-6,rtol=1e-7)
    stress = (replay/'stress.txt').read_text().splitlines()
    baseline = (ROOT/'original/stress.txt').read_text().splitlines()
    check(len(stress)==8,'Incomplete stress run')
    for a,b in zip(stress,baseline):
        np.testing.assert_allclose(numbers(a),numbers(b),atol=1e-6,rtol=1e-7)
    rows = []
    for path in sorted((folder/'runs').glob('*.json')):
        d = json.loads(path.read_text())
        check(all(d[k] for k in ['safe_equal','sandwich','post_contains']),path.name)
        row = dict(case=path.stem)
        for model in ['fold','safe','post']:
            for kind in ['static','ode']:
                row[model+'_'+kind] = len(d[model][kind])
        row.update(width=d['width'],last_fold=max(d['fold']['times'].values(),default=None),
                   last_post=max(d['post']['times'].values(),default=None),
                   fixed=len(d['fixed']) if 'fixed' in d else None)
        rows.append(row)
    scales = [r for r in rows if r['case'].startswith('scale')]
    trials = [r for r in rows if r['case'].startswith('trial')]
    check(len(scales)==5 and len(trials)==36,'Wrong number of cases')
    check(sum(r['width'] for r in trials)==20 and max(r['width'] for r in trials)==8,'Enclosure widths')
    check(all(r['fold_static']==r['fold_ode'] for r in trials),'Sample fold counts')
    for i,row in enumerate(scales):
        fields = ['post_static','post_ode','fold_static','fold_ode','safe_static','safe_ode']
        check([row[k] for k in fields]==list(map(int,stress[3+i].split()[2:])),row['case'])
        check(row['safe_static']==[0,5,27,27,36][i], 'Adaptive count')
        check(row['post_ode']==[0,5,11,13,17][i], 'Post-fold count')
        check(row['fixed']==[12,22,64,64,64][i], 'Fixed count')
        np.testing.assert_allclose(row['last_fold'] or 0,float(raw[-5+i].split()[8]),atol=1e-6)
    with (folder/'summary.csv').open('w',newline='') as out:
        writer = csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('Verified the original numerical logs, 36 trials and five scales.')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,default=ROOT/'generated')
    args = parser.parse_args()
    folder = args.output.resolve()
    if folder in (ROOT,ROOT/'original',ROOT/'results') or args.workers<1:
        parser.error('Use a separate output folder and at least one worker')
    (folder/'runs').mkdir(parents=True,exist_ok=True)
    replay = folder/'replay'
    replay.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in ['experiments','stress']:
            script = name+'.py'
            shutil.copy(ROOT/'original'/script,tmp)
            print('Running',script,flush=True)
            with (replay/(name if name=='stress' else 'results')).with_suffix('.txt').open('w') as out:
                subprocess.run([sys.executable,'-u',script],cwd=tmp,stdout=out,check=True)
        for name in ['scalar.pdf','network.pdf','adaptive.pdf']:
            shutil.copy(Path(tmp)/name,replay)
    run(folder/'runs',workers=args.workers)
    verify(folder)

if __name__=='__main__':
    main()
