#!/usr/bin/env python3
"""Checks that the revision code leaves every published result untouched.

The December 2026 revision adds options to snnlib, such as new control wirings, new
stimuli and extra metrics. Each new option has a default that keeps the old behavior. This
script tests that promise in two ways.

1. Hashes. We hash the wirings of the three published topologies (seeds 0 to 4),
   the channel maps and the rate maps of the five songs. The reference values in
   reference_hashes.json were written with the code of commit ad98603, the last
   one before the revision touched snnlib.
2. Re-runs. We run published experiments again and compare them, number by
   number, with the stored outputs of phase 04. Two of the runs switch on the
   new extended metrics. Their published fields must not move either.

Usage:
    python 06-deployment/check_backward_compat.py                    # everything (about 5 min)
    python 06-deployment/check_backward_compat.py --hashes           # hashes only (seconds)
    python 06-deployment/check_backward_compat.py --write-reference  # only with the old code
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
REFERENCE = Path(__file__).resolve().parent / 'reference_hashes.json'
GREEN, RED, RESET = '\033[92m', '\033[91m', '\033[0m'

# Fields of E.experiment() that the published JSON files store.
PUBLISHED_FIELDS = ['accuracy', 'pair_accuracy', 'input_accuracy', 'test_spikes',
                    'mean_rate_hz', 'spikes_per_correct', 'selectivity', 'coverage_pct',
                    'propagation_ratio', 'mean_dw', 'weight_drift', 'convergence_curve',
                    'accuracy_vs_window', 'n_train', 'n_test']

# (arm, seed, extended metrics on?)
RERUNS = [('connectome_static', 0, False), ('connectome_static', 0, True),
          ('connectome_stdp', 0, False), ('connectome_stdp', 0, True),
          ('configuration_stdp', 1, False)]


def _digest(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode())
        h.update(str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def current_hashes():
    from snnlib import audio as A, graph
    C = graph.load()
    out = {}
    for topo in ['connectome', 'configuration', 'er']:
        for s in range(5):
            w = C.wiring(topo, s)
            out[f'wiring|{topo}|{s}'] = _digest(*[x for p in sorted(w) for x in w[p]])
    for mode in ['subtype', 'subtype_inverted', 'root_id']:
        out[f'channel_map|{mode}'] = _digest(C.channel_map(A.N_CHANNELS, mode=mode))
    out['channel_map|random|3'] = _digest(C.channel_map(A.N_CHANNELS, mode='random', seed=3))
    for ipi in [25, 35, 45, 55, 65]:
        for seed in [0, 10_001]:
            out[f'song_rates|{ipi}|{seed}'] = _digest(A.song_rates(ipi, jitter_seed=seed, jitter_ms=2.0))
    return out


def check_hashes():
    ref = json.loads(REFERENCE.read_text())
    now = current_hashes()
    bad = [k for k in ref if now.get(k) != ref[k]]
    for k in ref:
        print(f'{RED + " FAIL " if k in bad else GREEN + "  OK  "}{RESET}{k}')
    return not bad


def _published():
    out = {}
    for f in ['results.json', 'extra_seeds.json']:
        for r in json.loads((ROOT / '04-modeling' / 'outputs' / f).read_text()):
            out.setdefault((r['arm'], r['seed']), r)
    return out


def check_reruns():
    from snnlib import evaluation as E, graph
    C = graph.load()
    op = json.loads((ROOT / '03-data-preparation' / 'outputs' / 'operating_point.json').read_text())
    ref = _published()
    ok = True
    for arm, seed, extended in RERUNS:
        cfg = op['arms'][arm]
        kw = dict(extended=True) if extended else {}
        r = E.experiment(C, topology=cfg['topology'], stdp=cfg['stdp'], wta=cfg['stdp'], seed=seed,
                         n_train=20, n_test=20,
                         params={'w_input': cfg['w_input'], 'wta_inh': op['wta_inh']}, **kw)
        new = json.loads(json.dumps({k: r[k] for k in PUBLISHED_FIELDS}, default=float))
        old = {k: ref[(arm, seed)][k] for k in PUBLISHED_FIELDS}
        diff = [k for k in PUBLISHED_FIELDS if new[k] != old[k]]
        label = f'{arm} seed {seed}' + (' (extended metrics)' if extended else '')
        if diff:
            ok = False
            print(f'{RED} FAIL {RESET}{label}: {", ".join(diff)} differ')
        else:
            print(f'{GREEN}  OK  {RESET}{label}: accuracy {new["accuracy"]}, identical to the stored run')
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--hashes', action='store_true', help='check the hashes only')
    ap.add_argument('--write-reference', action='store_true',
                    help='write reference_hashes.json (run it only with the pre-revision code)')
    a = ap.parse_args()
    if a.write_reference:
        REFERENCE.write_text(json.dumps(current_hashes(), indent=1) + '\n')
        print(f'wrote {REFERENCE}')
        return
    print('\n--- Hashes of wirings, channel maps and stimuli ---')
    ok = check_hashes()
    if not a.hashes:
        print('\n--- Published runs, simulated again ---')
        ok = check_reruns() and ok
    print(f'\n{GREEN}All checks passed{RESET}' if ok else f'\n{RED}Backward compatibility is broken{RESET}')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
