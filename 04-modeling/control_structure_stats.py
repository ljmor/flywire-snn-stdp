"""Structure of the control wirings over many realizations (December 2026 revision).

The published table of structure (phase 02 results, Section 9) described one
realization of each control, the one of seed 0. Here we measure every
realization the confirmatory analysis used, seeds 15 to 94, and give the mean
and the standard deviation. The measures are those of phase 02:

  density, reciprocity          on the directed graph
  mean clustering               on the undirected graph
  Louvain communities and Q     on the undirected graph, with the random seed of
                                the method fixed to 42 (Blondel et al., 2008)
  out-degree correlation        with the out-degrees of the connectome

Two more columns say what each control keeps of the input layer and of Dale's
principle:

  mixed-sign neurons            neurons that send connections of more than one
                                polarity (zero in the connectome)
  excitatory edges out of input excitatory connections that leave the 123 input
                                neurons

The connectome is one graph. connectome_shuffled_weights shares its edges, and
configuration_tied_weights shares the edges of configuration in every seed, so
neither needs its own row. No network is simulated.

Usage:
    python control_structure_stats.py --workers 4
"""
from __future__ import annotations

import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import networkx as nx
import numpy as np

PHASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PHASE_DIR.parent))
from snnlib import graph  # noqa: E402

SEEDS = list(range(15, 95))
WIRINGS = ['configuration', 'er', 'er_dale']
OUT = PHASE_DIR / 'outputs' / 'revision' / 'control_structure.json'
METRICS = ['edges', 'density', 'reciprocity', 'clustering', 'modularity', 'communities',
           'out_degree_corr', 'mixed_sign_neurons', 'excitatory_edges_from_input']
_C = None


def _graph():
    global _C
    if _C is None:
        _C = graph.load()
    return _C


def measure(job):
    topology, seed = job
    C = _graph()
    w = C.wiring(topology, seed=seed)
    pre = np.concatenate([v[0] for v in w.values()])
    post = np.concatenate([v[1] for v in w.values()])
    g = nx.DiGraph()
    g.add_nodes_from(range(C.N))
    g.add_edges_from(zip(pre.tolist(), post.tolist()))
    gu = g.to_undirected()
    communities = nx.community.louvain_communities(gu, seed=42)
    senders = [set(v[0].tolist()) for v in w.values()]
    n_sign = np.zeros(C.N, int)
    for s in senders:
        n_sign[list(s)] += 1
    exc_pre = w['Excitatory'][0]
    return dict(
        topology=topology, seed=seed, edges=g.number_of_edges(), density=nx.density(g),
        reciprocity=nx.reciprocity(g), clustering=nx.average_clustering(gu),
        modularity=nx.community.modularity(gu, communities), communities=len(communities),
        out_degree_corr=float(np.corrcoef(np.bincount(C.pre, minlength=C.N),
                                          np.bincount(pre, minlength=C.N))[0, 1]),
        mixed_sign_neurons=int((n_sign > 1).sum()),
        excitatory_edges_from_input=int(C.is_input[exc_pre].sum()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    jobs = [('connectome', 0)] + [(t, s) for t in WIRINGS for s in SEEDS]
    with Pool(a.workers) as pool:
        rows = pool.map(measure, jobs)
    summary = {}
    for t in ['connectome'] + WIRINGS:
        rs = [r for r in rows if r['topology'] == t]
        summary[t] = {m: dict(mean=float(np.mean([r[m] for r in rs])),
                              sd=float(np.std([r[m] for r in rs], ddof=1)) if len(rs) > 1 else 0.0)
                      for m in METRICS}
        summary[t]['n_realizations'] = len(rs)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(dict(seeds=SEEDS, louvain_seed=42, summary=summary, runs=rows),
                              indent=1) + '\n')
    print(f'{"":30s}' + ''.join(f'{m[:12]:>14s}' for m in METRICS))
    for t, s in summary.items():
        print(f'{t:30s}' + ''.join(f'{s[m]["mean"]:9.4f}±{s[m]["sd"]:<5.3f}'[:14].rjust(14) for m in METRICS))
    print(f'-> {OUT.relative_to(PHASE_DIR.parent)}')


if __name__ == '__main__':
    main()
