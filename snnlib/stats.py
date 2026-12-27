"""Statistics of the December 2026 revision, as fixed in 05-evaluation/preregistration.md.

The unit of analysis is the seed. Two arms that share a seed receive the same
songs and the same noise, so we always compare them seed by seed, through the
differences between their accuracies.

Each function answers one question.

  paired          is the mean difference different from zero? (paired t-test, with
                  its 95% CI, the paired effect size dz, a Wilcoxon test, a bootstrap
                  CI and how far one seed can move the mean)
  interaction     the same question for a difference of differences, for example
                  whether STDP helps one wiring more than another
  tost            is the difference inside plus or minus a margin? (equivalence)
  nonsuperiority  is the difference below +margin? This is what we need before we
                  write that one network has no advantage over another
  holm            Holm's correction for a family of p-values
  rm_anova        repeated-measures ANOVA, with the seed as the subject
  mixed_model     linear mixed model with a random intercept per seed

The margin is 0.05 of accuracy, five of the 100 test presentations. We fixed it
before running the experiments.
"""
from __future__ import annotations

import numpy as np
from scipy import stats as st

MARGIN = 0.05


def _diff(a, b=None):
    """Seed-by-seed differences a - b, aligned on the seed when a and b are pandas Series."""
    if b is None:
        d = a
    elif hasattr(a, 'index') and hasattr(b, 'index'):
        d = a - b                      # pandas aligns on the index (the seed)
    else:
        d = np.asarray(a, float) - np.asarray(b, float)
    d = np.asarray(d, float)
    return d[~np.isnan(d)]


def paired(a, b=None, alpha=0.05, n_boot=10_000, boot_seed=0):
    """Paired comparison of a and b (or of the differences a, if b is None)."""
    d = _diff(a, b)
    n = len(d)
    mean, sd = float(d.mean()), float(d.std(ddof=1))
    se = sd / np.sqrt(n)
    t = st.ttest_1samp(d, 0.0)
    half = st.t.ppf(1 - alpha / 2, n - 1) * se
    try:
        p_wilcoxon = float(st.wilcoxon(d).pvalue)
    except ValueError:                  # every difference is zero
        p_wilcoxon = float('nan')
    rng = np.random.default_rng(boot_seed)
    boot = d[rng.integers(0, n, size=(n_boot, n))].mean(axis=1)
    loo = (d.sum() - d) / (n - 1)
    return dict(n=n, mean=mean, sd=sd, ci=(mean - half, mean + half),
                t=float(t.statistic), df=n - 1, p=float(t.pvalue),
                dz=mean / sd if sd > 0 else float('nan'),
                p_wilcoxon=p_wilcoxon,
                ci_bootstrap=tuple(np.percentile(boot, [100 * alpha / 2, 100 * (1 - alpha / 2)])),
                wins=int((d > 0).sum()), ties=int((d == 0).sum()), losses=int((d < 0).sum()),
                leave_one_out=(float(loo.min()), float(loo.max())))


def interaction(a1, a0, b1, b0, **kw):
    """Paired test of (a1 - a0) - (b1 - b0): does the step from 0 to 1 help a more than b?"""
    if all(hasattr(x, 'index') for x in (a1, a0, b1, b0)):
        d = (a1 - a0) - (b1 - b0)
    else:
        d = (np.asarray(a1, float) - np.asarray(a0, float)) - (np.asarray(b1, float) - np.asarray(b0, float))
    return paired(d, **kw)


def tost(a, b=None, margin=MARGIN, alpha=0.05):
    """Two one-sided tests: is the mean difference inside (-margin, +margin)?

    Equivalence holds when the 90% CI (for alpha = 0.05) lies inside the margins,
    which is the same as both one-sided p-values being below alpha.
    """
    d = _diff(a, b)
    n = len(d)
    mean, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(n))
    p_low = float(1 - st.t.cdf((mean + margin) / se, n - 1))   # H0: mean <= -margin
    p_high = float(st.t.cdf((mean - margin) / se, n - 1))      # H0: mean >= +margin
    half = st.t.ppf(1 - alpha, n - 1) * se
    return dict(n=n, mean=mean, margin=margin, ci90=(mean - half, mean + half),
                p=max(p_low, p_high), equivalent=bool(max(p_low, p_high) < alpha))


def nonsuperiority(a, b=None, margin=MARGIN, alpha=0.05):
    """Is a better than b by less than `margin`? (one-sided test of H0: mean >= margin)

    It holds when the upper bound of the one-sided 95% CI, the same as the upper
    bound of the two-sided 90% CI, is below +margin.
    """
    d = _diff(a, b)
    n = len(d)
    mean, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(n))
    upper = mean + st.t.ppf(1 - alpha, n - 1) * se
    p = float(st.t.cdf((mean - margin) / se, n - 1))
    return dict(n=n, mean=mean, margin=margin, upper=float(upper), p=p, holds=bool(upper < margin))


def holm(pvalues):
    """Holm's step-down adjustment. Returns the adjusted p-values in the input order."""
    p = np.asarray(pvalues, float)
    m = len(p)
    order = np.argsort(p)
    adjusted = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adjusted[idx] = min(1.0, running)
    return adjusted


def rm_anova(df, depvar, subject, within):
    """Repeated-measures ANOVA (statsmodels AnovaRM). `df` needs one row per subject and cell."""
    from statsmodels.stats.anova import AnovaRM
    return AnovaRM(df, depvar=depvar, subject=subject, within=list(within)).fit().anova_table


def mixed_model(df, formula, groups):
    """Linear mixed model with a random intercept per group (statsmodels mixedlm, REML)."""
    import statsmodels.formula.api as smf
    return smf.mixedlm(formula, df, groups=df[groups]).fit(reml=True)
