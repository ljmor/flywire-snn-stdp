# Preregistration of the December 2026 revision

We wrote this file before running any of the experiments it describes. Git keeps the date of every version, so the history shows which rules existed before which runs. If we change a rule after a run, the old text stays and a dated note goes under [Deviations](#deviations).

E3 came first. The sections for E2 and E1 were written after E3 and before either of them ran. The section for E4 was written after E1 and before any run of E4, and the one for E5 after E4 and before any run of E5. The section on the second round of the review was written on 27 December 2026, before its only new run.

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

*Note added on 27 December 2026.* Seeds 15 to 44 were not new to everyone. The C version of the model had already run them with the published songs. See [the second round of the review](#r1-seeds-15-to-44-were-not-new-to-everyone) and the last deviation.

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

## E2. How much does the input tell on its own?

*Written on 16 December 2026, after E3 and before any run of E2 or E1.*

### Question

The published ceiling, 0.223, reads the Poisson spikes of the input over the whole 500 ms presentation. The networks are read in another way. Their input neurons are LIF neurons, driven with the gain of each arm, and the readout counts spikes over 250 ms. E2 measures the ceiling the way the networks are read. It asks how much the input layer alone tells in the published task, and how much each network adds above its own input.

### Measures

`evaluation.input_ceiling()` simulates the network with every recurrent weight at zero and no WTA pool, so only the 123 input neurons fire. It uses the same training and test songs as `experiment()`, with the same seeds. For each window (25, 50, 100, 250 and 500 ms) it gives four numbers.

- The usual readout on the 123 input neurons. This is the ceiling.
- A readout with one feature, the total spike count of the input layer.
- The same two readouts on the Poisson input spikes. That is how the published ceiling was computed.
- The input spikes of each class.

It runs at the five gains of the published arms, on seeds 0 to 94. The two controls with STDP share one gain, so the six arms need five gains (10.075, 6.334, 5.088, 17.556 and 15.062 nA). The gains of the new arms of E1 are added once E1 has calibrated them.

### Networks

The six published arms run again with the published gains, on seeds 0 to 94. They are also six of the twenty arms of E1, so they are stored with E1 (`04-modeling/outputs/revision/e1.jsonl`). Seeds 0 to 14 can be set beside the published runs. Seeds 15 to 94 carry the test.

### Confirmatory hypotheses (Holm, k = 6)

For each published arm, the accuracy minus the ceiling at the same gain and seed is above zero, at 250 ms. The six arms are the connectome, the configuration model and the Erdős–Rényi graph, each static and with STDP + WTA (H2.1 to H2.6). Each test is the paired t-test of the common rules, on seeds 15 to 94.

### Secondary analyses

- The same difference at every window.
- The total-count ceiling, and the Poisson ceiling of the published method.
- The input neurons inside each network (`input_lif_accuracy_vs_window`), where they also get inhibitory feedback.
- The ceilings of the new arms of E1, once they exist.

### Decision rules

- We write that an arm computes something beyond its input only if its hypothesis holds after Holm, with a positive estimate. For an arm that fails, the claim goes.
- The texts replace 0.223 with the ceiling of each arm at 250 ms, and say how it was measured.
- If the input alone beats a network at some window, we say so.

### What we expect

From the pilots, a ceiling of 0.37 to 0.47 at 250 ms, depending on the gain. At 25 ms it should reach 0.47 to 0.53 and beat every network. The Erdős–Rényi graph with STDP should end close to its ceiling.

---

## E1. Wiring, weights, WTA and STDP, one at a time

*Written on 16 December 2026, after E3 and before any run of E2 or E1.*

### Question

In the published task the connectome with STDP beat the configuration model by +0.107. The two networks differ in more than the wiring. The controls draw every weight at random within its polarity, and the arms with plasticity add STDP and the WTA pool at once. E1 takes these apart, with the published songs and 80 new seeds.

### Arms

Four of the five wirings form a two-by-two design. The table at the top of `snnlib/graph.py` describes them.

| | Real weights of each neuron | Weights drawn within the polarity |
|---|---|---|
| Real wiring | connectome (K) | connectome with shuffled weights (Ks) |
| Configuration wiring | configuration model with tied weights (Ft) | configuration model (F) |

The Erdős–Rényi graph (R) runs too, as a reference.

Each wiring runs in four modes, which makes twenty arms.

- **Static.** No WTA pool and no STDP.
- **WTA only (`wta`).** The pool without STDP, at the gain of the STDP arm of the same wiring. This is the main version.
- **WTA only, recalibrated (`wta_recal`).** The pool without STDP, with its own gain for 10 Hz. Secondary.
- **STDP + WTA (`stdp`).**

### Gains and seeds

The static and STDP arms follow the published rule, 10 Hz over the whole presentation, averaged over seeds 0 to 4. K, F and R keep their published gains. Ks and Ft get their own, and so do the five `wta_recal` arms. That makes nine new calibrations.

Seeds 0 to 14 are exploratory. They contain the 60 published runs, which must come out identical. If one of them differs, we stop and find out why before any analysis. Seeds 15 to 94 are confirmatory.

### Matched optimization

The connectome and the configuration model, static and with STDP + WTA, run at 0.25, 0.375, 0.5, 0.75, 1, 1.5 and 2 times their gain, on the tuning seeds 100 to 109. In E3 the grid stopped too early for one arm, so this grid starts lower. If the best multiplier of an arm is at an end of the grid, we add the next point beyond it, 0.125 below or 3 above. We repeat that as needed, down to 0.0625 or up to 4. The best multiplier has the highest mean accuracy at 250 ms. On a tie we keep the one closest to 1. The four winners then run on seeds 15 to 94. This part is secondary.

### Confirmatory hypotheses (Holm, k = 6)

All at 250 ms, on seeds 15 to 94. Each test is the paired t-test of the common rules.

| Id | Contrast | What it asks |
|---|---|---|
| H1.1 | K with STDP − F with STDP | Does the published lead replicate? |
| H1.2 | K with STDP − Ft with STDP | Does it hold when the control has the weights of the connectome? |
| H1.3a | K with STDP − K with WTA only | Does STDP help the connectome? |
| H1.3b | F with STDP − F with WTA only | Does STDP help the configuration model? |
| H1.4 | (K STDP − K WTA) − (F STDP − F WTA) | Does STDP help the connectome more? We also run the TOST with ±0.05. |
| H1.5 | K with STDP − Ks with STDP | Do the weights explain the lead? Tested for equivalence with the TOST (±0.05). |

### Secondary analyses

- K − F, K − Ft and Ks − F, static and with WTA only.
- What the WTA pool alone adds to each wiring (WTA only − static).
- The same contrasts with `wta_recal`.
- R in its four modes, against every other wiring.
- Spikes per correct answer, K against F and K against Ft.
- Every window and every pair of songs.
- The firing rate of each population and the exact number of synaptic events.
- The matched optimization.
- The interaction with fifteen pairs on seeds 0 to 14, to set beside the published one, which had five.
- The repeated-measures ANOVA and the mixed model over the twenty arms (seeds 15 to 94).

### Decision rules

- **The published lead.** It counts as replicated if H1.1 is significant and positive after Holm. If not, we report that it did not replicate.
- **"The wiring adds something beyond the degrees and the weights."** Only if H1.1 and H1.2 are significant and positive and H1.5 shows equivalence.
- **"STDP helps both networks."** Only if H1.3a and H1.3b are significant and positive.
- **"The wiring is the substrate of learning",** the claim behind the published title. Only if H1.4 is significant and positive, with an estimate of 0.05 or more. If H1.4 shows equivalence, the claim leaves the title, the abstract and the conclusions. In its place we write that the local rule works on any network that keeps the degrees and the signs of the connectome.
- **The weights.** If H1.5 does not show equivalence, the weights matter, and we report by how much.

### What we expect

From the pilots and from the C version of the model, we expect about +0.09 for H1.1 and +0.06 for H1.2. For H1.3a and H1.3b we expect +0.26 to +0.29, and for H1.4 about +0.02, probably equivalent. For H1.5 we expect a difference close to zero.

---

## E4. Does the lead depend on which input neuron hears which channel?

*Written on 18 December 2026, after E1 and before any run of E4.*

### Question

The 32 channels of the filterbank drive the 123 input neurons in blocks of three or four. The published mapping puts the JO-B neurons on the low channels and the JO-A neurons on the high ones. With that mapping, E1 found that the connectome with STDP + WTA beats the configuration model by 0.081, and that without learning it is 0.028 behind.

The published report also tried other mappings, but on the connectome alone and at its published gain. A random mapping raised the static connectome from 0.566 to 0.736, on five seeds. So the static comparison, and perhaps the plastic one, may depend on the mapping. The controls never ran with another mapping. E4 runs both wirings with a random mapping, each at its own gain.

### Arms

The connectome (K) and the configuration model (F), static and with STDP + WTA, with `mapping='random'`. Each seed draws its own mapping, a random permutation of the input neurons (`map_seed` = seed, as in `run_experiments.py`). The same four arms with the published mapping are already in E1, on the same seeds.

### Gains and seeds

Each of the four arms gets its own gain for 10 Hz, with the rule of the common rules. During the calibration each of the seeds 0 to 4 uses its own random mapping. The arms run on seeds 15 to 94, which makes 320 runs.

### Confirmatory hypotheses (Holm, k = 3)

All at 250 ms, on seeds 15 to 94. Each test is the paired t-test of the common rules.

| Id | Contrast | What it asks |
|---|---|---|
| H4.1 | K static − F static, random mapping | Without learning, is the connectome better once the mapping is random? |
| H4.2 | K with STDP − F with STDP, random mapping | Does the lead with learning survive a random mapping? |
| H4.3 | (K STDP − F STDP, random) − (K STDP − F STDP, published mapping) | Does the size of that lead depend on the mapping? We also run the TOST with ±0.05. |

### Secondary analyses

- Random minus published mapping, for each of the four arms.
- What STDP + WTA adds to each wiring with the random mapping, and the published interaction, (K STDP − K static) − (F STDP − F static), with that mapping.
- Spikes per correct answer, K against F.
- Every window.
- Each arm against its input-only ceiling at its own gain. The ceiling runs with the published mapping. A random mapping only changes which input neuron gets which channel, and the readout of the input layer alone gives every neuron the same treatment, so its accuracy does not depend on that order beyond the random draws.

### Decision rules

- **The lead with learning.** If H4.2 is significant and positive after Holm, we write that the lead of the connectome with STDP + WTA does not depend on the channel mapping. If it is not, the lead is tied to the published mapping, and every text that states it says so.
- **Without learning.** If H4.1 is significant and positive, the sentence "without learning the real wiring gives no advantage" holds only for the published mapping, and we rewrite it where it appears. If H4.1 is significant and negative, or not significant, the sentence stays.
- **The size of the lead.** If H4.3 is significant, we report how much the mapping changes the lead. If the TOST shows equivalence, we write that the mapping does not change it.

### What we expect

We have no run of the configuration model with another mapping, so this part is a guess. The published runs of the connectome suggest that a random mapping helps it most without learning (0.736 against 0.566, at the published gain) and a little with STDP (0.920 against 0.880). In the configuration model the targets of the input neurons are already random, so the mapping should matter less. If both hold, H4.1 and H4.2 come out positive. The new gains may change all of this.

---

## E5. Why does the Erdős–Rényi graph not learn?

*Written on 18 December 2026, after E4 and before any run of E5.*

### Question

STDP + WTA lifts the connectome and the configuration model by 0.2 to 0.3, and gives the Erdős–Rényi graph nothing, on both tasks. The Erdős–Rényi graph differs from the configuration model in two ways. It does not keep the degrees of the connectome. And almost every one of its neurons sends excitatory and inhibitory connections at once, which real neurons do not do (Dale's principle). E5 asks which of the two matters. It adds a random graph in which every neuron keeps one sign (`er_dale`, Rd).

### Arms

Rd, static and with STDP + WTA, with the published songs and the published mapping. In Rd each connection leaves a neuron that sends that polarity in the connectome, and goes to a random target. The number of outputs per neuron is random, as in the Erdős–Rényi graph.

This choice has a side effect that we state now. The input neurons are many of the excitatory senders, so in Rd they send about 1,790 excitatory connections, against 960 in the connectome and the configuration model and 835 in the Erdős–Rényi graph (`06-deployment/check_wirings.py`, seeds 0 to 4). So Rd differs from R in more than the signs. Its input layer also reaches more of the circuit. E5 cannot separate these two.

### Gains and seeds

Each arm gets its own gain for 10 Hz, with the rule of the common rules, on seeds 0 to 4. The arms run on seeds 15 to 94, which makes 160 runs. The Erdős–Rényi graph and the configuration model come from E1, on the same seeds.

### Confirmatory hypotheses (Holm, k = 3)

All at 250 ms, on seeds 15 to 94. Each test is the paired t-test of the common rules.

| Id | Contrast | What it asks |
|---|---|---|
| H5.1 | Rd with STDP − R with STDP | Does one sign per neuron rescue the random graph when it learns? |
| H5.2 | F with STDP − Rd with STDP | Do the degrees add something once the signs are kept? We also run the TOST with ±0.05. |
| H5.3 | Rd with STDP − Rd static | Does STDP help a random graph that keeps one sign per neuron? |

### Secondary analyses

- The static versions of H5.1 and H5.2.
- The connectome against Rd, static and with STDP + WTA.
- Spikes per correct answer, firing rate of each population and every window.
- Each arm against its input-only ceiling at its own gain.

### Decision rules

- **Signs.** If H5.1 is significant and positive, part of the failure of the Erdős–Rényi graph comes from neurons that send both signs, or from the larger reach of the input layer that comes with Rd. The texts say so, with both readings.
- **Degrees.** If H5.2 is significant and positive, the degrees add something beyond the signs. If the TOST shows equivalence, they add nothing once the signs are kept.
- **Learning.** If H5.3 is significant and positive, we write that STDP works on a random graph that respects Dale's principle. The sentence "the rule needs a wiring that keeps the degrees of the connectome" then changes. If H5.3 is not significant, it stays.
- **The limitation on Dale's principle** in the manuscript and the thesis is rewritten with the result, whatever it is.

### What we expect

We have no run of Rd yet, so this is a guess. With one sign per neuron, inhibition in Rd comes from real inhibitory neurons, as in the configuration model, so we expect STDP to help it at least in part. A larger reach of the input layer may help too. We expect H5.1 and H5.3 to come out positive and H5.2 to stay open.

---

## Corrections to the published measures (no new hypotheses)

*Written on 21 December 2026, before the runs of C1 and C3.*

The review found four published measures incomplete. None of them is a new experiment with a hypothesis, but two need new runs, so we fix here what we will measure before we measure it.

### C1. Exact energy

The published estimate multiplied the spikes of a network by the mean out-degree of the connectome. It got the 500 ms count by doubling the 250 ms one, and it left out the WTA pool. `04-modeling/energy_frontier_exact.py` repeats the same sweep (0.15, 0.25, 0.40, 0.60 and 1.00 times the calibrated gain, five windows, seeds 0 to 2) and counts every synaptic event. Each spike costs the out-degree of the neuron that fired it. Each circuit spike sends one event into the pool, and each pool spike costs the number of neurons it inhibits. The sweep adds the configuration model with STDP + WTA.

With those counts we rebuild the published comparison with conventional networks. That means the cheapest model at each level of accuracy, the duty cycle below which the spiking network is cheaper, and the cost per event at which the two break even. The conventional side does not change. We expect the gap to grow, so the conclusion that the spiking network has no energy advantage on this task can only get stronger. As a check, the accuracies of the three published arms must equal the published ones, because the simulations are the same.

### C2. Firing rate of each population

No new runs. From E1 we take, for every arm, the rate of the input layer and of the readout population at calibration and at test, and the number of readout neurons that respond to a song. We then state in what sense the code after learning is sparse.

### C3. Structure of the controls over many realizations

The published table of structure described one realization of each control. `04-modeling/control_structure_stats.py` measures every realization of the configuration model, the Erdős–Rényi graph and Rd that the confirmatory analysis used (seeds 15 to 94). We use the measures of phase 02, which are density, reciprocity, mean clustering, Louvain modularity with the seed of the method fixed to 42, the number of communities and the correlation of out-degrees with the connectome. Two more say what each control keeps of Dale's principle and of the input layer. They are the number of neurons that send more than one polarity, and the number of excitatory connections that leave the input layer. We report the mean and the standard deviation. No network is simulated.

### C4 and C5. Statistics and spike efficiency

Both are secondary analyses of E1, with no Holm correction.

- **C5.** Spikes per correct answer with STDP + WTA on seeds 15 to 94, the connectome against the configuration model and against the configuration model with tied weights. Paired t-test, reported as in the common rules.
- **C4.** The published tables tested on fewer seeds than they averaged. For the exploratory seeds 0 to 14, where E1 now runs all twenty arms, we give a table with every difference and its test on the same seeds, with dz and the Holm correction. It lets a reader set the old tables next to the confirmatory ones.

---

## Second round of the review

*Written on 27 December 2026, after the second round of the internal review and before the run of the WTA-only arm of Rd.*

### Why there is a second round

On 26 December 2026 Omar Ruiz-Vivanco read the revised manuscript, the summary we wrote for the directors and the corrected thesis. He also analyzed the stored runs of version 1.1.1 again. He asked for four changes and a few smaller ones. Only one of them needs a new run. The rest are new analyses of runs that already exist, or changes of text.

Before writing this section we checked his numbers against the stored runs, and every one of them came out the same. So the analyses below that use existing runs are not blind, and we say so for each one. The WTA-only arm of Rd has never run, and nobody has seen it.

### R1. Seeds 15 to 44 were not new to everyone

During the first round Omar wrote a version of the model in C. It ran seeds 0 to 44 with the published songs, and it took the songs, the noise and the controls from our own code with the same seeds. Only the simulation of the network was his. Its results per seed were in the package he sent us on 15 December 2026, the day before we wrote the first section of this file. His static runs of the connectome match ours on all 30 seeds from 15 to 44, and those of the configuration model on 27 of them. His plastic runs draw the WTA pool with another generator, so they match ours in distribution and not seed by seed. So seeds 15 to 44 were not unseen, as the table of seeds suggested and the manuscript said. The songs of E3, the random mapping of E4 and the graph Rd were never run on them before.

To show how much this matters, every confirmatory test of E1 to E5, H5.4 included, runs again on seeds 45 to 94 alone. That is 50 seeds, with Holm's correction inside each family as before. Omar computed four of these tests (H1.1, H1.4, H5.1 and H5.2), and so did we while checking his numbers. The others have not been computed yet.

- **Rule.** A conclusion is robust to the overlap if, on seeds 45 to 94, its estimate keeps its sign and its 95% CI still excludes zero. A test of equivalence has to keep its 90% CI inside ±0.05. If a test fails this, we report it next to the main result and say that the conclusion leans on seeds 15 to 44.
- The main analysis stays on seeds 15 to 94, as preregistered. Fifty seeds have less power, so this is a check and not a replacement.

### R2. Does STDP itself help the graph with one sign per neuron?

E5 measured what STDP + WTA adds to Rd against its static arm (H5.3, +0.103). That contrast mixes the rule with the WTA pool. E1 solved the same problem for the other wirings with a WTA-only arm, and Rd has none yet. Against those arms, STDP adds 0.298 to the connectome and 0.253 to the configuration model. It takes 0.025 from the Erdős–Rényi graph (p = 0.026, secondary).

- **Arm.** Rd with the WTA pool and without STDP (`original|er_dale|wta|subtype`). It runs at the gain of the STDP arm of Rd, 10.075 nA, the rule of every WTA-only arm, so it needs no calibration. Published songs and mapping, seeds 15 to 94, 80 runs (`e5_wta` in `04-modeling/revision_specs.py`).
- **Hypothesis H5.4.** Rd with STDP + WTA minus Rd with WTA only, at 250 ms, with the paired t-test of the common rules. It is the only test of its family, so there is no correction. We also run the TOST with ±0.05.
- **Secondary.**
  - Rd with WTA only minus Rd static, which is what the pool alone does.
  - The gain of STDP over the WTA-only arm in the four wirings that have one (R, Rd, F and K), side by side, and the difference between the gains of F and Rd.
  - Rd with WTA only against its input-only ceiling.
  - Spikes per correct answer and every window.
- **Rules.**
  - If H5.4 is significant and positive, we write that STDP helps Rd, and its gain over the WTA-only arm replaces the +0.103.
  - If H5.4 is not significant, or is negative, the +0.103 leaves the conclusions. The texts then say how much of the gain of Rd over its static arm comes from the WTA pool. If the TOST shows equivalence, we write that STDP adds nothing to Rd beyond the pool.
  - Whatever the result, the texts give what STDP adds against the WTA-only arm of each wiring, and no longer against its static arm.
- **What we expect.** This is a guess, since the arm has never run. The pool alone helps the Erdős–Rényi graph (+0.048) and the connectome (+0.037), and it hurts the configuration model (−0.027). If it helps Rd as much as it helps the Erdős–Rényi graph, about half of the +0.103 is left for STDP.

### R3. A stricter input-only ceiling

The ceiling of E2 is a logistic regression on the 123 input neurons, trained on 100 presentations with C = 1. One feature does better, the total spike count of the input layer. At 250 ms it names 0.44 to 0.55 of the songs, against 0.35 to 0.45 for the regression. So the regression does not get everything that a readout of counts can get from the input. From now on the ceiling of an arm, at each seed and window, is the better of the two readouts. Both are stored for every run of the ceiling (`lif_accuracy_vs_window` and `lif_total_accuracy_vs_window`), so this needs no simulation. Tuning C by cross-validation would need the input counts of every presentation, and those were not stored.

- The six tests of E2 are computed again with this ceiling, with Holm over the six. This is a post hoc analysis, and the preregistered result with the first ceiling stays in the report beside it.
- Every other arm is compared with this ceiling too, as a secondary analysis.
- This part is not blind. While checking the review we compared every arm with this ceiling at 250 ms.
- Every figure that draws the ceiling is drawn again with it.

Both readouts count spikes over the whole window. The songs bring the same mean rate by design, so a longer window can say less about the class, and the ceiling can fall as the window grows. The ceiling is what a readout of counts gets from the input alone. It is not a bound on the information in the input, which a readout that sees the timing of the spikes reads almost perfectly.

### R4 to R6. Three more checks on stored runs

- **R4. Real weights without learning.** K minus Ks and Ft minus F, static, with WTA only and with STDP + WTA, on seeds 15 to 94. Secondary. Omar computed the static contrast of the connectome (−0.061), and so did we.
- **R5. Spikes per correct answer with the pool.** We count the spikes of the 1239 neurons of the circuit and of the 50 neurons of the WTA pool during the test, and divide by the number of correct answers. The static arms have no pool, so their value does not change. From now on this is the main measure of spike efficiency in the texts, and the count without the pool is reported as secondary. K against F, against Ft and against Ks with STDP + WTA, by paired t-tests, all secondary. Omar computed K against F (7443 against 10,066), and so did we.
- **R6. Two static arms that fire unevenly.** At calibration the static Ft and the static Rd vary from seed to seed by ±4.3 and ±5.9 Hz. For every contrast that uses one of them, we regress the difference in accuracy of each seed on its difference in firing rate during the test, by least squares. The intercept is the difference expected at equal rates, and we report it with its 95% CI. The contrasts are H5.3, Rd with WTA only minus Rd static, Rd static minus R static, F static minus Rd static, Ft static minus F static and K static minus Ft static. We also give the range of the test rate over the 80 seeds. A contrast stands if its adjusted estimate keeps the sign, and still excludes zero when the raw one did. None of these has been computed yet.

### What changes in the texts, whatever the results

- The ceiling and the spikes per correct answer follow R3 and R5.
- The ladder of learning in the manuscript and the thesis gives the gain of STDP against the WTA-only arm of each wiring (R2).
- The abstract says what E3 found at each gain. At the preregistered gains the configuration model won by 0.207, and at the best gain of each network the two were equivalent.
- Where the texts say that the lead does not come from the weights, they add that this holds for the networks that learn (R4).
- Tables 3, 5 and 7 of the manuscript get the notes that the review asked for.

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

**21 December 2026, before the runs of the corrections.** C2 needs the rates of the input layer and of the readout population at calibration. The arms calibrated in the revision stored them, but the six published arms kept only the rate of the whole circuit. So C2 needs one short run after all. `03-data-preparation/calibrate_revision.py --split-published` measures the two populations of those six arms at their published gains, on seeds 0 to 4, with the same call the published calibration made. The rate of the whole circuit must come out exactly as stored, and no gain changes.

**21 December 2026, after the analyses.** Two points of the rules above need a word. First, the common rules promise a bootstrap interval and the range of the mean when one seed is left out for every test. The notebook had printed the bootstrap only for the corrections and the leave-one-out range never. It now prints both for every confirmatory test of E1 to E5. They agree with the paired t-test in every test but one. In H2.6, the Erdős–Rényi graph with STDP + WTA against its own ceiling, the bootstrap interval runs from +0.001 to +0.050 and just misses zero, while the t-test (p = 0.055) and the Wilcoxon test (p = 0.15) do not reject. The decision rule is the t-test, so the verdict of H2.6 stays. Second, the section on the corrections says that C4 and C5 carry no Holm correction, and then gives the table of C4 one. That table corrects within each set of five contrasts so that a reader can compare it with the confirmatory tables. It remains a secondary analysis.

**27 December 2026, second round of the review.** The table of seeds calls seeds 15 to 94 confirmatory, and the first section says that E3 runs on seeds nobody has looked at. That was true for the songs of E3, the random mapping of E4 and the graph Rd. It was not true for the published songs on seeds 15 to 44. The C version of the model had run them during the first round, with our own code for the songs, the noise and the controls, and its results per seed reached us on 15 December 2026, before this file existed. Its static runs of the connectome are identical to ours on those 30 seeds. We did not change any rule because of this, and the confirmatory analysis stays on seeds 15 to 94. What we add is the check on seeds 45 to 94 described in [R1](#r1-seeds-15-to-44-were-not-new-to-everyone).

---

## References

- Liu, Y. (2026). *When does the real wiring win? Testing connectome structure-function claims against unmeasured physiology* (arXiv:2611.14508) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2611.14508
