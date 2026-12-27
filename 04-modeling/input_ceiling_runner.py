"""Input-only ceiling of the December 2026 revision, read the way the networks are read.

For each task, input gain and seed it runs evaluation.input_ceiling(): the
input layer alone, as LIF neurons driven with that gain, read over every
integration window. The gains are the ones the arms of that task use, taken
from 03-data-preparation/outputs/operating_point_revision.json, or given by
hand. Results go to outputs/revision/ceiling_<task>.jsonl, one line per
(gain, seed). Jobs already in the file are skipped.

Usage:
    python input_ceiling_runner.py --task original --seeds 0-94 --workers 7
    python input_ceiling_runner.py --task interval4 --gains 15.075,33.79 --seeds 15-94
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

PHASE_DIR = Path(__file__).resolve().parent
ROOT = PHASE_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(PHASE_DIR))
import revision_specs as SP  # noqa: E402
from revision_runner import OPERATING_POINT, OUT_DIR, git_state, seeds_from  # noqa: E402

_C = None


def gains_of_task(task):
    """Every gain that a confirmatory arm of the task uses, with the published mapping.

    That is each calibrated gain and, once the tuning runs have picked them, the
    best gains of the matched optimization. The other tuning gains are left out,
    because no claim rests on them.
    """
    table = json.loads(OPERATING_POINT.read_text())
    gains = set()
    for k, entry in table.items():
        parts = k.split('|')
        if parts[0] == task and parts[3] == 'subtype':
            gains.add(round(float(entry['w_input']), 6))
    return sorted(gains)


def run_job(job):
    global _C
    from snnlib import evaluation as E, graph
    if _C is None:
        _C = graph.load()
    task, gain, seed, commit = job
    t0 = time.time()
    r = E.input_ceiling(_C, gain, seed, stimulus=SP.TASKS[task])
    r.update(task=task, git_commit=commit, seconds=round(time.time() - t0, 1))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--task', required=True, choices=list(SP.TASKS))
    ap.add_argument('--gains', help='comma-separated gains in nA (default: every gain of the task)')
    ap.add_argument('--seeds', required=True)
    ap.add_argument('--workers', type=int, default=6)
    ap.add_argument('--out')
    ap.add_argument('--allow-dirty', action='store_true')
    a = ap.parse_args()
    commit, dirty = git_state()
    if dirty and not a.allow_dirty:
        sys.exit('Uncommitted changes in snnlib/ or the phase folders. Commit first (or use --allow-dirty for a test).')
    gains = [float(g) for g in a.gains.split(',')] if a.gains else gains_of_task(a.task)
    out = Path(a.out) if a.out else OUT_DIR / f'ceiling_{a.task}.jsonl'
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((round(r['w_input'], 6), r['seed']))
    jobs = [(a.task, g, s, commit) for g in gains for s in seeds_from(a.seeds) if (round(g, 6), s) not in done]
    print(f'ceiling {a.task}: {len(gains)} gain(s), {len(jobs)} job(s) to run', flush=True)
    t0 = time.time()
    with Pool(a.workers) as pool:
        for r in pool.imap_unordered(run_job, jobs):
            with out.open('a') as f:
                f.write(json.dumps(r, default=float) + '\n')
            print(f'  gain {r["w_input"]:8.3f}  seed {r["seed"]:3d}  LIF 250 ms {r["lif_accuracy_vs_window"][250]:.3f}', flush=True)
    print(f'done in {(time.time() - t0) / 60:.1f} min -> {out}')


if __name__ == '__main__':
    main()
