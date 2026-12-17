# Preregistration of the 2027 revision

We wrote this file before running any of the experiments it describes. Git keeps the date of every version, so the history shows which rules existed before which runs. If we change a rule after a run, the old text stays and a dated note goes under [Deviations](#deviations).

The sections for E2, E1, E4 and E5 will be added here before each of them runs.

---

## Why there is a revision

In December 2026 Omar Ruiz-Vivanco, co-author of the article, reviewed the manuscript as a referee would. He also wrote his own version of the model in C and ran it with new seeds. His simulator reproduces our fifteen published static runs exactly.

He found that plasticity helps the configuration model too. With five static seeds we could not see it. He also found that the input-only ceiling of 0.223 is too low. It counts the Poisson spikes of the whole 500 ms presentation, while the networks are read over 250 ms after their LIF neurons. Read that way, the input layer alone reaches 0.37 to 0.47. And the control networks change more than the wiring, because they draw every weight at random from its polarity.

There is one more problem, and it may matter most. Every song has the same mean rate. A slow song therefore packs its spikes into fewer pulses, and each pulse comes out stronger. A network could tell the songs apart by that strength without timing anything. A pilot with songs in which only the interval differs suggested that the lead of the connectome may then disappear. Experiment E3 tests it with seeds that nobody has looked at.

---

## Rules for every experiment

### Code

Every run uses the Brian2 code of this repository at a committed version. The runner (`04-modeling/revision_runner.py`) refuses to start when `snnlib/` or the phase folders have uncommitted changes, and every output line stores the commit and the package versions.

Before any run, `06-deployment/check_backward_compat.py` must pass. It rebuilds the published wirings and songs, runs five published experiments again and asks for identical numbers.

### Seeds

| Set | Seeds | Use |
|---|---|---|
| Calibration | 0 to 4 | input gain of each arm, as in the published calibration |
| Exploratory | 0 to 14 | the published seeds, reported apart and never pooled with the confirmatory set |
| Pilots | 0 to 9 for the interval-only songs; 0 to 4 for the WTA-only and shuffled-weight arms | already seen during the review, so they enter no confirmatory test |
| Confirmatory | 15 to 94 (80 seeds) | every claim we make |
| Tuning | 100 to 109 | only to pick the best gain in the matched optimization |

Why 80 seeds? The paired differences we have seen so far spread with a standard deviation of 0.12 to 0.18. With 30 seeds, the chance of showing that a difference lies within ±0.05 would be 0.03 to 0.44. With 80 it is 0.60 to 0.96. For the one-sided version, which is the one we need before writing that a network has no advantage, 80 seeds give 0.79 to 0.98. They also detect a paired effect of dz = 0.37 with a power of 0.9.

### Statistics

All the tests live in `snnlib/stats.py`. `06-deployment/check_stats.py` compares them with SciPy, statsmodels and the published figures.

- **Pairing.** The unit is the seed. Two arms with the same seed get the same songs and the same noise, so we compare them through their seed-by-seed differences.
- **Main test.** A two-sided paired t-test at α = 0.05, reported with the mean difference, its 95% CI and the paired effect size dz.
- **Robustness checks.** We always add the Wilcoxon signed-rank test and a bootstrap percentile CI (10,000 resamples, generator seed 0). We also give the range of the mean when one seed is left out.
- **Smallest effect of interest.** 0.05 of accuracy, five of the 100 test presentations.
- **“No advantage”.** We write it only if the upper bound of the 90% CI is below +0.05 (non-superiority).
- **“Equivalent”.** We write it only if the whole 90% CI lies inside ±0.05 (TOST).
- **Multiple tests.** Holm's correction runs within the confirmatory family of each experiment. Secondary analyses are labeled as such and not corrected.
- **Global model.** A repeated-measures ANOVA with the seed as subject. We also fit the linear mixed model `accuracy ~ wiring * mode + (1 | seed)`. They replace the one-way ANOVA of the published report, which ignored that the arms share seeds.
- **Same seeds.** A difference and its test always use the same seeds.
- **One connectome.** There is only one connectome. Seeds repeat the noise, the songs and the random controls, not the biological wiring.

### Operating point

Each arm gets the input gain that brings it to 10 Hz, within 5%, averaged over seeds 0 to 4 (`03-data-preparation/calibrate_revision.py`). The search is a bisection between 0.1 and 40 nA, tried again up to 80 nA if 40 is not enough.

In the published task the rate is measured over the whole presentation, as before. With the new songs it is measured over the read window, because their pulses end early and the silence after them would otherwise count. The inhibition of the WTA pool stays at 0.6 nA in every arm.

### Readout

The readout is the published one. A logistic regression reads the spike counts of the 1,116 neurons outside the input layer, trained on 100 presentations and tested on 100 others. The main window is 250 ms for the published songs and the four-pulse songs, and 500 ms for the songs with a random number of pulses. Every other window is reported as secondary.

---

## E3. Does the network read the interval?

### Question

In the published task the strength of each pulse changes with the class. The peak rate goes from 115.8 Hz at 25 ms to 285.3 Hz at 65 ms. E3 asks whether the connectome keeps its lead over the configuration model when only the interval tells the songs apart. It also asks whether STDP still helps then.

### Why one pulse strength alone is not enough

Suppose every pulse has the same strength and the train fills the sound. A fast song then brings more pulses than a slow one. The total number of input spikes names the class with an accuracy of 0.985 at 250 ms (Poisson input, 15 seeds, pilot). We keep that stimulus, `omar_level`, only to show this.

### Stimuli

Both stimuli keep everything else from the published songs. That means a 250 Hz carrier, 10 ms pulses with a Hann window and ±2 ms of jitter. Each presentation lasts 500 ms and is followed by 100 ms of silence. There are 20 training and 20 test presentations per class, and the Poisson draws use the published seeds.

Every pulse has one fixed strength, `audio.fixed_level_scale()`. It is the scale that the 45 ms song has in the published task, 311.2 Hz per unit of activation.

- **`interval4` (main).** Four pulses per song, read at 250 ms. The last pulse of the 65 ms song starts at 195 ± 2 ms.
- **`interval_rand` (robustness).** Between 3 and 7 pulses, read at 500 ms. The number is drawn for each repetition and shared by the five songs, so neither the count nor the length of a song gives the class away.

Windows shorter than the read window are reported but not used for claims. In them the pulses have not all arrived, so the count names the class again. At 100 ms the 25 ms song has had four pulses and the 65 ms song two.

### Gate: checking the stimulus before any network

`04-modeling/e3_stimulus_check.py` runs on seeds 15 to 94. The networks run only if every check below holds.

1. The expected number of input spikes in the read window differs by less than 2% between classes.
2. The peak rate differs by less than 1% between classes.
3. Every pulse ends inside the read window, filter tails included.
4. At the read window, the Poisson ceiling has a mean of 0.26 or less. This holds for the readout on the 123 input neurons and for the readout with the total count alone.
5. A linear readout on 25 time bins of the input reaches 0.90 or more, which shows that the interval is there to be read.

We also report the total-count accuracy of `omar_level`. If a check fails, we change the stimulus, not the analysis. The change goes into this file before any network runs.

### Arms and gains

- **E3.3, main run (`interval4`).**
  - The connectome, the configuration model and the Erdős–Rényi graph, each static and with STDP + WTA. Their gains are calibrated with `interval4` over 250 ms.
  - The connectome and the configuration model with WTA and no STDP, at the gain of their STDP arm.
  - Seeds 15 to 94.
- **E3.4, matched optimization.**
  - The connectome and the configuration model, static and with STDP + WTA, so four arms.
  - Each arm runs at 0.5, 0.75, 1.0, 1.5 and 2.0 times its calibrated gain on the tuning seeds 100 to 109.
  - For each arm we keep the multiplier with the highest mean accuracy at 250 ms. On a tie, we keep the one closest to 1.0.
  - The four winners then run on seeds 15 to 94.
  - This step gives both wirings the same chance to find their best gain, as Liu (2026) asks of such comparisons.
- **E3.5, robustness (`interval_rand`).** The connectome and the configuration model, static and with STDP + WTA, calibrated over 500 ms and read at 500 ms. Seeds 15 to 94.
- **E3.6, ceiling.** `evaluation.input_ceiling()` for every gain above, on seeds 15 to 94.

### Confirmatory hypotheses (Holm, k = 3)

| Id | Contrast | Window |
|---|---|---|
| H3.1 | `interval4`: connectome with STDP minus configuration model with STDP | 250 ms |
| H3.2 | The same contrast, each arm at its best gain (E3.4) | 250 ms |
| H3.3 | `interval_rand`: connectome with STDP minus configuration model with STDP | 500 ms |

### Secondary analyses

- The static contrast, connectome minus configuration model, for each stimulus.
- What STDP adds to each wiring, measured against the WTA-only arm and against the static arm.
- The interaction (connectome STDP − connectome WTA) − (configuration STDP − configuration WTA).
- The Erdős–Rényi graph against the configuration model.
- Each arm against the ceiling of its own gain.
- Accuracy for pairs of songs, firing rates of the input layer and of the readout population, and spikes per correct answer.

### Decision rules

- **Validity.** The arms with STDP must beat their own ceiling, with the paired 95% CI above zero. If no network beats it, we report that we found no evidence that the networks read the interval, and the result counts as E3-NO.
- **E3-YES.**
  - H3.1 favors the connectome and stays significant after Holm.
  - H3.2 and H3.3 have positive estimates.
  - At least one of H3.2 and H3.3 is significant.
- **E3-NO.** Non-superiority holds in both H3.1 and H3.2, with the upper bound of each 90% CI below +0.05. A significant difference in favor of the configuration model also counts as E3-NO.
- **E3-UNCLEAR.** Anything else. We do not add seeds. We report the estimates and their intervals and say that the test was not conclusive.

### What we expect

From the pilot we expect E3-NO. On seeds 0 to 9, with the gains calibrated for `interval4`, the connectome with STDP scored 0.46 and the configuration model 0.74. With other gains and with eight pulses read at 500 ms the two were close (five seeds each). We write this down so that a reader can compare it with what the run gives.

---

## Deviations

**16 December 2026, before any confirmatory run.** We tried the stimulus check of E3 on the pilot seeds 0 to 2, to make sure the script worked. Check 3 failed for a reason that has nothing to do with the pulses.

`audio.envelope()` takes the Hilbert transform with the FFT, which treats each 500 ms sound as if it repeated. The onset of the first pulse then leaks into the last 4.6 ms of the sound, at up to 91% of the peak. It happens in every task, the published one included. Every song starts with a pulse at time zero, and the songs of one repetition share its jitter. So the echo is the same for all five classes and tells the readout nothing. It also falls outside the 250 ms window.

We changed only the way check 3 finds the end of a song. It now ignores the stretches that start in the last 5 ms of the sound and reports them apart. No threshold changed.

**16 December 2026, after the confirmatory run of E3.** In the tuning runs the connectome with STDP + WTA did best at 0.5 times its calibrated gain. That is the lowest multiplier of the grid, and its accuracy was still going up as the gain went down (0.402 at 2.0, 0.705 at 0.5). The grid may have stopped before its best gain.

So we ran the two STDP arms of E3.4 at 0.25 and 0.375 times their calibrated gains, on the tuning seeds 100 to 109 only (`e3_tuning_low`). This run is exploratory. H3.2 and the verdict of E3 still use the grid fixed above. We report the new points so that a reader can see how much the edge of the grid matters.

**16 December 2026, after `e3_tuning_low`.** The connectome kept improving as the gain went down (0.726 at 0.375, 0.763 at 0.25). The configuration model was already falling (0.534 at 0.375, 0.436 at 0.25). So we go one step further, for the connectome only, and we fix the next step before running it.

1. The connectome with STDP + WTA runs at 0.125 and 0.1875 times its calibrated gain, on the tuning seeds 100 to 109.
2. Over the whole grid, from 0.125 to 2.0, we take the multiplier with the highest mean accuracy at 250 ms. On a tie we take the larger one.
3. That gain runs on seeds 15 to 94 (`e3_low_check`).
4. We compare it, seed by seed, with the configuration model with STDP + WTA at its preregistered best gain (E3.4). We report the difference with its 95% CI and the TOST against ±0.05.

This contrast is exploratory, because we chose it after seeing the confirmatory results. It does not change the verdict of E3.

---

## References

- Liu, Y. (2026). *When does the real wiring win? Testing connectome structure-function claims against unmeasured physiology* (arXiv:2611.14508) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2611.14508
