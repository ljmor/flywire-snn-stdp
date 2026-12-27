"""Runs the experiments of the December 2026 revision (see revision_specs.py).

Each job is one arm and one seed, run with evaluation.experiment(extended=True)
and the gain that the operating-point file gives for the arm. The results go,
one JSON line per job, to outputs/revision/<experiment>.jsonl. The runner skips
jobs that are already there, so a run that stops can simply be started again.

Before the parallel part it runs one job of each mode in the main process, so
that Brian2 compiles its Cython code once and the workers find it ready.

The runs of the preregistered analysis must come from committed code. The
runner stops if the working tree has uncommitted changes, unless --allow-dirty
is given (only for tests). Every line records the commit.

Usage:
    python revision_runner.py --exp e3_main --seeds 15-94 --workers 7
    python revision_runner.py --exp e1 --seeds 0-94 --arms "original|connectome|static|subtype"
    python revision_runner.py --select-best e3_tuning     # after the tuning runs
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

PHASE_DIR = Path(__file__).resolve().parent
ROOT = PHASE_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PHASE_DIR))
import revision_specs as SP  # noqa: E402

OUT_DIR = PHASE_DIR / 'outputs' / 'revision'
OPERATING_POINT = ROOT / '03-data-preparation' / 'outputs' / 'operating_point_revision.json'
_C = None


def seeds_from(text):
    out = []
    for part in text.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def git_state():
    def run(*cmd):
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    commit = run('git', 'rev-parse', '--short', 'HEAD')
    dirty = bool(run('git', 'status', '--porcelain', '--untracked-files=no', '--', 'snnlib', '03-data-preparation', '04-modeling'))
    return commit, dirty


def versions():
    import brian2, numpy, scipy, sklearn
    return dict(python=platform.python_version(), brian2=brian2.__version__, numpy=numpy.__version__,
                scipy=scipy.__version__, sklearn=sklearn.__version__)


def resolve_gain(arm_key, rule, table):
    task, wiring, mode, mapping = SP.parse(arm_key)
    if rule == 'calibrated':
        return table[arm_key]['w_input'], None
    if rule.startswith('from:'):
        return table[SP.key(task, wiring, rule[5:], mapping)]['w_input'], None
    if rule.startswith('x'):
        m = float(rule[1:])
        return m * table[arm_key]['w_input'], m
    if rule == 'best':
        best = table[arm_key + '|best']
        return best['w_input'], best['multiplier']
    raise ValueError(f'unknown gain rule: {rule}')


def _graph():
    global _C
    if _C is None:
        from snnlib import graph
        _C = graph.load()
    return _C


def run_job(job):
    from snnlib import evaluation as E
    exp, arm_key, rule, seed, gain, multiplier, commit, dirty, vers = job
    task, wiring, mode, mapping = SP.parse(arm_key)
    stdp, wta = SP.MODES[mode]
    t0 = time.time()
    r = E.experiment(_graph(), topology=wiring, stdp=stdp, wta=wta, seed=seed, n_train=20, n_test=20,
                     params={'w_input': gain, 'wta_inh': SP.WTA_INH},
                     map_mode=mapping, map_seed=seed if mapping == 'random' else 0,
                     stimulus=SP.TASKS[task], main_window_ms=SP.READ_WINDOW_MS[task], extended=True)
    row = dict(experiment=exp, arm=arm_key, task=task, wiring=wiring, mode=mode, mapping=mapping,
               gain_rule=rule, multiplier=multiplier, seed=seed, w_input=gain, wta_inh=SP.WTA_INH,
               git_commit=commit, git_dirty=dirty, versions=vers, seconds=round(time.time() - t0, 1))
    row.update({k: v for k, v in r.items() if k not in ('topology', 'stdp', 'wta', 'seed')})
    return row


def done_jobs(path):
    if not path.exists():
        return set()
    out = set()
    for line in path.read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out.add((r['arm'], r['gain_rule'], r['seed']))
    return out


def select_best(tuning_exp, table):
    """Picks, for each tuned arm, the multiplier with the best mean accuracy (ties: closest to 1)."""
    rows = [json.loads(line) for line in (OUT_DIR / f'{tuning_exp}.jsonl').read_text().splitlines() if line.strip()]
    by_arm = {}
    for r in rows:
        by_arm.setdefault(r['arm'], {}).setdefault(r['multiplier'], []).append(r['accuracy'])
    for arm, curves in by_arm.items():
        means = {m: float(np.mean(v)) for m, v in curves.items()}
        best = max(means, key=lambda m: (round(means[m], 10), -abs(m - 1.0)))
        table[arm + '|best'] = dict(w_input=best * table[arm]['w_input'], multiplier=best,
                                    tuning_experiment=tuning_exp, tuning_seeds=sorted({r['seed'] for r in rows}),
                                    mean_accuracy_by_multiplier=means)
        print(f'  {arm:45s} best multiplier {best}  ({means[best]:.3f})  all: '
              + ', '.join(f'{m}: {v:.3f}' for m, v in sorted(means.items())))
    OPERATING_POINT.write_text(json.dumps(dict(sorted(table.items())), indent=1) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--exp')
    ap.add_argument('--seeds')
    ap.add_argument('--arms', nargs='*', help='run only these arm keys of the experiment')
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--out', help='output file (default outputs/revision/<exp>.jsonl)')
    ap.add_argument('--allow-dirty', action='store_true')
    ap.add_argument('--select-best', metavar='TUNING_EXPERIMENT')
    a = ap.parse_args()
    table = json.loads(OPERATING_POINT.read_text()) if OPERATING_POINT.exists() else {}
    if a.select_best:
        select_best(a.select_best, table)
        return

    commit, dirty = git_state()
    if dirty and not a.allow_dirty:
        sys.exit('Uncommitted changes in snnlib/ or the phase folders. Commit first (or use --allow-dirty for a test).')
    vers = versions()
    spec = [(k, rule) for k, rule in SP.EXPERIMENTS[a.exp] if not a.arms or k in a.arms]
    out = Path(a.out) if a.out else OUT_DIR / f'{a.exp}.jsonl'
    out.parent.mkdir(parents=True, exist_ok=True)
    done = done_jobs(out)
    jobs = []
    for k, rule in spec:
        gain, mult = resolve_gain(k, rule, table)
        for s in seeds_from(a.seeds):
            if (k, rule, s) not in done:
                jobs.append((a.exp, k, rule, s, gain, mult, commit, dirty, vers))
    print(f'{a.exp}: {len(spec)} arm(s), {len(jobs)} job(s) to run, {len(done)} already done', flush=True)
    if not jobs:
        return

    def write(row):
        with out.open('a') as f:
            f.write(json.dumps(row, default=float) + '\n')
        print(f'  {row["arm"]:50s} {row["gain_rule"]:10s} seed {row["seed"]:3d}  accuracy {row["accuracy"]:.3f}'
              f'  ({row["seconds"]:.0f} s)', flush=True)

    # Warm-up: one job of each mode in the main process, so Cython compiles once.
    warm, rest = [], []
    seen_modes = set()
    for j in jobs:
        mode = SP.parse(j[1])[2]
        (warm if mode not in seen_modes else rest).append(j)
        seen_modes.add(mode)
    t0 = time.time()
    for j in warm:
        write(run_job(j))
    with Pool(a.workers) as pool:
        for row in pool.imap_unordered(run_job, rest):
            write(row)
    print(f'done in {(time.time() - t0) / 60:.1f} min -> {out}')


if __name__ == '__main__':
    main()
