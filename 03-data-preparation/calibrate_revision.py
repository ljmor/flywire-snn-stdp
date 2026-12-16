"""Operating point of the arms added in the 2027 revision.

The rule is the one of calibrate.py. A bisection on the input gain w_input
brings each arm to a mean rate of 10 Hz, within 5%, averaged over seeds 0 to 4.
Two things can differ by task, and both were fixed in the preregistration
(05-evaluation/preregistration.md). The songs are the ones of the task. The rate
is measured over the whole presentation in the original task, as before, and
over the read window in the new tasks (250 ms for interval4, 500 ms for
interval_rand), because their pulses end early and silence would otherwise
count. If 40 nA is not enough, the search tries again up to 80 nA.

The published calibration (outputs/operating_point.json) is not touched. This
script writes outputs/operating_point_revision.json, one entry per arm key
(see 04-modeling/revision_specs.py), and can copy the six published arms into
it so that every gain is read from one place.

Usage:
    python calibrate_revision.py --import-published
    python calibrate_revision.py --experiment e3_main --workers 5
    python calibrate_revision.py --arms "original|connectome_shuffled_weights|static|subtype"
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

PHASE_DIR = Path(__file__).resolve().parent
ROOT = PHASE_DIR.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / '04-modeling'))
import revision_specs as SP  # noqa: E402
from snnlib import calibration as CAL, graph  # noqa: E402

OUT = PHASE_DIR / 'outputs' / 'operating_point_revision.json'
_C = None


def _graph():
    global _C
    if _C is None:
        _C = graph.load()
    return _C


def calibrate(k, seeds):
    C = _graph()
    task, wiring, mode, mapping = SP.parse(k)
    stdp, wta = SP.MODES[mode]
    common = dict(params={'wta_inh': SP.WTA_INH}, stimulus=SP.TASKS[task],
                  window_ms=SP.CALIBRATION_WINDOW_MS[task], map_mode=mapping)
    t0 = time.time()
    w, rate, ok = CAL.tune_w_input(C, wiring, stdp, wta, SP.TARGET_HZ, seeds=tuple(seeds),
                                   retry_hi=80.0, **common)
    per_seed = [CAL.mean_rate(C, wiring, stdp, wta, w, s, split=True, **common) for s in seeds]
    rates = [r['rate'] for r in per_seed]
    return k, dict(task=task, wiring=wiring, mode=mode, mapping=mapping, w_input=float(w),
                   rate=float(np.mean(rates)), rate_sd=float(np.std(rates)),
                   input_rate=float(np.mean([r['input_rate'] for r in per_seed])),
                   readout_rate=float(np.mean([r['readout_rate'] for r in per_seed])),
                   converged=bool(ok), target_hz=SP.TARGET_HZ, wta_inh=SP.WTA_INH,
                   window_ms=SP.CALIBRATION_WINDOW_MS[task], seeds=list(seeds),
                   seconds=round(time.time() - t0, 1), source='calibrate_revision.py')


def import_published():
    op = json.loads((PHASE_DIR / 'outputs' / 'operating_point.json').read_text())
    out = {}
    for name, cfg in op['arms'].items():
        mode = 'stdp' if cfg['stdp'] else 'static'
        k = SP.key('original', cfg['topology'], mode)
        out[k] = dict(task='original', wiring=cfg['topology'], mode=mode, mapping='subtype',
                      w_input=cfg['w_input'], rate=cfg['rate'], rate_sd=cfg['rate_sd'],
                      converged=cfg['converged'], target_hz=op['target_hz'], wta_inh=op['wta_inh'],
                      window_ms=None, seeds=op['seeds'], source='operating_point.json')
    return out


def _run(job):
    return calibrate(*job)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--import-published', action='store_true')
    ap.add_argument('--experiment', help='calibrate every arm of this experiment that needs its own gain')
    ap.add_argument('--arms', nargs='*', default=[])
    ap.add_argument('--seeds', default='0,1,2,3,4')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--out', default=str(OUT))
    ap.add_argument('--force', action='store_true', help='calibrate again arms that already have an entry')
    a = ap.parse_args()
    out = Path(a.out)
    table = json.loads(out.read_text()) if out.exists() else {}
    if a.import_published:
        table.update(import_published())
    arms = list(a.arms) + (SP.arms_to_calibrate(a.experiment) if a.experiment else [])
    arms = [k for k in dict.fromkeys(arms) if a.force or k not in table]
    seeds = [int(s) for s in a.seeds.split(',')]
    if arms:
        print(f'Calibrating {len(arms)} arm(s) to {SP.TARGET_HZ} Hz, seeds {seeds}', flush=True)
        with Pool(min(a.workers, len(arms))) as pool:
            for k, entry in pool.imap_unordered(_run, [(k, seeds) for k in arms]):
                table[k] = entry
                print(f'  {k:55s} w_input={entry["w_input"]:7.3f} nA  rate={entry["rate"]:5.2f}'
                      f'±{entry["rate_sd"]:.2f} Hz  converged={entry["converged"]}  ({entry["seconds"]:.0f} s)', flush=True)
                out.parent.mkdir(exist_ok=True)
                out.write_text(json.dumps(dict(sorted(table.items())), indent=1) + '\n')
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(dict(sorted(table.items())), indent=1) + '\n')
    print(f'{len(table)} arm(s) in {out}')


if __name__ == '__main__':
    main()
