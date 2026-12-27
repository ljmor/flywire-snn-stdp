"""The experiments of the December 2026 revision, written as data.

Everything here was fixed in 05-evaluation/preregistration.md before the runs.
An arm is a task, a wiring, a mode and a channel mapping. Its key, for example
'interval4|connectome|stdp|subtype', names it in the operating-point file
(03-data-preparation/outputs/operating_point_revision.json) and in the outputs
(04-modeling/outputs/revision/).

Tasks
  original       the published songs
  omar_level     every pulse at the same strength, trains as long as the sound.
                 Used only to check the input, where the pulse count gives the class away
  interval4      four pulses at the same strength. Only the spacing differs
  interval_rand  3 to 7 pulses at the same strength, drawn for each repetition and
                 shared by the five songs, so neither the count nor the length of
                 the song gives the class away

Modes
  static     no WTA, no STDP
  wta        WTA without STDP, with the input gain of the stdp arm of the same wiring
  wta_recal  WTA without STDP, with its own gain for 10 Hz
  stdp       STDP and WTA

Gain rules
  calibrated     the arm's own entry in the operating-point file
  from:<mode>    the gain of another mode of the same task, wiring and mapping
  x<m>           m times the calibrated gain (tuning runs of the matched optimization)
  best           the multiplier that won the tuning runs (see revision_runner.py --select-best)
"""
from __future__ import annotations

TASKS = {
    'original': None,
    'omar_level': {'level': 'fixed'},
    'interval4': {'level': 'fixed', 'n_pulses': 4},
    'interval_rand': {'level': 'fixed', 'n_pulses_range': (3, 7)},
}
# Window the readout uses for the main accuracy, and window over which the
# calibration measures the rate. None means the whole presentation (500 ms),
# which is what the published calibration did.
READ_WINDOW_MS = {'original': 250.0, 'omar_level': 250.0, 'interval4': 250.0, 'interval_rand': 500.0}
CALIBRATION_WINDOW_MS = {'original': None, 'omar_level': 250.0, 'interval4': 250.0, 'interval_rand': 500.0}

MODES = {'static': (False, False), 'wta': (False, True), 'wta_recal': (False, True), 'stdp': (True, True)}
WIRINGS = ['connectome', 'connectome_shuffled_weights', 'configuration',
           'configuration_tied_weights', 'er', 'er_dale']
TARGET_HZ = 10.0
WTA_INH = 0.6
SEEDS = {'calibration': range(0, 5), 'exploratory': range(0, 15),
         'confirmatory': range(15, 95), 'tuning': range(100, 110)}
MULTIPLIERS = (0.5, 0.75, 1.0, 1.5, 2.0)
# E1 starts lower, because in E3 the grid above stopped too early for one arm.
# An arm whose best multiplier lies at an end gets the next point beyond it
# (0.125 below, 3.0 above), down to 0.0625 or up to 4.0 (see the preregistration).
E1_MULTIPLIERS = (0.25, 0.375, 0.5, 0.75, 1.0, 1.5, 2.0)


def key(task, wiring, mode, mapping='subtype'):
    return f'{task}|{wiring}|{mode}|{mapping}'


def parse(k):
    task, wiring, mode, mapping = k.split('|')[:4]
    return task, wiring, mode, mapping


def _arms(task, wirings, modes, rule=None, mapping='subtype'):
    out = []
    for w in wirings:
        for m in modes:
            r = rule or ('from:stdp' if m == 'wta' else 'calibrated')
            out.append((key(task, w, m, mapping), r))
    return out


def _tuning(task, wirings, modes, multipliers=MULTIPLIERS):
    return [(key(task, w, m), f'x{x}') for w in wirings for m in modes for x in multipliers]


K, KS, F, FT, R, RD = WIRINGS
EXPERIMENTS = {
    # E3. Does the network read the interval?
    'e3_main': _arms('interval4', [K, F, R], ['static', 'stdp']) + _arms('interval4', [K, F], ['wta']),
    'e3_tuning': _tuning('interval4', [K, F], ['static', 'stdp']),
    'e3_best': _arms('interval4', [K, F], ['static', 'stdp'], rule='best'),
    'e3_rand': _arms('interval_rand', [K, F], ['static', 'stdp']),
    # Added after the confirmatory run, exploratory (see the deviations in the
    # preregistration). The connectome with STDP did best at 0.5, the lowest
    # multiplier of the grid, so the grid is extended downward for both STDP arms,
    # and then further down for the connectome alone, which was still improving.
    'e3_tuning_low': [(key('interval4', w, 'stdp'), f'x{x}') for w in [K, F] for x in (0.25, 0.375)]
                     + [(key('interval4', K, 'stdp'), f'x{x}') for x in (0.125, 0.1875)],
    # The best multiplier of the connectome over that whole grid, picked by the rule
    # written in the preregistration before the runs at 0.125 and 0.1875.
    'e3_low_check': [(key('interval4', K, 'stdp'), 'x0.25')],
    # E1. Wiring, weights, WTA and STDP, one at a time (original task)
    'e1': _arms('original', [K, KS, F, FT, R], ['static', 'wta', 'wta_recal', 'stdp']),
    # Three arms did best at 2.0, the top of the grid, so each one gets the next
    # point, 3.0, by the rule above. The connectome with STDP peaked inside the grid.
    # Both static arms then did best at 3.0, so they get 4.0, the last point allowed.
    'e1_tuning': _tuning('original', [K, F], ['static', 'stdp'], E1_MULTIPLIERS)
                 + [(key('original', w, m), 'x3.0') for w, m in [(K, 'static'), (F, 'static'), (F, 'stdp')]]
                 + [(key('original', w, 'static'), 'x4.0') for w in [K, F]],
    'e1_best': _arms('original', [K, F], ['static', 'stdp'], rule='best'),
    # E4 and E5, added after E1 with their own preregistration
    'e4': _arms('original', [K, F], ['static', 'stdp'], mapping='random'),
    'e5': _arms('original', [RD], ['static', 'stdp']),
    # Second round of the review (R2 in the preregistration). Rd with the WTA pool
    # and no STDP, at the gain of its STDP arm, like every other WTA-only arm
    'e5_wta': _arms('original', [RD], ['wta']),
}

# Arms that need their own calibration, per experiment.
def arms_to_calibrate(experiment):
    return sorted({k for k, rule in EXPERIMENTS[experiment] if rule == 'calibrated'})
