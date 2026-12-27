"""Accuracy-energy frontier with exact counts of synaptic events (December 2026 revision).

energy_frontier.py estimated the synaptic events of a spiking network from its
spikes and the MEAN out-degree of the network. It counted the 500 ms window by
doubling the 250 ms one, and it left out the WTA pool of the arms with
plasticity. This script repeats the same sweep and counts the events exactly:

  - each spike costs the out-degree of the neuron that fired it, in the wiring
    of that run;
  - the WTA pool is counted. Every circuit spike sends one event into the pool,
    and every pool spike costs the number of circuit neurons it inhibits;
  - every window is counted from its own spikes.

The input spikes that drive the input layer are still left out, as before. The
sweep also gains the configuration model with STDP, so the frontier now holds
the degree-preserving control. Arms, gains, seeds and windows are otherwise
those of energy_frontier.py, and its output stays as it was.

Runs go one per line to outputs/revision/energy_frontier_exact.jsonl, so an
interrupted sweep can be started again. The summary goes to
outputs/energy_frontier_exact.json. As a check, the accuracies of the three
published arms must equal those of outputs/energy_frontier.json, because the
simulations are the same.

Usage:
    python energy_frontier_exact.py --workers 4
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

PHASE_DIR = Path(__file__).resolve().parent
ROOT = PHASE_DIR.parent
sys.path.insert(0, str(ROOT))

SEEDS = [0, 1, 2]
WTA_INH = 0.6
FRACTIONS = [0.15, 0.25, 0.40, 0.60, 1.00]   # of the gain calibrated to 10 Hz
# (topology, stdp). The first three are the arms of energy_frontier.py.
ARMS = [('connectome', True), ('connectome', False), ('er', True), ('configuration', True)]
E_SYN_PJ = 23.6   # synaptic event on Loihi (Davies et al., 2018)

RUNS = PHASE_DIR / 'outputs' / 'revision' / 'energy_frontier_exact.jsonl'
SUMMARY = PHASE_DIR / 'outputs' / 'energy_frontier_exact.json'
PUBLISHED = PHASE_DIR / 'outputs' / 'energy_frontier.json'
OP = json.loads((ROOT / '03-data-preparation' / 'outputs' / 'operating_point.json').read_text())
_C = None


def _graph():
    global _C
    if _C is None:
        from snnlib import graph
        _C = graph.load()
    return _C


def git_state():
    def run(*cmd):
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    commit = run('git', 'rev-parse', '--short', 'HEAD')
    dirty = bool(run('git', 'status', '--porcelain', '--untracked-files=no', '--',
                     'snnlib', '03-data-preparation', '04-modeling'))
    return commit, dirty


def arm_name(topology, stdp):
    return f'{topology}_{"stdp" if stdp else "static"}'


def run_job(job):
    from snnlib import evaluation as E
    topology, stdp, frac, seed, commit, dirty = job
    w = OP['arms'][arm_name(topology, stdp)]['w_input'] * frac
    t0 = time.time()
    r = E.experiment(_graph(), topology=topology, stdp=stdp, wta=stdp, seed=seed,
                     n_train=20, n_test=20, params={'w_input': w, 'wta_inh': WTA_INH},
                     extended=True)
    keep = ['accuracy_vs_window', 'mean_rate_hz', 'test_spikes', 'n_test', 'main_window_ms',
            'test_spikes_vs_window', 'synaptic_events_per_inference_vs_window',
            'synaptic_events_circuit_per_inference_vs_window', 'wta_spikes_vs_window',
            'input_rate_hz', 'readout_rate_hz']
    row = dict(arm=arm_name(topology, stdp), topology=topology, stdp=stdp, frac=frac, seed=seed,
               w_input=w, wta_inh=WTA_INH, git_commit=commit, git_dirty=dirty,
               seconds=round(time.time() - t0, 1))
    row.update({k: r[k] for k in keep})
    return row


def done_jobs():
    if not RUNS.exists():
        return set()
    return {(r['arm'], r['frac'], r['seed'])
            for r in map(json.loads, filter(str.strip, RUNS.read_text().splitlines()))}


def summarize():
    """Means over the seeds for each arm, gain and window, plus the check against the old file."""
    from snnlib import graph
    C = graph.load()
    mean_degree = np.bincount(C.pre, minlength=C.N).mean()
    rows = [json.loads(line) for line in RUNS.read_text().splitlines() if line.strip()]
    points = []
    for topology, stdp in ARMS:
        for frac in FRACTIONS:
            runs = [r for r in rows if r['arm'] == arm_name(topology, stdp) and r['frac'] == frac]
            if len(runs) < len(SEEDS):
                continue
            for k in sorted(runs[0]['accuracy_vs_window'], key=float):
                v = float(k)
                acc = [r['accuracy_vs_window'][k] for r in runs]
                exact = [r['synaptic_events_per_inference_vs_window'][k] for r in runs]
                circuit = [r['synaptic_events_circuit_per_inference_vs_window'][k] for r in runs]
                spikes = [r['test_spikes_vs_window'][k] / r['n_test'] for r in runs]
                # the estimate of energy_frontier.py: 250 ms spikes scaled to the window,
                # times the mean out-degree of the connectome
                old = [r['test_spikes'] * (v / r['main_window_ms']) / r['n_test'] * mean_degree
                       for r in runs]
                ev = float(np.mean(exact))
                points.append(dict(
                    topology=topology, stdp=stdp, w_input=runs[0]['w_input'], frac=frac,
                    rate=float(np.mean([r['mean_rate_hz'] for r in runs])), window_ms=v,
                    accuracy=float(np.mean(acc)), accuracy_sd=float(np.std(acc)),
                    spikes=float(np.mean(spikes)), events=ev,
                    events_circuit=float(np.mean(circuit)), events_wta=ev - float(np.mean(circuit)),
                    events_old_estimate=float(np.mean(old)), energy_uj=ev * E_SYN_PJ / 1e6))
    SUMMARY.write_text(json.dumps(dict(
        e_syn_pj=E_SYN_PJ, seeds=SEEDS, fractions=FRACTIONS,
        note=('events are synaptic events per inference, counted exactly: each spike times '
              'the out-degree of its neuron, plus the WTA pool. events_old_estimate repeats the '
              'estimate of energy_frontier.py for comparison.'),
        points=points), indent=1, ensure_ascii=False) + '\n')
    old = {(p['topology'], p['stdp'], p['frac'], p['window_ms']): p['accuracy']
           for p in json.loads(PUBLISHED.read_text())['points']}
    diffs = [abs(p['accuracy'] - old[(p['topology'], p['stdp'], p['frac'], p['window_ms'])])
             for p in points if (p['topology'], p['stdp'], p['frac'], p['window_ms']) in old]
    print(f'{len(points)} points -> {SUMMARY.relative_to(ROOT)}')
    print(f'check against energy_frontier.json: {len(diffs)} shared points, '
          f'largest accuracy difference {max(diffs) if diffs else float("nan"):.2e}')
    return points


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--allow-dirty', action='store_true', help='only for tests')
    ap.add_argument('--summary-only', action='store_true')
    a = ap.parse_args()
    if not a.summary_only:
        commit, dirty = git_state()
        if dirty and not a.allow_dirty:
            sys.exit('Uncommitted changes in snnlib/ or the phase folders. Commit first.')
        RUNS.parent.mkdir(parents=True, exist_ok=True)
        done = done_jobs()
        jobs = [(t, s, f, seed, commit, dirty) for t, s in ARMS for f in FRACTIONS for seed in SEEDS
                if (arm_name(t, s), f, seed) not in done]
        print(f'{len(jobs)} job(s) to run, {len(done)} already done', flush=True)

        def write(row):
            with RUNS.open('a') as fh:
                fh.write(json.dumps(row, default=float) + '\n')
            best = max(row['accuracy_vs_window'].values())
            print(f'  {row["arm"]:20s} x{row["frac"]:.2f} seed {row["seed"]}  best accuracy {best:.3f}'
                  f'  ({row["seconds"]:.0f} s)', flush=True)

        # one job per mode first, in this process, so Brian2 compiles its code once
        warm = []
        for stdp in (False, True):
            j = next((j for j in jobs if j[1] == stdp), None)
            if j:
                warm.append(j)
        rest = [j for j in jobs if j not in warm]
        t0 = time.time()
        for j in warm:
            write(run_job(j))
        if rest:
            with Pool(a.workers) as pool:
                for row in pool.imap_unordered(run_job, rest):
                    write(row)
        print(f'runs done in {(time.time() - t0) / 60:.1f} min')
    summarize()


if __name__ == '__main__':
    main()
