"""Experiment E3, step 1: the stimulus check that comes before any network.

E3 asks whether the networks read the interval between pulses. That question
only makes sense if the new songs differ in nothing else. This script checks
them with no network at all, on the confirmatory seeds 15 to 94, using the
same training and test songs that the network runs will use. The five checks
and their thresholds were fixed in 05-evaluation/preregistration.md.

1. The expected number of input spikes in the read window differs by less
   than 2% between classes.
2. The peak rate differs by less than 1% between classes.
3. Every pulse, filter tails included, ends inside the read window. A song has
   ended when no channel is more than 1% of its peak above the spontaneous rate.
   The envelope step leaves a short echo of the first pulse in about the last 4.5 ms
   of every 500 ms sound (see envelope_echo below). It is not a pulse and the
   check ignores it, but its length and height are reported.
4. The Poisson ceiling at the read window has a mean of 0.26 or less, both
   for the readout on the 123 input neurons and for the total count alone.
5. A linear readout on the input spikes of the whole layer, counted in 25
   time bins of the read window, reaches 0.90 or more. This one shows that the
   interval is there to be read.

The networks run only if both new tasks pass. The script also measures the
published songs and the songs with one pulse strength and full-length trains
(omar_level), for comparison.

Output: outputs/revision/e3_stimulus_check.json and
docs/figures/04-revision-interval-stimuli.png.

Usage:
    python e3_stimulus_check.py --workers 8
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
sys.path.insert(0, str(PHASE_DIR))
import revision_specs as SP  # noqa: E402
from revision_runner import OUT_DIR, seeds_from  # noqa: E402

TASKS = ['original', 'omar_level', 'interval4', 'interval_rand']
GATED = ['interval4', 'interval_rand']
N_BINS = 25
END_FRACTION = 0.01
ECHO_MAX_MS = 5.0


def song_end(rates, sr, min_rate):
    """End of the last pulse, in ms, and the echo at the end of the sound.

    audio.envelope() takes the Hilbert transform with the FFT, which treats the
    500 ms sound as periodic. The onset of the first pulse, at time zero, then
    leaks into the last few milliseconds of the sound. Every song starts with a
    pulse at time zero, and the songs of one repetition share its jitter, so the
    echo is the same for all classes and carries no class information. When the
    sound ends above threshold, we drop the stretches that start in its last
    ECHO_MAX_MS. Everything before them counts as song.
    """
    excess = (rates - min_rate).max(axis=0)
    above = excess > END_FRACTION * (rates.max() - min_rate)
    edges = np.diff(np.r_[0, above.astype(int), 0])
    starts, ends = list(np.flatnonzero(edges == 1)), list(np.flatnonzero(edges == -1))
    echo_ms, echo_height = 0.0, 0.0
    limit = len(above) - ECHO_MAX_MS / 1000 * sr
    if ends and ends[-1] == len(above):
        first = len(starts)
        while first > 0 and starts[first - 1] >= limit:
            first -= 1
        if first < len(starts):
            echo_ms = (len(above) - starts[first]) / sr * 1000
            echo_height = float(excess[starts[first]:].max() / (rates.max() - min_rate))
            starts, ends = starts[:first], ends[:first]
    end_ms = ends[-1] / sr * 1000 if ends else 0.0
    return float(end_ms), float(echo_ms), echo_height


def per_seed(job):
    """All the measures of one task and one seed, on its 100 training and 100 test songs."""
    task, seed = job
    from snnlib import audio as A, evaluation as E, graph
    C = graph.load()
    mapping = C.channel_map(A.N_CHANNELS)
    neurons_per_channel = np.bincount(mapping, minlength=A.N_CHANNELS)
    width = SP.READ_WINDOW_MS[task]
    n_read = int(round(width / 1000 * A.SR))
    stim = E.Stimuli(E.IPIS, stimulus=SP.TASKS[task])
    out = dict(task=task, seed=seed)
    sets = {}
    for name, base, order in [('train', seed * 10_000, seed), ('test', seed * 10_000 + 5_000, seed + 1)]:
        I, T, V, y, _ = E.build_sequence(stim, mapping, 20, base, order)
        clipped = [(t0, t0 + width) for t0, _ in V]
        from snnlib.network import counts_per_window
        counts = counts_per_window(T, I, clipped, C.N_input)
        edges = np.linspace(0, width, N_BINS + 1)
        bins = np.array([[((T >= t0 + a) & (T < t0 + b)).sum() for a, b in zip(edges[:-1], edges[1:])]
                         for t0, _ in V], float)
        sets[name] = (counts, bins, y)
        if name == 'test':
            expected, peak, end, echo = [], [], [], []
            for f, r in E._plan(stim, 20, order):
                rates = stim.rates(f, base + r)
                expected.append(float((rates[:, :n_read].sum(axis=1) / A.SR * neurons_per_channel).sum()))
                peak.append(float(rates.max()))
                e_ms, echo_ms, echo_h = song_end(rates, A.SR, A.MIN_RATE)
                end.append(e_ms)
                echo.append((echo_ms, echo_h))
            out['by_class'] = {int(c): dict(expected_spikes=float(np.mean([e for e, yy in zip(expected, y) if yy == c])),
                                            peak_rate=float(np.mean([p for p, yy in zip(peak, y) if yy == c])),
                                            end_ms_max=float(np.max([e for e, yy in zip(end, y) if yy == c])))
                               for c in E.IPIS}
            out['envelope_echo'] = dict(ms_max=float(max(e for e, _ in echo)),
                                        relative_height_max=float(max(h for _, h in echo)))
    (ctr, btr, ytr), (cte, bte, yte) = sets['train'], sets['test']
    one = lambda X: X.sum(axis=1, keepdims=True)
    out['ceiling_123'] = E._accuracy(ctr, ytr, cte, yte)
    out['ceiling_total'] = E._accuracy(one(ctr), ytr, one(cte), yte)
    out['temporal_25_bins'] = E._accuracy(btr, ytr, bte, yte)
    return out


def summarize(rows):
    res = {}
    for task in TASKS:
        rs = [r for r in rows if r['task'] == task]
        if not rs:
            continue
        classes = sorted(rs[0]['by_class'], key=int)
        exp = {c: float(np.mean([r['by_class'][c]['expected_spikes'] for r in rs])) for c in classes}
        peak = {c: float(np.mean([r['by_class'][c]['peak_rate'] for r in rs])) for c in classes}
        end = {c: float(np.max([r['by_class'][c]['end_ms_max'] for r in rs])) for c in classes}
        spread = lambda d: (max(d.values()) - min(d.values())) / float(np.mean(list(d.values())))
        acc = {k: (float(np.mean([r[k] for r in rs])), float(np.std([r[k] for r in rs], ddof=1)))
               for k in ['ceiling_123', 'ceiling_total', 'temporal_25_bins']}
        width = SP.READ_WINDOW_MS[task]
        checks = {'1_expected_spikes_spread_below_2pct': spread(exp) < 0.02,
                  '2_peak_rate_spread_below_1pct': spread(peak) < 0.01,
                  '3_all_pulses_end_inside_window': max(end.values()) < width,
                  '4_poisson_ceiling_at_most_0.26': acc['ceiling_123'][0] <= 0.26 and acc['ceiling_total'][0] <= 0.26,
                  '5_temporal_readout_at_least_0.90': acc['temporal_25_bins'][0] >= 0.90}
        echo = dict(ms_max=float(max(r['envelope_echo']['ms_max'] for r in rs)),
                    relative_height_max=float(max(r['envelope_echo']['relative_height_max'] for r in rs)))
        res[task] = dict(read_window_ms=width, n_seeds=len(rs), envelope_echo=echo, expected_spikes=exp,
                         expected_spikes_spread=spread(exp), peak_rate=peak, peak_rate_spread=spread(peak),
                         end_ms_max=end, accuracy={k: dict(mean=m, sd=s) for k, (m, s) in acc.items()},
                         checks=checks, passed=all(checks.values()) if task in GATED else None)
    return res


def figure(path):
    import matplotlib.pyplot as plt
    from snnlib import audio as A, graph
    C = graph.load()
    npc = np.bincount(C.channel_map(A.N_CHANNELS), minlength=A.N_CHANNELS)
    plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 150, 'savefig.bbox': 'tight',
                         'axes.titleweight': 'bold', 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False})
    colors = dict(zip([25, 35, 45, 55, 65], ['#1F6F8B', '#2E8B6F', '#8C8C8C', '#D08C2B', '#C0492B']))
    titles = {'original': 'Published songs: same mean rate, stronger pulses when slower',
              'interval4': 'interval4: four pulses of equal strength',
              'interval_rand': 'interval_rand: 3 to 7 pulses of equal strength (one draw shown)'}
    fig, axes = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
    seed = 15 * 10_000 + 5_000
    for ax, task in zip(axes, titles):
        for ipi in [25, 35, 45, 55, 65]:
            kw = SP.TASKS[task] or {}
            rates = A.song_rates(ipi, jitter_seed=seed, jitter_ms=2.0, **kw)
            pop = (rates * npc[:, None]).sum(axis=0) / 1000.0
            t = np.arange(rates.shape[1]) / A.SR * 1000
            ax.plot(t[::20], pop[::20], color=colors[ipi], lw=1.1, label=f'{ipi} ms')
        ax.axvline(SP.READ_WINDOW_MS[task], color='k', ls=':', lw=1)
        ax.set_title(titles[task], fontsize=10, loc='left')
        ax.set_ylabel('Input drive\n(kHz, whole layer)')
    axes[0].legend(title='Interval', ncol=5, fontsize=8, title_fontsize=8, frameon=False, loc='upper right')
    axes[-1].set_xlabel('Time from song onset (ms). Dotted line: end of the read window')
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--seeds', default='15-94')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', default=str(OUT_DIR / 'e3_stimulus_check.json'))
    ap.add_argument('--no-figure', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    jobs = [(task, s) for task in TASKS for s in seeds_from(a.seeds)]
    with Pool(a.workers) as pool:
        rows = pool.map(per_seed, jobs)
    res = summarize(rows)
    for task, r in res.items():
        print(f'\n{task} (read window {r["read_window_ms"]:.0f} ms, {r["n_seeds"]} seeds)')
        print(f'  expected input spikes by class: ' + ', '.join(f'{c}: {v:.0f}' for c, v in r['expected_spikes'].items())
              + f'  (spread {100 * r["expected_spikes_spread"]:.2f}%)')
        print(f'  peak rate by class (Hz): ' + ', '.join(f'{c}: {v:.1f}' for c, v in r['peak_rate'].items())
              + f'  (spread {100 * r["peak_rate_spread"]:.2f}%)')
        print(f'  latest end of a song (ms): ' + ', '.join(f'{c}: {v:.0f}' for c, v in r['end_ms_max'].items())
              + f'  (echo at the end of the sound: {r["envelope_echo"]["ms_max"]:.1f} ms,'
              f' up to {100 * r["envelope_echo"]["relative_height_max"]:.0f}% of the peak)')
        for k, v in r['accuracy'].items():
            print(f'  {k:18s} {v["mean"]:.3f} ± {v["sd"]:.3f}')
        if r['passed'] is not None:
            for k, ok in r['checks'].items():
                print(f'  {"pass" if ok else "FAIL"}  {k}')
            print(f'  GATE {"PASSED" if r["passed"] else "FAILED"}')
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(dict(seeds=a.seeds, summary=res, per_seed=rows), indent=1) + '\n')
    if not a.no_figure:
        from snnlib import FIGURES
        figure(FIGURES / '04-revision-interval-stimuli.png')
    print(f'\nsaved {out} ({(time.time() - t0) / 60:.1f} min)')


if __name__ == '__main__':
    main()
