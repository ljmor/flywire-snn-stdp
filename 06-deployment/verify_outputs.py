#!/usr/bin/env python3
"""Integrity check of the pipeline outputs.

Checks that the canonical subgraph and the two outputs that the later stages
read (the operating point and the results of the factorial design) exist, that
the key numbers of the subgraph match the documented ones, that the notebooks
ran without errors, and that the phase reports and the figures are in place.

For the December 2026 revision it also checks that every experiment holds the number of
runs the preregistration asks for, that no run came from uncommitted code, and
that the 60 published runs, run again inside E1, give the published numbers.
Exits with code 0 when nothing failed. Warnings do not count as failures.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GREEN, RED, YELLOW, RESET = '\033[92m', '\033[91m', '\033[93m', '\033[0m'
failures, warnings_list = [], []


def ok(m):   print(f'{GREEN}  OK  {RESET}{m}')
def fail(m): failures.append(m); print(f'{RED} FAIL {RESET}{m}')
def warn(m): warnings_list.append(m); print(f'{YELLOW} WARN {RESET}{m}')


def check_exists(rel, min_bytes=0):
    p = ROOT / rel
    if not p.exists():
        fail(f'{rel} does not exist')
        return False
    if p.is_file() and p.stat().st_size < min_bytes:
        fail(f'{rel} is too small ({p.stat().st_size} B)')
        return False
    ok(rel)
    return True


print('\n--- Canonical data ---')
for f, m in [('data/processed/jo_nodes.csv', 10_000),
             ('data/processed/jo_edges.csv', 100_000),
             ('data/processed/jo_meta.json', 100)]:
    check_exists(f, m)

if (ROOT / 'data/processed/jo_meta.json').exists():
    meta = json.loads((ROOT / 'data/processed/jo_meta.json').read_text())
    EXPECTED = {'n_nodes': 1239, 'n_edges': 20059, 'n_jo_in_graph': 269,
                'n_jo_input': 123, 'flywire_snapshot': 'v783'}
    print('\n--- Subgraph numbers ---')
    for k, v in EXPECTED.items():
        if meta.get(k) == v:
            ok(f'{k} = {v}')
        else:
            fail(f'{k} = {meta.get(k)}, expected {v}')

print('\n--- Notebooks ran without errors ---')
for nb in sorted(ROOT.glob('0[2-6]-*/*.ipynb')):
    d = json.loads(nb.read_text())
    err = [i for i, c in enumerate(d['cells'])
           if any(o.get('output_type') == 'error' for o in c.get('outputs', []))]
    not_executed = [i for i, c in enumerate(d['cells'])
                    if c['cell_type'] == 'code' and not c.get('execution_count')]
    rel = nb.relative_to(ROOT)
    if err:
        fail(f'{rel}: error in cells {err}')
    elif not_executed:
        warn(f'{rel}: {len(not_executed)} cell(s) not executed')
    else:
        ok(f'{rel}')

print('\n--- Experimental results ---')
for f in ['03-data-preparation/outputs/operating_point.json',
          '04-modeling/outputs/results.json']:
    check_exists(f, 500)

print('\n--- The December 2026 revision ---')
REV = ROOT / '04-modeling' / 'outputs' / 'revision'
EXPECTED_RUNS = {'e3_main': 640, 'e3_tuning': 200, 'e3_best': 320, 'e3_tuning_low': 60,
                 'e3_low_check': 80, 'e3_rand': 320, 'e1': 1900, 'e1_tuning': 330,
                 'e1_best': 320, 'e4': 320, 'e5': 160, 'e5_wta': 80, 'ceiling_interval4': 720,
                 'ceiling_interval_rand': 320, 'ceiling_original': 1710,
                 'energy_frontier_exact': 60}
runs = {}
for name, n in EXPECTED_RUNS.items():
    path = REV / f'{name}.jsonl'
    rel = path.relative_to(ROOT)
    if not path.exists():
        fail(f'{rel} does not exist')
        continue
    runs[name] = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    dirty = sum(bool(r.get('git_dirty')) for r in runs[name])
    if len(runs[name]) != n:
        fail(f'{rel}: {len(runs[name])} runs, expected {n}')
    elif dirty:
        fail(f'{rel}: {dirty} runs from uncommitted code')
    else:
        ok(f'{rel}: {n} runs, all from committed code')
for f in ['03-data-preparation/outputs/operating_point_revision.json',
          '04-modeling/outputs/revision/e3_stimulus_check.json',
          '04-modeling/outputs/revision/control_structure.json',
          '04-modeling/outputs/energy_frontier_exact.json',
          '05-evaluation/preregistration.md']:
    check_exists(f, 500)
if 'e1' in runs:
    published = []
    for f in ['04-modeling/outputs/results.json', '04-modeling/outputs/extra_seeds.json']:
        if (ROOT / f).exists():
            published += json.loads((ROOT / f).read_text())
    again = {(r['wiring'], r['mode'], r['seed']): r for r in runs['e1']
             if r['mapping'] == 'subtype' and r['mode'] in ('static', 'stdp')}
    fields = ['accuracy', 'test_spikes', 'spikes_per_correct', 'accuracy_vs_window']
    main_arms = [r for r in published if r['arm'].split('_')[0] in ('connectome', 'er', 'configuration')]
    same = sum(all(json.dumps(r[k], sort_keys=True) == json.dumps(again[(r['topology'], 'stdp' if r['stdp'] else 'static', r['seed'])][k], sort_keys=True)
                   for k in fields) for r in main_arms)
    (ok if same == len(main_arms) == 60 else fail)(
        f'published runs found again in E1 with the same numbers: {same} of {len(main_arms)}')

print('\n--- Phase reports ---')
for phase_dir in ['02-data-understanding', '03-data-preparation',
                  '04-modeling', '05-evaluation']:
    for doc in ['results.md', 'research-log.md']:
        p = ROOT / phase_dir / doc
        (ok if p.exists() else warn)(f'{phase_dir}/{doc}')

print('\n--- Figures ---')
figs = sorted((ROOT / 'docs/figures').glob('*.png'))
if len(figs) >= 40:
    ok(f'{len(figs)} figures in docs/figures/')
else:
    warn(f'only {len(figs)} figures in docs/figures/ (expected 40)')
try:
    from PIL import Image
    for f in figs:
        w, h = Image.open(f).size
        if w < 400 or h < 300:
            warn(f'{f.name} is too small ({w}x{h})')
except ImportError:
    warn('Pillow is not installed: the figure sizes were not checked')

print(f'\n{"="*60}')
if failures:
    print(f'{RED}{len(failures)} failure(s){RESET}' + (f' · {len(warnings_list)} warning(s)' if warnings_list else ''))
    sys.exit(1)
print(f'{GREEN}All checks passed{RESET}' + (f' · {len(warnings_list)} warning(s)' if warnings_list else ''))
