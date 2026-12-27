#!/usr/bin/env python3
"""Checks what each wiring keeps from the connectome.

For every topology and a few seeds it checks the number of connections of each
polarity, the degrees, the sign of each neuron's outputs and the weights of the
excitatory connections that leave the input layer. The last one is the detail
that the December 2026 revision brought up. The connectome gives those connections a
mean weight of 0.53, and the published controls about 0.95 on the seeds 0 to 4
that this script uses (0.96 on seeds 15 to 94).

It prints one table and exits with code 1 if a property that must hold does not.

Usage:
    python 06-deployment/check_wirings.py            # seeds 0 to 4
    python 06-deployment/check_wirings.py --seeds 15-94
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from snnlib import graph  # noqa: E402

TOPOLOGIES = ['connectome', 'connectome_shuffled_weights', 'configuration',
              'configuration_tied_weights', 'er', 'er_dale']
GREEN, RED, RESET = '\033[92m', '\033[91m', '\033[0m'


def seeds_from(text):
    if '-' in text:
        a, b = text.split('-')
        return list(range(int(a), int(b) + 1))
    return [int(s) for s in text.split(',')]


def describe(C, w):
    """Measures of one wiring {polarity: (pre, post, weights)}."""
    pre_all = np.concatenate([w[p][0] for p in w])
    post_all = np.concatenate([w[p][1] for p in w])
    signs = {}
    for p in w:
        for i in np.unique(w[p][0]):
            signs.setdefault(int(i), set()).add(p)
    pre, post, wt = w['Excitatory']
    from_input = C.is_input[pre]
    return dict(
        n={p: len(w[p][0]) for p in w},
        out_degree=np.bincount(pre_all, minlength=C.N),
        in_degree=np.bincount(post_all, minlength=C.N),
        mixed_sign_neurons=sum(len(s) > 1 for s in signs.values()),
        input_exc_mean_w=float(wt[from_input].mean()) if from_input.any() else float('nan'),
        input_exc_n=int(from_input.sum()),
        rest_exc_mean_w=float(wt[~from_input].mean()),
        edges={p: set(zip(w[p][0].tolist(), w[p][1].tolist())) for p in w},
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seeds', default='0-4')
    seeds = seeds_from(ap.parse_args().seeds)
    C = graph.load()
    K = describe(C, C.wiring('connectome'))
    failures = []
    rows = {t: [] for t in TOPOLOGIES}
    for s in seeds:
        d = {}
        for t in TOPOLOGIES:
            d[t] = describe(C, C.wiring(t, s))
            if t == 'configuration_tied_weights':
                fb = sum(C.tied_weights_fallbacks.values())   # connections that took a pooled weight
        for t in TOPOLOGIES:
            x = d[t]
            if x['n'] != K['n']:
                failures.append(f'{t} seed {s}: connections per polarity {x["n"]} != {K["n"]}')
            rows[t].append((x['input_exc_mean_w'], x['rest_exc_mean_w'], x['input_exc_n'],
                            x['mixed_sign_neurons'],
                            np.corrcoef(x['out_degree'], K['out_degree'])[0, 1],
                            np.corrcoef(x['in_degree'], K['in_degree'])[0, 1],
                            fb if t == 'configuration_tied_weights' else 0))
        if d['connectome_shuffled_weights']['edges'] != K['edges']:
            failures.append(f'connectome_shuffled_weights seed {s}: connections differ from the connectome')
        if d['configuration_tied_weights']['edges'] != d['configuration']['edges']:
            failures.append(f'configuration_tied_weights seed {s}: connections differ from configuration')
        if d['er_dale']['mixed_sign_neurons'] != 0:
            failures.append(f'er_dale seed {s}: {d["er_dale"]["mixed_sign_neurons"]} neurons send two signs')
        if d['connectome_shuffled_weights']['mixed_sign_neurons'] != K['mixed_sign_neurons']:
            failures.append(f'connectome_shuffled_weights seed {s}: signs per neuron changed')

    print(f'Seeds {seeds[0]} to {seeds[-1]} ({len(seeds)}). Means over seeds.\n')
    head = (f'{"topology":30s}{"w exc from input":>18s}{"w exc rest":>12s}{"n exc from input":>18s}'
            f'{"mixed-sign neurons":>20s}{"r out-degree":>14s}{"r in-degree":>13s}{"fallback w":>12s}')
    print(head)
    print(f'{"connectome":30s}{K["input_exc_mean_w"]:18.3f}{K["rest_exc_mean_w"]:12.3f}{K["input_exc_n"]:18d}'
          f'{K["mixed_sign_neurons"]:20d}{1:14.4f}{1:13.4f}{0:12d}')
    for t in TOPOLOGIES[1:]:
        a = np.array(rows[t], float).mean(axis=0)
        print(f'{t:30s}{a[0]:18.3f}{a[1]:12.3f}{a[2]:18.1f}{a[3]:20.1f}{a[4]:14.4f}{a[5]:13.4f}{a[6]:12.1f}')
    print()
    for f in failures:
        print(f'{RED} FAIL {RESET}{f}')
    if failures:
        sys.exit(1)
    print(f'{GREEN}All structural checks passed{RESET}')


if __name__ == '__main__':
    main()
