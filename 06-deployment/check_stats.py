#!/usr/bin/env python3
"""Tests snnlib/stats.py against SciPy, statsmodels and the published numbers.

Each test compares one of our functions with an independent computation, such as
a SciPy test, a statsmodels routine, a hand-worked example or a figure that
phase 05 already reports. It exits with code 1 if any of them disagrees.

Usage:
    python 06-deployment/check_stats.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from snnlib import stats as S  # noqa: E402

GREEN, RED, RESET = '\033[92m', '\033[91m', '\033[0m'
failures = []


def check(name, condition):
    print(f'{GREEN + "  OK  " if condition else RED + " FAIL "}{RESET}{name}')
    if not condition:
        failures.append(name)


rng = np.random.default_rng(7)
a, b = rng.normal(0.80, 0.05, 40), rng.normal(0.76, 0.05, 40)

# paired() against scipy
r = S.paired(a, b)
ref = st.ttest_rel(a, b)
ci = st.ttest_1samp(a - b, 0).confidence_interval()
check('paired: t and p equal scipy.ttest_rel', np.isclose(r['t'], ref.statistic) and np.isclose(r['p'], ref.pvalue))
check('paired: 95% CI equals scipy', np.allclose(r['ci'], (ci.low, ci.high)))
check('paired: Wilcoxon p equals scipy', np.isclose(r['p_wilcoxon'], st.wilcoxon(a - b).pvalue))
check('paired: dz is mean over sd of the differences', np.isclose(r['dz'], (a - b).mean() / (a - b).std(ddof=1)))
check('paired: the bootstrap CI holds the mean', r['ci_bootstrap'][0] < r['mean'] < r['ci_bootstrap'][1])

# paired() aligns pandas Series on the seed
sa = pd.Series([0.9, 0.8, 0.7], index=[3, 1, 2])
sb = pd.Series([0.5, 0.6, 0.4], index=[1, 2, 3])
check('paired: Series are matched by seed, not by position', np.isclose(S.paired(sa, sb)['mean'], np.mean([0.9 - 0.4, 0.8 - 0.5, 0.7 - 0.6])))

# tost() and nonsuperiority()
small = rng.normal(0.0, 0.03, 200)
check('tost: a near-zero difference is equivalent within 0.05', S.tost(small)['equivalent'])
check('tost: a 0.10 difference is not equivalent', not S.tost(small + 0.10)['equivalent'])
t = S.tost(small)
check('tost: equivalence matches the 90% CI rule', t['equivalent'] == (t['ci90'][0] > -0.05 and t['ci90'][1] < 0.05))
check('nonsuperiority: holds for a zero difference', S.nonsuperiority(small)['holds'])
check('nonsuperiority: fails for a +0.08 difference', not S.nonsuperiority(small + 0.08)['holds'])
check('nonsuperiority: upper bound equals the 90% CI upper bound', np.isclose(S.nonsuperiority(small)['upper'], t['ci90'][1]))

# holm() against a hand-worked example and statsmodels
from statsmodels.stats.multitest import multipletests  # noqa: E402
p = [0.01, 0.04, 0.03, 0.005]
check('holm: hand-worked example', np.allclose(S.holm(p), [0.03, 0.06, 0.06, 0.02]))
check('holm: equals statsmodels', np.allclose(S.holm(p), multipletests(p, method='holm')[1]))

# rm_anova(): with two conditions, F equals the square of the paired t
df = pd.DataFrame({'seed': np.r_[np.arange(40), np.arange(40)], 'arm': ['a'] * 40 + ['b'] * 40, 'acc': np.r_[a, b]})
tab = S.rm_anova(df, 'acc', 'seed', ['arm'])
check('rm_anova: F equals t squared for two conditions', np.isclose(tab['F Value'].iloc[0], ref.statistic ** 2))

# mixed_model(): in a balanced design the fixed effect equals the mean difference
fit = S.mixed_model(df, 'acc ~ C(arm)', 'seed')
check('mixed_model: effect of arm equals the mean difference', np.isclose(-fit.params['C(arm)[T.b]'], (a - b).mean(), atol=1e-6))

# interaction(): difference of differences
x1, x0, y1, y0 = (rng.normal(m, 0.02, 30) for m in (0.9, 0.6, 0.8, 0.6))
check('interaction: equals paired() of the difference of differences',
      np.isclose(S.interaction(x1, x0, y1, y0)['mean'], ((x1 - x0) - (y1 - y0)).mean()))

# published decisive contrast (05-evaluation/results.md, Section 3)
rows = []
for f in ['results.json', 'extra_seeds.json']:
    rows += json.loads((ROOT / '04-modeling' / 'outputs' / f).read_text())
pub = pd.DataFrame(rows).drop_duplicates(subset=['arm', 'seed']).pivot(index='seed', columns='arm', values='accuracy')
r = S.paired(pub['connectome_stdp'], pub['configuration_stdp'])
check('published decisive contrast: +0.107, p = 0.0167, CI 0.023 to 0.192, Wilcoxon 0.0084',
      round(r['mean'], 3) == 0.107 and round(r['p'], 4) == 0.0167 and round(r['ci'][0], 3) == 0.023
      and round(r['ci'][1], 3) == 0.192 and round(r['p_wilcoxon'], 4) == 0.0084)
r = S.interaction(pub['connectome_stdp'], pub['connectome_static'], pub['configuration_stdp'], pub['configuration_static'])
check('published interaction with the configuration model: +0.194, p = 0.0988, 5 pairs',
      round(r['mean'], 3) == 0.194 and round(r['p'], 4) == 0.0988 and r['n'] == 5)

print(f'\n{GREEN}All statistics checks passed{RESET}' if not failures else f'\n{RED}{len(failures)} check(s) failed{RESET}')
sys.exit(1 if failures else 0)
