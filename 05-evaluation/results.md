# Phase 05 results: comparative evaluation of the three wirings

Notebooks: [`01-comparative-evaluation.ipynb`](01-comparative-evaluation.ipynb), and [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) for Section 13 · Inputs: [`../04-modeling/outputs/results.json`](../04-modeling/outputs/results.json), [`../04-modeling/outputs/extra_seeds.json`](../04-modeling/outputs/extra_seeds.json), [`../04-modeling/outputs/threshold_sweep.json`](../04-modeling/outputs/threshold_sweep.json), [`../03-data-preparation/outputs/operating_point.json`](../03-data-preparation/outputs/operating_point.json) · Figures: the seventeen `docs/figures/05-*.png`, shown in their sections

---

## 1. Context and goal

Phase 02 extracted the auditory circuit of **Johnston's organ** (JO), the ear of the fruit fly, from the FlyWire **connectome**, the map of all the neurons of the fly brain and of the connections between them (Dorkenwald et al., 2024). The subgraph has 1,239 neurons and 20,059 connections. Phase 03 turned it into a **spiking neural network** (SNN), a network whose neurons communicate with brief electrical events called **spikes**, and calibrated it. Phase 04 ran the experiment and stored every result.

This phase evaluates. We organize the project by the phases of CRISP-DM (Chapman et al., 2000), and this is its evaluation phase, which in the KDD (knowledge discovery in databases) process corresponds to interpretation and evaluation (Fayyad et al., 1996). The research question is whether a spiking network wired like the connectome and trained with a local learning rule beats networks with equivalent artificial wiring. Our evaluation objective is to compare the spiking networks with one another in accuracy, learning speed, spike efficiency, selectivity and weight stability. The notebooks of this phase bring all those measures together and decide, with statistics, which wiring solves the auditory task best and at what cost. They run no simulation.

The networks are built from **leaky integrate-and-fire** neurons, which add up their input current, leak it slowly and fire when their voltage crosses a threshold. They learn with **spike-timing-dependent plasticity** (STDP), a local rule that strengthens a connection when the sending neuron fires just before the receiving one and weakens it when it fires just after (Song et al., 2000). **Winner-take-all** (WTA) inhibition holds the network back when many neurons fire at once, so that a few of them specialize.

We compare three **topologies**, or wirings. Everything else is shared, from the number of neurons and of connections of each sign to the weight distribution, the input layer, the stimuli, the neuron model, the plasticity rule and the readout. The controls also draw each weight anew within its polarity, a difference that the revision tested apart (Section 13.3). So is the **operating point**, a mean firing rate of 10 Hz that phase 03 matched in every network before learning.

| Topology | What it keeps from the connectome |
|---|---|
| **Connectome** | the real wiring (FlyWire v783) |
| Erdős–Rényi | the number of neurons and of connections (Erdős & Rényi, 1959) |
| Configuration model | also, almost exactly, the degree sequence, how many connections enter and leave each neuron (Molloy & Reed, 1995; Newman et al., 2001) |

Each topology runs without plasticity (static) and with STDP + WTA. The static arms have neither, so the effect of plasticity in this report is that of STDP and the WTA layer together. Each of these six combinations is an experimental **arm**, and each arm is repeated with several **seeds**, the numbers that fix the random generators so that a run can be repeated exactly. The arms with plasticity have fifteen seeds and the static arms five.

**The input-only ceiling is 0.223.** Before comparing architectures we measured how much the input layer solves on its own, by applying the same readout to the 123 input neurons with no network in between. It barely beats chance, so any accuracy above that value is computed by the network.

**Update, December 2026.** That ceiling read the Poisson input over 500 ms. Read the way the networks are read, through the LIF input neurons, over 250 ms and at the gain of each arm, the input alone scores 0.350 to 0.453 (Section 13.2). With the better of two readouts of the input, the stricter ceiling of Section 13.7, it scores 0.442 to 0.553 at the gains of the six published arms.

**How this report is organized.** Sections 3 to 12 keep the published evaluation, on seeds 0 to 14, with a dated note wherever the revision changed a reading. Section 13 reports the preregistered revision of December 2026, on 80 seeds that the first version had not used, and Section 14 gives the conclusions that hold after it.

---

## 2. How to read the numbers

**The task.** The networks have to tell apart five versions of the fly's courtship song whose **inter-pulse interval** (IPI), the time between consecutive song pulses, is 25, 35, 45, 55 or 65 ms. The IPI is one of the cues a female uses to recognize males of her species (Bennet-Clark & Ewing, 1969). Our network covers only the first stage of the song pathway, and in the fly the selectivity for the interval appears further downstream (Baker et al., 2022; Zhou et al., 2015). The task is therefore a proxy that we impose on this circuit, not a function known to happen there.

**Two scales of accuracy.** A **linear readout**, a logistic regression (Pedregosa et al., 2011), names the song from the number of spikes that each of the 1,116 neurons without direct input fired. Its **five-class accuracy** is the fraction of test presentations it names correctly. Guessing would get one in five right, so the **chance level** is 0.200. Section 8 uses **pairwise accuracy**, where the readout only has to tell two songs apart. That is an easier question, with a chance level of 0.500. The two scales are never compared with each other. Each number in this report is read against the chance level of its own scale, and every table says which one applies.

**Statistics.** Means are given ± the standard deviation across seeds (sample formula). A **paired comparison** sets two arms side by side seed by seed, so that the random draws are shared and only the factor of interest changes. We test it with a two-sided paired t-test on the seeds the two arms share, which gives five pairs when a static arm is involved and fifteen when both arms learn. The **p-value** is the probability of a difference at least this large if there were none, and we call a difference significant when p < 0.05. A one-way **ANOVA** (analysis of variance) tests whether the three topologies differ within one plasticity condition. The **effect size** is Cohen's d, the difference between two means in units of their pooled standard deviation (Cohen, 1988/2013). Here the pooled variance is the average of the population variances of the two arms. The differences Δ and the values of d use every seed of each arm, while the t-test uses only the shared seeds. **The p-values are not corrected for multiple comparisons.** All tests use SciPy (Virtanen et al., 2020).

**Update, December 2026.** The revision uses one sample for each difference and its test, gives the paired effect size dz, corrects the p-values within each experiment with Holm's method (Holm, 1979) and tests equivalence with two one-sided tests (Schuirmann, 1987). Section 13.6 applies these rules to the published seeds too.

---

## 3. Classification accuracy

Five-class task, integration window of 250 ms. **Chance = 0.200. Input-only ceiling = 0.223** as published, 0.350 to 0.453 depending on the arm when measured like the networks (Section 13.2), and 0.442 to 0.553 with the stricter ceiling (Section 13.7).

| Arm | n | Accuracy | Rate (Hz) | Spikes per correct classification | Selectivity |
|---|---|---|---|---|---|
| **Connectome · STDP + WTA** | 15 | **0.875 ± 0.039** | 17.74 | **6,278** | 0.952 |
| Configuration model · STDP + WTA | 15 | 0.768 ± 0.148 | 21.54 | 9,209 | 0.926 |
| Configuration model · static | 5 | 0.604 ± 0.050 | 10.32 | 5,325 | 0.901 |
| Connectome · static | 5 | 0.566 ± 0.082 | 10.38 | 5,784 | 0.913 |
| Erdős–Rényi · static | 5 | 0.444 ± 0.057 | 12.74 | 9,235 | 0.870 |
| Erdős–Rényi · STDP + WTA | 15 | 0.443 ± 0.080 | 33.94 | 25,175 | 0.915 |

The rate is the mean firing rate of the 1,239 neurons of the circuit during the test, not the calibration rate. The 50 neurons of the WTA pool are not counted. The arms with plasticity move away from the 10 Hz operating point as they learn, which is why accuracy has to be read together with the spikes per correct classification (Section 6). Selectivity is explained in Section 9.

The effect of topology is significant in both plasticity conditions. The ANOVA gives F = 8.39, p = 0.005 among the static arms and **F = 76.38, p < 0.00001** among the plastic ones.

![Classification accuracy by topology and plasticity](../docs/figures/05-accuracy-by-topology.png)

Light bars are the static arms and dark bars the arms with STDP + WTA, with error bars of ± one standard deviation. The dashed line is chance and the dotted line the input-only ceiling.

### The connectome with plasticity beats the other five arms

Contrasts paired by seed:

| Comparison | Δ accuracy | p | Cohen's d |
|---|---|---|---|
| vs Erdős–Rényi + STDP | **+0.433** | **< 0.00001** | 7.14 |
| vs Erdős–Rényi, static | **+0.431** | **0.00011** | 9.67 |
| vs connectome **without** STDP | **+0.309** | **0.0047** | 5.31 |
| vs configuration model, static | **+0.271** | **0.0016** | 6.56 |
| vs **configuration model + STDP** | **+0.107** | **0.0167** | 1.02 |

The last row is the decisive one. The configuration model keeps, almost exactly, the degree sequence of the connectome and only rewires where the connections go. It therefore rules out the most obvious alternative explanation, that the advantage comes from a few neurons with very many connections. A recent preprint, not yet peer reviewed, argues that topology advantages reported for connectome-constrained networks can disappear against such degree-preserving controls (Dhiman, 2026). With the first five seeds this difference was +0.156 and did not reach significance (p = 0.17). With fifteen it does. The ten extra seeds were added after that first result, and on them alone the connectome leads by +0.083, with p = 0.0593.

Two more checks apply to this contrast. The paired t-test assumes that the fifteen differences follow a normal distribution, and a Shapiro–Wilk test rejects that (p = 0.0153). The notebook therefore repeats the comparison with a Wilcoxon signed-rank test, which uses only the ranks of the differences, and it agrees (p = 0.0084). The 95% confidence interval of the mean difference runs from +0.023 to +0.192. It excludes zero, but not by much, and the configuration model matches or beats the connectome in 4 of the 15 seeds.

**Update, December 2026.** The revision ran this contrast again on 80 new seeds. The lead replicates, smaller, at +0.081 [+0.055, +0.107], and it does not come from the weights (Section 13.3). It holds for the published songs only. With songs whose pulses all have the same strength it is gone (Section 13.1).

---

## 4. The interaction between topology and plasticity

This is the central finding of the project. Topology and plasticity are the two factors of the design, and there is an **interaction** between them when the effect of one depends on the level of the other.

| Topology | Static | STDP + WTA | Δ | p |
|---|---|---|---|---|
| **Connectome** | 0.566 | **0.875** | **+0.309** | **0.0047** |
| Configuration model | 0.604 | 0.768 | +0.164 | 0.213 |
| Erdős–Rényi | 0.444 | 0.443 | −0.001 | 0.706 |

**The networks have identical size, density and weight distribution, and they learn with the same rule and the same parameters. Only the biological wiring improves significantly.** On the degree-preserving control the improvement exists but is not significant, and on the random network there is none. A direct test of the interaction compares the gains seed by seed, on the five seeds that the static and plastic arms share. It confirms the interaction against the random network (+0.330, p = 0.0114) but not against the degree-preserving control (+0.194, p = 0.0988). Without plasticity the configuration model is even slightly ahead of the connectome. With plasticity the order flips.

The answer to the research question is thus more specific than the hypothesis we started from. The structure of the wiring does more than carry the signal better. **It appears to decide whether local learning finds a useful solution**, most clearly against the random network.

The +0.309 compares the fifteen plastic seeds with the five static ones. On the five seeds both arms share, which are the ones the test uses, the gain is +0.314.

![Interaction between topology and plasticity](../docs/figures/05-topology-plasticity-interaction.png)

The left panel draws each topology from static to plastic, and the lines of the connectome and of the configuration model cross. The right panel sorts the gains by size and marks the significant one.

**Update, December 2026.** With 80 seeds per arm, plasticity helps the configuration model too, and by a lot (+0.226 against its static arm). The interaction against it is now significant, +0.109 [+0.076, +0.142], but about 0.06 of it comes from the WTA pool and not from STDP. STDP alone, measured against arms with the pool and no STDP, adds 0.045 more to the connectome than to the configuration model, less than the 0.05 we required before calling the wiring the substrate of learning (Section 13.3). With a random channel mapping, STDP + WTA adds no more to the connectome than to the configuration model (−0.024, p = 0.098), because the published mapping is what held the static connectome back (Section 13.4).

---

## 5. Convergence speed

**Convergence** is how quickly the readout learns. The network itself always learns from all 100 presentations; only the readout sees fewer. The training set has 100 presentations, 20 per song. We train the readout on the first 10, 25, 50, 75 and 100 of them and test it each time on the same test set. Five-class accuracy, chance = 0.200.

| Arm | 10 | 25 | 50 | 75 | 100 | 90 % of its final value |
|---|---|---|---|---|---|---|
| **Connectome · STDP** | **0.543** | **0.700** | **0.815** | **0.863** | **0.875** | 50 |
| Configuration model · STDP | 0.532 | 0.605 | 0.711 | 0.735 | 0.768 | 50 |
| Configuration model · static | 0.360 | 0.410 | 0.492 | 0.538 | 0.604 | 100 |
| Connectome · static | 0.336 | 0.376 | 0.470 | 0.528 | 0.566 | 75 |
| Erdős–Rényi · static | 0.242 | 0.304 | 0.370 | 0.422 | 0.444 | 75 |
| Erdős–Rényi · STDP | 0.301 | 0.357 | 0.407 | 0.430 | 0.443 | 50 |

The columns give the accuracy after each number of training presentations, averaged over the seeds of the arm. The notebook draws these curves and prints the last column.

**The connectome with plasticity is ahead at all five points of the curve.** With only ten presentations it already reaches 0.543, more than either of the two Erdős–Rényi networks reaches with all hundred.

The last column needs care. Reaching "90 % of its final value" is a threshold **relative to each network**, so a poor network crosses it early without that meaning anything. Erdős–Rényi with plasticity crosses it with the same 50 presentations as the connectome, only its final value is 0.443. What carries information is the height of the curve, not when it levels off.

![Convergence of the readout](../docs/figures/05-readout-convergence.png)

---

## 6. Spike efficiency

**Spike efficiency** is measured by the **spikes per correct classification**, all the spikes that the 1,239 neurons of the circuit fire during the test divided by the number of correct answers. On event-driven neuromorphic chips such as Loihi, energy is spent only when spikes occur (Davies et al., 2018; Schuman et al., 2022), so this count is a natural proxy for the activity a network needs.

| Arm | Spikes per correct classification |
|---|---|
| Configuration model · static | **5,325** |
| Connectome · static | 5,784 |
| **Connectome · STDP + WTA** | **6,278** |
| Configuration model · STDP | 9,209 |
| Erdős–Rényi · static | 9,235 |
| Erdős–Rényi · STDP | 25,175 |

Among the arms with plasticity the connectome is by far the most efficient. **It needs 4.0 times fewer spikes than the random network for twice the accuracy**, and 31.8 % fewer than the degree-preserving control while being more accurate.

The static connectome and the static configuration model spend fewer spikes than the connectome with plasticity, but they are much less accurate. Static Erdős–Rényi is not cheaper at all. Of the six arms, the connectome with plasticity offers the best balance between accuracy and cost.

**Update, December 2026.** The fair comparison is with the configuration model, not with the Erdős–Rényi graph, which breaks Dale's principle. On 80 new seeds the connectome with STDP + WTA needs 26% fewer spikes per correct answer than the configuration model, fewer in 78 seeds of 80 (Section 13.6).

![Spike efficiency](../docs/figures/05-spike-efficiency.png)

The left panel gives the spikes per correct answer, mean ± standard deviation, on a logarithmic axis. The right panel has one point per run, accuracy against cost, so the best networks sit at the top left.

These are spike counts compared between spiking networks. They are not an energy comparison with conventional networks, which phase 04 makes in its [comparison with conventional networks](../04-modeling/results.md#11-comparison-with-conventional-networks), and which comes out against the spiking networks.

---

## 7. Latency

**Latency** here is accuracy as a function of the **integration window**, the length of the response that the readout counts before deciding. It is the axis of difficulty of the task. It is also the latency that matters for a low-power device, where a shorter window means fewer spikes, less energy and less delay. Five-class task, **chance = 0.200**.

| Arm | 25 ms | 50 ms | 100 ms | 250 ms | 500 ms |
|---|---|---|---|---|---|
| **Connectome · STDP** | 0.423 | 0.545 | 0.717 | **0.875** | 0.877 |
| Configuration model · STDP | 0.404 | 0.468 | 0.659 | 0.768 | 0.806 |
| Configuration model · static | 0.444 | 0.376 | 0.462 | 0.604 | 0.562 |
| Connectome · static | 0.414 | 0.388 | 0.430 | 0.566 | 0.554 |
| Erdős–Rényi · static | 0.444 | 0.330 | 0.370 | 0.444 | 0.504 |
| Erdős–Rényi · STDP | 0.328 | 0.306 | 0.374 | 0.443 | 0.534 |

Two curves grow steadily, the connectome and the degree-preserving control, both with plasticity. Only the connectome's **levels off within the range**. It rises from 0.423 to 0.875 between 25 and 250 ms and gains almost nothing more with twice the time (0.877 at 500 ms). The degree-preserving control is still rising at the end of the range, so at 250 ms it has not reached its plateau yet.

There is a plausible mechanical reading. A 250 ms window holds between about four song pulses (at an interval of 65 ms) and ten (at 25 ms), enough evidence to estimate a rhythm.

**Update, December 2026.** The window also holds a different number of pulses of a different strength for each song, and the revision showed that the lead of the connectome does not come from reading the rhythm (Section 13.1). At 25 ms the input layer alone, read like the networks, names 0.48 to 0.52 of the songs and beats every network (Section 13.2).

The other four curves dip between 25 and 50 ms and then rise more slowly and less regularly, to end between 0.504 and 0.562 at 500 ms. At 25 ms every arm sits between 0.328 and 0.444, well above chance, and the order between arms there says little. From 50 ms on, the connectome with plasticity leads the whole curve.

![Accuracy against integration window](../docs/figures/05-latency-integration-window.png)

The shaded bands are the spread across seeds of the plastic arms (± one standard deviation, population formula).

---

## 8. Difficulty gradient

Here the readout only chooses between **two** songs, not among five, so **the chance level of this section is 0.500**. These are pairwise accuracies, and they are not compared with the five-class accuracies of Sections 3 and 7. The five pairs come from the same responses, by restricting the readout to two classes, with no new simulation.

What orders the pairs from left to right is not the difference in milliseconds but the **relative difference**. The last two pairs are both 10 ms apart. Ten milliseconds on a base of 35 is 29 % of the interval, and on a base of 45 only 22 %. This is Weber's law, by which what is registered of a change is its proportion, not its absolute size (Gibbon, 1977). The series runs from 160 % for 25 vs 65 ms down to 22 %.

| Arm | 25 vs 65 | 25 vs 55 | 35 vs 55 | 35 vs 45 | 45 vs 55 |
|---|---|---|---|---|---|
| **Connectome · STDP** | **1.000** | **0.997** | **0.998** | **0.983** | **0.955** |
| Configuration model · STDP | 0.990 | 0.995 | 0.983 | 0.950 | 0.927 |
| Configuration model · static | 0.980 | 0.995 | 0.970 | 0.900 | 0.785 |
| Connectome · static | 0.970 | 0.920 | 0.900 | 0.810 | 0.750 |
| Erdős–Rényi · STDP | 0.933 | 0.905 | 0.848 | 0.672 | 0.682 |
| Erdős–Rényi · static | 0.920 | 0.910 | 0.845 | 0.630 | 0.650 |

Pairwise accuracy, chance = 0.500. Static arms: 5 seeds; arms with STDP: 15.

The pair **35 vs 55 ms** sets a song typical of *D. melanogaster*, whose interval is about 34 ms, against one in the range reported for *D. simulans*, 50 to 65 ms (Bennet-Clark & Ewing, 1969; Deutsch et al., 2019). **The connectome with plasticity tells them apart with an accuracy of 0.998.** On the hardest pair, 45 vs 55 ms, it keeps 0.955, while the random network with plasticity stays at 0.682.

In four of the six arms the hardest pair comes out worse than 35 vs 45 ms, as the relative difference predicts. The two Erdős–Rényi arms are the exception, with the two hard pairs close to each other and the hardest one slightly better.

![Difficulty gradient](../docs/figures/05-difficulty-gradient.png)

---

## 9. Representation: selectivity and coverage

Two measures describe how a network represents a song, beyond whether it gets it right. **Selectivity** is the population sparseness of the response of the readout neurons to a presentation, S = [1 − (Σr/n)² / Σ(r²/n)] / (1 − 1/n), where r are the spike counts of the n neurons. It is the normalized Treves–Rolls measure (Treves & Rolls, 1991; Vinje & Gallant, 2000) computed across neurons (Willmore & Tolhurst, 2001). It is 0 when all neurons respond equally and 1 when a single neuron responds. **Coverage** is the percentage of readout neurons that fire at least once during a presentation.

| Arm | Selectivity | Coverage (%) |
|---|---|---|
| Connectome · STDP | **0.952** | 5.851 |
| Configuration model · STDP | 0.926 | 11.176 |
| Erdős–Rényi · STDP | 0.915 | 11.834 |
| Connectome · static | 0.913 | 19.155 |
| Configuration model · static | 0.901 | 21.847 |
| Erdős–Rényi · static | 0.870 | 30.237 |

Plasticity raises selectivity and lowers coverage in all three wirings. The connectome with plasticity reaches the highest selectivity and the lowest coverage of the six arms. On average about 65 of its 1,116 readout neurons fire during a song.

The two numbers are tied. A response spread evenly over that small fraction of neurons would already have a selectivity of about 0.94, so most of the high selectivity comes from how few neurons respond. Selectivity on its own therefore does not show that the neurons have specialized. What we can say is that learning concentrates the response on a small group. In the connectome that small group is also the one that classifies best (Section 3), at the lowest spike cost among the plastic arms (Section 6). The network as a whole stays active, at 17.74 Hz on average. Its activity is concentrated, not low.

**Update, December 2026.** On 80 new seeds the 66 readout neurons that respond fire at about 278 Hz each over the 250 ms. The code is sparse across neurons, not in time (Section 13.6).

![Selectivity and coverage](../docs/figures/05-representation.png)

---

## 10. Weight stability

| Arm | Mean \|Δw\| | Final drift |
|---|---|---|
| Connectome + STDP | 0.543 | **0.0124** |
| Erdős–Rényi + STDP | 0.602 | 0.0252 |
| Configuration model + STDP | **0.858** | 0.0146 |

Fifteen seeds per arm. The **mean absolute weight change** |Δw| says how far learning moved the weights, and the **drift** of the mean weight over the last 20 % of training says whether they were still moving at the end. A small drift means that learning settled.

All three networks change their weights substantially, and all three settle. Only in the connectome does that change bring a significant gain in accuracy. The connectome moves its weights the least and ends with the smallest drift. **It does not learn more. It learns better.**

**Update, December 2026.** With every static arm on fifteen seeds, and on 80 new seeds, the change of weights brings a significant gain to the configuration model too (Sections 13.3 and 13.6). What still holds is that the connectome moves its weights the least for the highest accuracy.

![Weight change against accuracy](../docs/figures/05-weight-change-vs-accuracy.png)

One point per seed. The connectome and Erdős–Rényi move their weights by similar amounts but sit at very different accuracies, and the configuration model spreads along both axes. How much the weights move does not predict accuracy.

---

## 11. Robustness

We checked the result against the three sources of variation of the design.

**Seeds.** The connectome with plasticity has fifteen independent repetitions. Their mean is 0.875 with a standard deviation of 0.039, they range from 0.800 to 0.950, and **every one** of them beats the input-only ceiling.

**Mapping of filterbank channels onto input neurons.** The 32 channels of the auditory filterbank have to be assigned to the 123 input neurons. We compared four mappings with five seeds each. The default one is anchored to the two vibration-sensitive subgroups of JO neurons (Kamikouchi et al., 2009; Matsuo et al., 2014). JO-B, which prefers low frequencies, takes the low channels, and JO-A, which carries the high-frequency responses, takes the high ones. The others are its inverse, the order of FlyWire identifiers (`root_id`) and a random assignment.

| Mapping | Static | STDP + WTA |
|---|---|---|
| Anchored (JO-B low, JO-A high) | 0.566 ± 0.082 | 0.880 ± 0.048 |
| Anchored, inverted | 0.758 ± 0.044 | 0.900 ± 0.040 |
| `root_id` order | 0.676 ± 0.044 | 0.892 ± 0.016 |
| Random assignment | 0.736 ± 0.045 | 0.920 ± 0.029 |

With all four mappings the connectome with plasticity stays between 0.880 and 0.920, far above the input-only ceiling. The main results use the anchored mapping, which on this task is the **least favorable** of the four for the accuracy of the connectome, with and without plasticity. Only the connectome was run with the four mappings, and the controls used the anchored one. These runs show that the accuracy of the connectome does not depend on the mapping, not that its advantage over the controls does not. Its gain from plasticity also varies, from +0.142 to +0.314 on these five seeds. The anchored arm with plasticity is the main arm on its first five seeds, which the code reproduces exactly, so it gives 0.880 here against 0.875 over fifteen seeds.

**Update, December 2026.** The revision ran the configuration model with a random mapping too, each arm at its own gain, on 80 new seeds. The lead of the connectome with plasticity holds, at +0.073. Without plasticity the connectome now leads as well, by 0.097, because the random mapping lifts its static arm and leaves the control where it was (Section 13.4).

**Contact threshold.** The subgraph keeps only connections formed by at least 5 synaptic contacts. We rebuilt it at thresholds of 1, 3, 5 and 10 contacts and recalibrated the operating point at each one. The advantage of the connectome over the random network, both with plasticity, holds across the usable range, with **+0.680** at ≥ 3, **+0.397** at ≥ 5 and **+0.370** at ≥ 10 contacts. These are the values the notebook prints. The sweep compares the connectome only with Erdős–Rényi, with three seeds per arm and no statistical test. At threshold 1 the random network cannot be brought to the common operating point, so that row is not comparable. The details of the sweep are in [Robustness to the contact threshold](../04-modeling/results.md#10-robustness-to-the-contact-threshold) in the phase 04 results.

---

## 12. Conclusions of the published evaluation

This section keeps the conclusions as published, on seeds 0 to 14. The conclusions that hold after the revision are in Section 14.

**The connectome combined with STDP is the best of the three wirings on the auditory task.** It leads in accuracy and representation, and among the arms with plasticity it is also the cheapest in spikes.

1. **Accuracy.** It reaches 0.875 ± 0.039 and beats each of the other five arms with statistical significance, including the control that keeps, almost exactly, the degree sequence (+0.107, p = 0.0167, d = 1.02).
2. **Spike efficiency.** It needs 6,278 spikes per correct answer against the 25,175 of the random network with the same plasticity, four times fewer for twice the accuracy. The two static arms that spend fewer spikes are much less accurate.
3. **Representation.** Its response is the most selective and the most concentrated of the six arms. Selectivity alone does not prove specialization, but the small group of neurons that carries the response is also the one that classifies best.

It also brings a finding that was not in the starting hypothesis. **Plasticity pays off significantly only on the biological wiring.** The same rule, with the same parameters, is applied to networks of identical size, density and weight distribution. It significantly improves the connectome (+0.309, p = 0.0047) and leaves the random network where it was (−0.001, p = 0.706). Its gain on the degree-preserving control is about half as large and not significant, and the direct test of the interaction against that control does not reach significance (p = 0.0988).

The pair of songs that sets a typical *D. melanogaster* interval against one in the range of *D. simulans* is told apart with an accuracy of 0.998, against a two-class chance level of 0.500.

The accuracy of the connectome holds across seeds, channel mappings and contact thresholds, within the limits listed below, and it is always measured against a known input-only ceiling. The accuracy reported is computed by the network, not information that arrived already solved.

**Update, December 2026.** The revision tested the main claim with songs whose pulses all have the same strength (Section 13). With them the connectome has no advantage over the configuration model. Several claims of this section hold for the published songs only, and some no longer hold. The revision also measured the input-only ceiling the way the networks are read, and it is higher than 0.223. The connectome with STDP + WTA stays far above its own, by 0.429. The Erdős–Rényi graph with STDP + WTA does not beat its own (Section 13.2). With the stricter ceiling of Section 13.7, neither Erdős–Rényi arm does. Finally, on 80 new seeds plasticity helps the configuration model significantly as well, so it does not pay off only on the biological wiring. The lead of the connectome with STDP + WTA replicates at +0.081, and it comes from the wiring, not from the weights (Section 13.3). With a random channel mapping the connectome leads with and without plasticity, and plasticity helps both wirings equally (Section 13.4). The Erdős–Rényi graph does better once each of its neurons keeps one sign, through the WTA pool and not through STDP (Sections 13.5 and 13.7). The fair comparison of spikes is with the configuration model, against which the connectome needs 26% fewer per correct answer, not four times fewer (Section 13.6).

---

## 13. The December 2026 revision

Notebook: [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) · Rules: [`preregistration.md`](preregistration.md) · Runs: [`../04-modeling/outputs/revision/`](../04-modeling/outputs/revision/)

A co-author reviewed the manuscript the way a referee would, and some of his points needed new experiments. Their rules were written down before each run, in the preregistration. The claims rest on 80 seeds, 15 to 94, that the first version had not used. Seeds 15 to 44 had been run before by a C version of the model, and Section 13.7 checks every test without them. Sections 1 to 12 keep the published numbers. This section adds what the revision found, one experiment at a time, and Section 13.7 what a second round of the review asked for. In Sections 13.1 to 13.6 the spikes per correct answer cover the 1,239 neurons of the circuit. Section 13.7 adds the 50 neurons of the WTA pool. The counts grow, but no comparison changes its direction.

The revision works with two tasks. The **published songs** are the ones of Sections 1 to 12. In the **interval-only songs** every pulse has the same strength, so only the spacing between pulses tells the songs apart.

### 13.1 Songs that differ only in the interval (E3)

Figure: `docs/figures/05-revision-interval-only.png`

In the published songs a slow song has fewer pulses, and each pulse is stronger, so its peak rate is 285.3 Hz against 115.8 Hz for the fastest song (288 and 117 Hz on average over the jittered songs of seeds 15 to 94). A network could tell the classes apart by strength and not by interval. Experiment E3 of the revision takes that cue away. Every pulse has the same strength, and every song has four pulses, read at 250 ms (`interval4`). A second set of songs has 3 to 7 pulses, drawn for each repetition, and is read at 500 ms (`interval_rand`). Before any network ran, a script checked that the five classes get the same input spikes and the same peak rate, and that the input layer alone stays at chance.

#### The connectome loses its lead

Each row compares the connectome with the configuration model, both with STDP + WTA, seed by seed. The p-values are corrected with Holm's method over the three rows.

| Test | Songs and gains | Connectome | Configuration model | Difference [95% CI] | dz | p (Holm) | Seeds won by the connectome |
|---|---|---|---|---|---|---|---|
| H3.1 | `interval4`, gains for 10 Hz | 0.539 | 0.745 | −0.207 [−0.237, −0.177] | −1.54 | 1.9 × 10⁻²² | 4 of 80 |
| H3.2 | `interval4`, best gain of each | 0.706 | 0.725 | −0.019 [−0.053, +0.014] | −0.13 | 0.26 | 28 of 80 |
| H3.3 | `interval_rand`, gains for 10 Hz | 0.383 | 0.600 | −0.217 [−0.238, −0.196] | −2.31 | 4.6 × 10⁻³³ | 0 of 80 |

At the gains that bring each network to 10 Hz, the configuration model wins by about 0.21 with both sets of songs. When each wiring gets its best gain, the two come out equivalent. The difference stays inside ±0.05, five test songs out of 100, with 90% confidence (TOST p = 0.037). The rank test of H3.2 gives p = 0.02, so the configuration model may still be a little ahead there, by 0.053 at most. By the rules fixed beforehand this is **E3-NO**. When only the interval tells the songs apart, the connectome has no advantage over the configuration model.

![Songs that differ only in the interval](../docs/figures/05-revision-interval-only.png)

#### The networks do read the interval

The input layer alone stays near chance. We read it the way the networks are read, as LIF neurons driven at each of the 13 gains of E3. Its 123 neurons then score between 0.203 and 0.226, and its total spike count between 0.199 and 0.265. Every arm of every run beats the ceiling of its own gain, seed by seed, by +0.18 to +0.54, with the paired 95% CI above zero. So the result is valid. The networks compute something that their input does not give away.

#### Where the gap at 10 Hz comes from

The connectome depends much more on its input gain. On the tuning seeds its accuracy with STDP + WTA goes from 0.402 at twice its 10 Hz gain to 0.705 at half of it. The configuration model peaks at 0.75 times its gain (0.736) and moves less. The calibration to 10 Hz, kept from the published work, therefore puts the connectome far from its best in this task. That is why H3.2 gives each wiring its own best gain.

The best gain of the connectome sat at the lowest point of the grid, so after the confirmatory run we went further down. This step is exploratory, and its rule was written into the preregistration first. On the tuning seeds the connectome peaked at 0.25 times its 10 Hz gain, with 0.763. On the 80 confirmatory seeds that gain gives 0.697. It stays 0.029 behind the configuration model at its best gain (95% CI from −0.060 to +0.003, p = 0.071), and no better than the connectome at 0.5 (−0.010, p = 0.45). The 0.763 was partly luck in the choice. A lower gain does not rescue the connectome.

#### What plasticity adds

At the best gains, STDP + WTA adds +0.246 to the connectome and +0.231 to the configuration model, each against its own static arm. At the gains for 10 Hz it adds +0.061 to the connectome and +0.270 to the configuration model. The Erdős–Rényi graph gets nothing from it (−0.008, p = 0.64), as with the published songs, and it ends 0.295 below the configuration model.

Without learning, the wirings are close. The static connectome and the static configuration model differ by +0.002 at 10 Hz (p = 0.79), by +0.012 with 3 to 7 pulses (p = 0.12) and by −0.035 at their best gains (p = 0.0001).

At the best gains the connectome is the cheaper of the two. It needs 7,188 spikes per correct answer against 10,549 for the configuration model (difference −3,361, p = 8 × 10⁻⁶). At 0.25 times its gain it needs 5,579. It then fires at 12.3 Hz, against 22.8 Hz for the configuration model at its best gain. So the connectome reaches almost the same accuracy with about half the spikes. At the gains for 10 Hz it needs more, 12,012 against 10,785.

#### A hint about the published lead

This part is exploratory. Before 250 ms the pulses have not all arrived, so the number heard so far still names the class. At 100 ms the 25 ms song has had four pulses and the 65 ms song two. In that window, at the best gains, the connectome is ahead by +0.104 (p = 1.4 × 10⁻¹¹), and at 50 ms by +0.082. Once every pulse is in and only the timing is left, the lead is gone. This fits the idea that the connectome is good at reading how much input arrives, and that part of its published lead came from the strength of the pulses. E2 showed that the class rides on the amount of input in the published songs (Section 13.2). No experiment tested directly whether the connectome reads it better.

#### What changes in our conclusions

- **The connectome with STDP beats the configuration model only with the published songs**, where the strength of the pulses changes with the class. When only the interval changes, the two are equivalent at their best gains, and the connectome is worse at the published operating point. A lower gain, tried afterwards, does not change this.
- **Plasticity does not pay off only on the biological wiring.** With these songs it helps the configuration model as much as the connectome, or more.
- **What holds is narrower.** In both tasks, STDP + WTA helps the two wirings that keep the degree sequence of the connectome and does nothing for the Erdős–Rényi graph. The networks score far above their own input, so they compute.
- **The connectome keeps an edge in cost.** It reaches almost the same accuracy with fewer spikes per correct answer. That is 32% fewer than the configuration model at the preregistered best gains, and 47% fewer at 0.25 times its gain.
- **The pair of species stays easy.** At the best gains the 35 vs 55 ms pair reaches 0.970 in the connectome and 0.947 in the configuration model.

### 13.2 How much the input tells on its own (E2)

Figure: `docs/figures/05-revision-ceiling-by-window.png`

The published ceiling, 0.223, read the Poisson spikes of the input over the whole 500 ms of a song. The networks are read another way. Their input neurons are LIF neurons, driven at the gain of each arm, and the readout counts spikes over 250 ms. Experiment E2 measures the ceiling the way the networks are read. It runs the network with every recurrent weight at zero and no WTA pool, so only the 123 input neurons fire. It does this at the five gains of the six published arms, with the published songs. The six arms ran again on seeds 0 to 94, and their 60 published runs came out the same, number for number.

#### The ceiling is higher than we published

| Gain (nA) | Arm | 25 ms | 50 ms | 100 ms | 250 ms | 500 ms |
|---|---|---|---|---|---|---|
| 5.088 | Erdős–Rényi · static | 0.484 | 0.331 | 0.280 | 0.354 | 0.413 |
| 6.334 | Configuration model · static | 0.520 | 0.368 | 0.306 | 0.350 | 0.282 |
| 10.075 | Connectome · static | 0.509 | 0.361 | 0.296 | 0.397 | 0.442 |
| 15.062 | Configuration model and Erdős–Rényi · STDP + WTA | 0.517 | 0.376 | 0.310 | 0.424 | 0.464 |
| 17.556 | Connectome · STDP + WTA | 0.510 | 0.368 | 0.306 | 0.453 | 0.511 |

Readout on the 123 input neurons, mean over seeds 15 to 94. Chance is 0.200.

At 250 ms the input alone names 0.350 to 0.453 of the songs, and more at a higher gain. Two things kept the published number low. It used a 500 ms window, where the Poisson readout falls to 0.201 (at 250 ms it gives 0.310). And it read the input before the LIF neurons, which change what the input tells, as shown further down.

#### Five arms of six compute beyond their input

Each row is one arm minus its own ceiling, seed by seed, at 250 ms. The p-values are corrected with Holm's method over the six rows.

| Test | Arm | Network | Its ceiling | Difference [95% CI] | dz | p (Holm) | Seeds won by the network |
|---|---|---|---|---|---|---|---|
| H2.1 | Connectome · static | 0.548 | 0.397 | +0.151 [+0.139, +0.163] | 2.83 | 4.8 × 10⁻³⁹ | 80 of 80 |
| H2.2 | Connectome · STDP + WTA | 0.882 | 0.453 | +0.429 [+0.417, +0.441] | 8.03 | 6.4 × 10⁻⁷³ | 80 of 80 |
| H2.3 | Configuration model · static | 0.576 | 0.350 | +0.226 [+0.207, +0.245] | 2.61 | 9.9 × 10⁻³⁷ | 80 of 80 |
| H2.4 | Configuration model · STDP + WTA | 0.801 | 0.424 | +0.377 [+0.354, +0.400] | 3.62 | 1.1 × 10⁻⁴⁶ | 80 of 80 |
| H2.5 | Erdős–Rényi · static | 0.426 | 0.354 | +0.072 [+0.055, +0.089] | 0.95 | 1.9 × 10⁻¹² | 66 of 80 |
| H2.6 | Erdős–Rényi · STDP + WTA | 0.449 | 0.424 | +0.025 [−0.001, +0.050] | 0.22 | 0.055 | 47 of 80 |

Five hold. The Erdős–Rényi graph with STDP + WTA does not, and the rank test agrees (p = 0.15). Its bootstrap interval, from +0.001 to +0.050, just misses zero, but the preregistered decision rests on the t-test (see the deviations of the preregistration). On the published seeds, 0 to 14, it sits 0.001 above its ceiling. By the rule fixed beforehand, we no longer say that this arm computes anything beyond its input.

**Update, 27 December 2026.** The second round of the review asked for a stricter ceiling, the better of this readout and the single sum of spikes described below (Section 13.7). Against it, four arms of six beat their input, the connectome and the configuration model with and without learning. The two Erdős–Rényi arms do not.

![Each network against its own input](../docs/figures/05-revision-ceiling-by-window.png)

Solid lines are the networks, dashed lines their own input read alone at the same gain and window. The grey dotted line is the published ceiling.

#### In short windows the input wins

At 25 ms the input alone beats every network, by 0.044 for the static Erdős–Rényi graph and up to 0.193 for the Erdős–Rényi graph with STDP + WTA. Every published song starts with a pulse, and a slow song has stronger pulses. In the first 25 ms each song has played about one pulse, and its strength names the class. The networks do not pass that on. By 50 ms the connectome and the configuration model are ahead of their input again. The static Erdős–Rényi graph is level with it, and the one with STDP + WTA still trails it by 0.075.

#### One number does better than 123

This part is secondary. A cruder readout of the input, one feature that sums every spike of the input layer, does better than the readout of the 123 neurons. It names 0.65 to 0.69 of the songs at 25 ms, 0.44 to 0.55 at 250 ms and 0.38 to 0.74 at 500 ms. The 123-neuron readout has 100 training songs to fit 123 weights per class. The single sum needs one.

| Arm | Network − total count, 250 ms | Network − total count, 500 ms |
|---|---|---|
| Connectome · static | +0.065 [+0.053, +0.077] | −0.093 [−0.107, −0.079] |
| Connectome · STDP + WTA | +0.330 [+0.316, +0.344] | +0.150 [+0.137, +0.164] |
| Configuration model · static | +0.132 [+0.112, +0.151] | +0.195 [+0.176, +0.213] |
| Configuration model · STDP + WTA | +0.338 [+0.315, +0.361] | +0.172 [+0.149, +0.194] |
| Erdős–Rényi · static | −0.015 [−0.031, +0.000] | −0.133 [−0.152, −0.115] |
| Erdős–Rényi · STDP + WTA | −0.014 [−0.036, +0.008] | −0.124 [−0.151, −0.097] |

The total is informative because of the LIF input neurons. Every song has the same mean Poisson rate, so the Poisson total over 500 ms stays at chance (0.20). The LIF neurons do not keep that balance. The 65 ms song, with the strongest pulses, ends up with 9 to 13% fewer input spikes than the others. So in the published songs the class is carried in how much input arrives, and not only in when. That fits what E3 found (Section 13.1). At 250 ms the connectome and the configuration model beat the single number and the two Erdős–Rényi arms do not.

#### The input neurons inside the network

This part is secondary. Inside the networks with STDP + WTA, the 123 input neurons read better than they do alone, 0.628 against 0.453 in the connectome and 0.606 against 0.424 in the configuration model, at 250 ms. There they also get feedback from the circuit and from the WTA pool.

#### What changes in our conclusions

- **The ceiling of 0.223 goes.** Each arm is read against its own, measured through the LIF input neurons at the gain of the arm and over the same 250 ms. That gives 0.350 to 0.453.
- **"Every network computes something" goes.** Five arms of six do. The Erdős–Rényi graph with STDP + WTA stays at the level of its input. With the stricter ceiling of Section 13.7 four arms do, and neither Erdős–Rényi arm.
- **In short windows the input alone beats the networks.** At 25 ms it does so with the readout of the networks, by 0.04 to 0.19, and with a single sum of spikes, by 0.21 to 0.36.
- **The comparisons between wirings stay as they were.** E2 changes the yardstick, not the runs. The connectome with STDP + WTA is still the arm furthest above its own input.
- **A lesson of method.** A ceiling is a fair yardstick only if it is measured like the networks, with the same window, the same input neurons and the same gain.

### 13.3 Wiring, weights, WTA and STDP, one at a time (E1)

Figures: `docs/figures/05-revision-factorial-extended.png` and `docs/figures/05-revision-weights-2x2.png`

The published lead of the connectome over the configuration model, +0.107, compared two networks that differ in more than the wiring. The connectome keeps the weights of its own synapses, while the controls draw every weight at random within its polarity. And the arms with plasticity switch on STDP and the WTA pool at the same time. Experiment E1 pulls these apart. It goes back to the published songs and adds two wirings. In one, the connectome keeps every connection but draws its weights like the controls do (Ks). In the other, the configuration model keeps the real weights of each sending neuron (Ft).

| | Real weights of each neuron | Weights drawn within the polarity |
|---|---|---|
| Real wiring | connectome (K) | connectome with shuffled weights (Ks) |
| Configuration wiring | configuration model with tied weights (Ft) | configuration model (F) |

The Erdős–Rényi graph (R) runs as a reference. Each wiring runs static, with the WTA pool alone and with STDP + WTA. The WTA-only arm takes the gain of the STDP arm of its wiring, so the two differ in STDP and nothing else. A second WTA-only arm gets its own gain for 10 Hz. That makes twenty arms and 1,900 runs, on seeds 0 to 94.

#### Accuracy of the twenty arms

| Wiring | Static | WTA only | WTA only, own gain | STDP + WTA |
|---|---|---|---|---|
| Connectome (K) | 0.548 | 0.584 | 0.589 | **0.882** |
| Connectome, shuffled weights (Ks) | 0.609 | 0.613 | 0.637 | 0.878 |
| Configuration model, tied weights (Ft) | 0.522 | 0.468 | 0.495 | 0.815 |
| Configuration model (F) | 0.576 | 0.548 | 0.551 | 0.801 |
| Erdős–Rényi (R) | 0.426 | 0.474 | 0.480 | 0.449 |

Mean accuracy at 250 ms over seeds 15 to 94. Chance is 0.200. The standard deviations, from 0.041 to 0.100, are in the notebook.

STDP is what lifts a network, as long as its neurons keep one sign (Section 13.5). The WTA pool alone moves accuracy by a few hundredths at most.

**Update, 27 December 2026.** Not quite. The random graph with one sign per neuron got a WTA-only arm in the second round, and STDP adds nothing to it beyond the pool (Section 13.7). STDP lifts the two wirings that keep the degree sequence.

![Five wirings in four modes](../docs/figures/05-revision-factorial-extended.png)

Bars are means with their 95% CI. The dark line on each bar is the input-only ceiling at the gain of that arm.

#### The published lead holds, and the weights do not explain it

Six preregistered tests, corrected together with Holm's method. H1.5 asks for equivalence, so its p-value is the one of the TOST with a margin of ±0.05.

| Test | Contrast, STDP + WTA unless said | Difference [95% CI] | dz | p (Holm) | Seeds won |
|---|---|---|---|---|---|
| H1.1 | K − F | +0.081 [+0.055, +0.107] | 0.70 | 6.2 × 10⁻⁸ | 63 of 80 |
| H1.2 | K − Ft | +0.067 [+0.050, +0.084] | 0.88 | 6.1 × 10⁻¹¹ | 64 of 80 |
| H1.3a | K, STDP + WTA − WTA only | +0.298 [+0.280, +0.315] | 3.73 | 1.4 × 10⁻⁴⁷ | 80 of 80 |
| H1.3b | F, STDP + WTA − WTA only | +0.253 [+0.231, +0.275] | 2.52 | 2.1 × 10⁻³⁵ | 77 of 80 |
| H1.4 | what STDP adds to K − what it adds to F | +0.045 [+0.013, +0.076] | 0.32 | 0.0056 | 48 of 80 |
| H1.5 | K − Ks | +0.004 [−0.011, +0.019] | 0.06 | 6.2 × 10⁻⁸ (equivalence) | 39 of 80 |

The lead replicates on 80 new seeds. It is smaller than published, +0.081 against +0.107, and well inside the published 95% CI (+0.023 to +0.192). It also holds against the configuration model with the real weights (H1.2). The connectome with shuffled weights scores the same as the connectome (H1.5). The 90% CI of that difference, −0.009 to +0.017, sits well inside ±0.05.

The two-by-two design shows where the lead comes from. With STDP + WTA, moving from the configuration wiring to the real one adds 0.077 when the weights are drawn (Ks − F, p = 1.5 × 10⁻⁹) and 0.067 when they are real (K − Ft). Changing how the weights are assigned does almost nothing, +0.004 on the real wiring and +0.014 on the configuration wiring (Ft − F, p = 0.34). By the rules fixed beforehand, the wiring adds something beyond the degrees and the weights.

![Wiring and weights, two by two](../docs/figures/05-revision-weights-2x2.png)

Each line joins two wirings that place their connections the same way. Moving along a line changes only how the weights are assigned.

#### STDP helps both wirings

STDP adds 0.298 to the connectome and 0.253 to the configuration model, each against its own WTA-only arm. It adds 0.265 to Ks and 0.348 to Ft. So the published sentence "plasticity pays off significantly only on the biological wiring" goes. With five static seeds it had looked that way. With eighty it does not.

The Erdős–Rényi graph is the exception. STDP takes 0.025 from it (p = 0.026), as in the published runs.

Does STDP help the connectome more? A little. Its gain is 0.045 larger than that of the configuration model (H1.4). That is significant, but smaller than the 0.05 we required before calling the wiring the substrate of learning. It is not equivalent to zero either, since the 90% CI runs from +0.019 to +0.071 (TOST p = 0.37). So by the rules fixed beforehand we can no longer state that claim, and we cannot rule it out.

#### Part of the published interaction was the WTA pool

The published interaction compared what plasticity adds to the connectome and to the configuration model, each against its static arm, with five pairs of seeds. With fifteen pairs, on seeds 0 to 14, it is +0.137 [+0.043, +0.232]. On seeds 15 to 94 it is +0.109 [+0.076, +0.142]. Measured against the WTA-only arms, the same contrast is H1.4, +0.045.

The gap is the pool. Without STDP, the WTA pool helps the connectome (+0.037, p = 9 × 10⁻⁵) and hurts the configuration model (−0.027, p = 0.002). The static arms have no pool, so the published contrast counted that part as plasticity. About 0.06 of the 0.109 comes from the pool, and 0.045 from STDP.

#### Without learning, the real wiring gives nothing, with this mapping

Static, the connectome is 0.028 behind the configuration model (p = 0.003). The best static arm is the connectome with shuffled weights, 0.609, ahead of the connectome by 0.061 (p = 8 × 10⁻¹¹). The real weights also cost the configuration wiring 0.053 (Ft − F, p = 2 × 10⁻⁶). With frozen weights, then, the real weights hurt and the real wiring does not help. With the published channel mapping, only STDP turns the wiring into an advantage. With a random mapping the static connectome leads too (Section 13.4).

#### The connectome learns with the fewest spikes

| Wiring, STDP + WTA | Spikes per correct answer |
|---|---|
| Connectome (K) | 6,314 |
| Connectome, shuffled weights (Ks) | 7,397 |
| Configuration model, tied weights (Ft) | 7,582 |
| Configuration model (F) | 8,523 |
| Erdős–Rényi (R) | 25,097 |

The connectome needs 2,208 fewer spikes per correct answer than the configuration model, 26% fewer (p = 7 × 10⁻¹²). It also needs 1,083 fewer than the connectome with shuffled weights, which scores the same. Here the weights do matter. They do not change how much the network learns, but with the real weights it gets there with fewer spikes.

#### Every window

With STDP + WTA the connectome is level with the configuration model at 25 ms (−0.002, p = 0.69), when each song has played about one pulse. It leads by 0.075 at 50 ms, 0.057 at 100 ms, 0.081 at 250 ms and 0.051 at 500 ms. The accuracy at every window, and for every pair of songs, is in the notebook.

#### Each arm against its own input

Read against the input-only ceiling of its own gain (Section 13.2), 17 arms of 20 score above it at 250 ms (Section 13.7 repeats the count with the stricter ceiling). The Erdős–Rényi graph with STDP + WTA stays level with its input (+0.025, p = 0.055), as E2 found. Two WTA-only arms at their own gain fall below theirs, the Erdős–Rényi graph (−0.038) and the configuration model with tied weights (−0.021). They need 30 and 35 nA to reach 10 Hz, and at those gains the input alone names 0.52 of the songs.

#### The matched optimization

This part is secondary. A gain set for 10 Hz need not suit every wiring equally, as E3 showed. So the connectome and the configuration model, static and with STDP + WTA, also ran at their best gain. We picked it on the tuning seeds 100 to 109, from 0.25 to 2 times the gain for 10 Hz. Three arms did best at 2, the top of the grid. By the preregistered rule they also ran at 3, and the two static ones then at 4, the last point allowed. In the end every arm peaked inside its grid. The four winners ran on seeds 15 to 94.

| Arm | Best gain | Accuracy | Spikes per correct answer | Rate (Hz) |
|---|---|---|---|---|
| Connectome · static | 3 × 10 Hz gain (30.2 nA) | 0.644 | 10,632 | 22.0 |
| Configuration model · static | 3 × 10 Hz gain (19.0 nA) | 0.649 | 11,481 | 23.8 |
| Connectome · STDP + WTA | 0.75 × 10 Hz gain (13.2 nA) | 0.873 | 6,068 | 17.0 |
| Configuration model · STDP + WTA | 2 × 10 Hz gain (30.1 nA) | 0.823 | 9,408 | 25.0 |

With STDP + WTA the connectome still leads, by 0.050 [+0.031, +0.068] (p = 1.2 × 10⁻⁶, 60 seeds of 80), and it needs 35% fewer spikes per correct answer. Static, the two are equivalent at their best gains, −0.005 with a 90% CI from −0.017 to +0.008. So the lead with learning does not come from the operating point, and without learning there is still none.

The static arms gain the most from the search, 0.097 for the connectome and 0.073 for the configuration model. They simply fire more, at 22 to 24 Hz instead of 10. The connectome with STDP + WTA scored 0.903 at its best gain on the tuning seeds, but on the new seeds it gives 0.873, no better than at its gain for 10 Hz (−0.009, p = 0.25).

#### What changes in our conclusions

- **The published lead replicates, for the published songs.** On 80 new seeds the connectome with STDP + WTA beats the configuration model by 0.081, not 0.107. With interval-only songs it does not (Section 13.1).
- **The lead comes from the wiring, not from the weights.** Shuffling the weights of the connectome leaves its accuracy where it was, and the real weights do not help the configuration model.
- **STDP helps both wirings that keep the degrees.** "Plasticity pays off significantly only on the biological wiring" goes.
- **"The wiring is the substrate of learning" is not supported.** STDP adds 0.045 more to the connectome, below the 0.05 we required, and part of the published interaction was the WTA pool.
- **Without learning, the real wiring gives no advantage, with the published mapping.** The static connectome is slightly behind the configuration model. With a random mapping it is ahead (Section 13.4).
- **The connectome learns with the fewest spikes,** 26% fewer per correct answer than the configuration model. Counting the spikes of the WTA pool too, it is still 26% (Section 13.7).
- **The lead does not depend on the operating point.** At the best gain of each wiring the connectome with STDP + WTA still leads, by 0.050, and the two static arms are equivalent.

### 13.4 A random channel mapping (E4)

Figure: `docs/figures/05-revision-channel-mapping.png`

The 32 channels of the filterbank drive the 123 input neurons in blocks of three or four. Every arm above used the published mapping, which puts the JO-B neurons on the low channels and the JO-A neurons on the high ones. The published report had tried other mappings on the connectome alone (Section 11), and a random one lifted its static arm from 0.566 to 0.736. The controls never ran with another mapping. Experiment E4 runs the connectome and the configuration model, static and with STDP + WTA, with a random mapping drawn for each seed. Each arm gets its own gain for 10 Hz. The same four arms with the published mapping come from E1, on the same seeds.

#### The mapping matters for the static connectome only

| Arm | Published mapping | Random mapping | Random − published |
|---|---|---|---|
| Connectome · static | 0.548 | **0.682** | +0.134 [+0.117, +0.151] |
| Configuration model · static | 0.576 | 0.585 | +0.009 [−0.007, +0.026] |
| Connectome · STDP + WTA | 0.882 | **0.903** | +0.021 [+0.008, +0.034] |
| Configuration model · STDP + WTA | 0.801 | 0.830 | +0.029 [+0.006, +0.051] |

Mean accuracy at 250 ms over seeds 15 to 94. Chance is 0.200.

A random mapping lifts the static connectome by 0.134 and leaves the static configuration model where it was. With STDP + WTA both wirings gain a little. In the configuration model the targets of each input neuron are random anyway, so it matters little which of them hears which channel. In the connectome it matters. A plausible reading, given in Section 8 of the [phase 04 results](../04-modeling/results.md#8-the-channel-to-neuron-mapping), is that the published mapping sends the song, which has one carrier, to neighbors that share many targets, and that without learning the connectome does badly with that.

#### The connectome leads with and without learning

Three preregistered tests, corrected together with Holm's method.

| Test | Contrast | Difference [95% CI] | dz | p (Holm) | Seeds won |
|---|---|---|---|---|---|
| H4.1 | K − F, static, random mapping | +0.097 [+0.077, +0.117] | 1.08 | 1.8 × 10⁻¹⁴ | 70 of 80 |
| H4.2 | K − F, STDP + WTA, random mapping | +0.073 [+0.054, +0.093] | 0.85 | 1.2 × 10⁻¹⁰ | 62 of 80 |
| H4.3 | (K − F, STDP + WTA, random) − (K − F, STDP + WTA, published) | −0.007 [−0.034, +0.019] | −0.06 | 0.59 | 37 of 80 |

The lead with learning survives a random mapping, at +0.073 (H4.2). Its size does not depend on the mapping. H4.3 is close to zero, and its 90% CI, from −0.030 to +0.015, lies inside ±0.05 (TOST p = 0.001).

The static result changes. With a random mapping the static connectome beats the static configuration model by 0.097 (H4.1). By the rules fixed beforehand, the sentence "without learning the real wiring gives no advantage" holds for the published mapping only.

![The channel mapping](../docs/figures/05-revision-channel-mapping.png)

Plain bars use the published mapping, hatched bars a random mapping drawn for each seed. Error bars are 95% CIs.

#### With a random mapping, STDP + WTA helps both wirings equally

STDP + WTA adds 0.221 to the connectome and 0.245 to the configuration model, each against its static arm. The published interaction, (K STDP − K static) − (F STDP − F static), is −0.024 with a random mapping (95% CI from −0.051 to +0.004, p = 0.098), against +0.109 with the published mapping. So the larger gain of the connectome from STDP + WTA, measured against the static arms, came from the mapping, which held its static arm back, and from the WTA pool (Section 13.3). E4 had no arms with the pool alone, so it does not test the extra 0.045 that STDP alone adds to the connectome with the published mapping.

#### Cost, windows and ceilings

With a random mapping the connectome still needs fewer spikes per correct answer than the configuration model. Static, it needs 4,383 against 6,194 (−1,811, p = 9 × 10⁻⁹). With STDP + WTA it needs 6,647 against 7,856 (−1,209, p = 4 × 10⁻¹⁰), 15% fewer.

As with the published mapping, the two wirings are level at 25 ms. From 50 ms on, the connectome leads, by 0.065 to 0.127 depending on the window and the mode.

All four arms score far above the input-only ceiling of their own gain, by 0.214 to 0.479 at 250 ms. The new gain, 7.58 nA for the static connectome, gives a ceiling of 0.369.

#### What changes in our conclusions

- **The lead of the connectome does not depend on the channel mapping.** With STDP + WTA it is +0.073 with a random mapping and +0.081 with the published one, and the two are equivalent.
- **"Without learning the real wiring gives no advantage" holds for the published mapping only.** With a random mapping the static connectome beats the configuration model by 0.097.
- **The wiring does not help learning more than it helps a static network.** With a random mapping STDP + WTA adds as much to the configuration model as to the connectome. The extra gain seen in the published runs came from the mapping and from the WTA pool.
- **What stays.** On the published songs the real wiring beats the configuration model, with and without learning once the mapping is random, and it needs fewer spikes per correct answer. With interval-only songs it does not (Section 13.1).

### 13.5 A random graph with one sign per neuron (E5)

Figure: `docs/figures/05-revision-dale.png`

STDP + WTA has never helped the Erdős–Rényi graph. That graph differs from the configuration model in two ways. It does not keep the degrees of the connectome, and almost every one of its neurons sends both excitatory and inhibitory connections, which real neurons do not do (Dale's principle; Eccles, 1976). Experiment E5 adds a random graph in which every neuron keeps one sign (Rd), static and with STDP + WTA, each at its own gain for 10 Hz.

One side effect comes with Rd, and we stated it before the runs. Each of its connections leaves a neuron that sends that polarity in the connectome, and the input neurons are many of the excitatory senders. So in Rd the input layer sends about 1,800 excitatory connections, against 960 in the connectome and the configuration model and about 850 in the Erdős–Rényi graph (Section 13.6 gives the spread over the 80 seeds). E5 cannot tell the effect of the signs apart from that larger reach.

#### Accuracy

| Wiring | Static | STDP + WTA | Gain from STDP + WTA |
|---|---|---|---|
| Erdős–Rényi (R) | 0.426 | 0.449 | +0.023 (p = 0.11) |
| Erdős–Rényi, one sign per neuron (Rd) | 0.485 | 0.587 | +0.103 (p = 4 × 10⁻⁸) |
| Configuration model (F) | 0.576 | 0.801 | +0.226 (p = 2 × 10⁻²⁶) |
| Connectome (K) | 0.548 | 0.882 | +0.334 (p = 4 × 10⁻⁶⁰) |

Mean accuracy at 250 ms over seeds 15 to 94, with the published mapping. Chance is 0.200.

![A random graph with one sign per neuron](../docs/figures/05-revision-dale.png)

#### Signs and degrees both count

Three preregistered tests, corrected together with Holm's method.

| Test | Contrast | Difference [95% CI] | dz | p (Holm) | Seeds won |
|---|---|---|---|---|---|
| H5.1 | Rd − R, STDP + WTA | +0.139 [+0.103, +0.174] | 0.87 | 4.1 × 10⁻¹¹ | 67 of 80 |
| H5.2 | F − Rd, STDP + WTA | +0.214 [+0.178, +0.250] | 1.32 | 1.2 × 10⁻¹⁸ | 72 of 80 |
| H5.3 | Rd, STDP + WTA − static | +0.103 [+0.069, +0.136] | 0.68 | 3.7 × 10⁻⁸ | 59 of 80 |

All three hold. Giving every neuron one sign lifts the random graph with STDP + WTA by 0.139 (H5.1). Part of that may come from the larger reach of its input layer, as said above. Keeping the degrees then adds another 0.214 (H5.2), so the degrees matter beyond the signs. And STDP does help a random graph whose neurons keep one sign, by 0.103 (H5.3), about half of what it adds to the configuration model.

Static, the order is the same. Rd is 0.059 above R (p = 2 × 10⁻⁸) and 0.091 below F (p = 3 × 10⁻¹²).

#### Cost and caution

With STDP + WTA, Rd needs 16,833 spikes per correct answer, between the 25,097 of the Erdős–Rényi graph and the 8,523 of the configuration model. Both arms of Rd score above their input-only ceiling, by 0.067 static and 0.191 with STDP + WTA.

The static Rd needs very little gain, 2.28 nA, and its seeds fire very differently. During the test their rate goes from 2.6 to 43.9 Hz. Each seed draws a new graph, and some draws pass the input on much more than others. The calibration only fixes the mean, and the static configuration model with tied weights also spread widely across its calibration seeds. Its accuracy should be read with that in mind.

#### What changes in our conclusions

- **The Erdős–Rényi graph fails for two reasons.** Its neurons send both signs, or its input reaches less of the circuit, and it does not keep the degrees. Fixing the signs takes it halfway to the configuration model. Keeping the degrees takes it the rest of the way.
- **STDP + WTA needs one sign per neuron, or the wider reach of the input that comes with it, to work at all, and works best when the degrees are kept too.** The sentence "the rule needs a wiring that keeps the degrees of the connectome" becomes "the rule helps any random wiring whose neurons keep one sign, and helps most when the wiring also keeps the degrees".
- **The limitation on Dale's principle narrows.** The published Erdős–Rényi control breaks it, so its poor results mix two causes. E5 measures both.

**Update, 27 December 2026.** E5 had no arm with the pool alone, so H5.3 mixed STDP with the WTA pool. The second round added that arm (H5.4, Section 13.7). STDP adds nothing to Rd beyond the pool, −0.018 [−0.053, +0.017], equivalent within ±0.05. The +0.103 of H5.3 came from the pool, which alone lifts Rd by 0.121. So the second bullet above goes. STDP needs the degree sequence, and one sign per neuron helps through the WTA pool.

### 13.6 Corrections to the published measures (C1 to C5)

Figure: `docs/figures/05-revision-energy-exact.png`

The review also found four published measures and one published comparison incomplete. None of them asks a new question, and we fixed in the preregistration what we would measure before the new runs. Part 6 of the notebook computes them.

#### C2. The rate of each population

The operating point fixes the mean rate of all 1,239 neurons, but the 123 input neurons receive the song directly and fire much faster than the rest. The readout reads the other 1,116.

| Arm | Gain (nA) | Input layer, calibration | Readout, calibration | Input layer, test | Readout, test |
|---|---|---|---|---|---|
| Connectome · static | 10.08 | 56.1 | 5.4 | 57.0 | 5.2 |
| Configuration model · static | 6.33 | 36.4 | 7.3 | 36.5 | 9.1 |
| Erdős–Rényi · static | 5.09 | 34.2 | 7.1 | 38.0 | 11.5 |
| Connectome · STDP + WTA | 17.56 | 50.5 | 5.6 | 32.8 | 16.3 |
| Configuration model · STDP + WTA | 15.06 | 41.6 | 6.7 | 20.5 | 21.5 |
| Erdős–Rényi · STDP + WTA | 15.06 | 47.5 | 6.0 | 64.4 | 30.2 |

Rates in Hz. Calibration is seeds 0 to 4 over the whole 500 ms of each song, before learning, and test is seeds 15 to 94 over the first 250 ms, after it. The notebook gives the same table for every arm of E1 and E5.

So the common 10 Hz hides two very different populations. The static connectome is read from the quietest population, 5.4 Hz against 7.3 Hz in the static configuration model, and during the test the gap widens to 5.2 against 9.1 Hz. The connectome does not win by firing more where it is read. After learning, about 66 of its 1,116 readout neurons fire during a song, 5.9% of them, at about 278 Hz each over the 250 ms. Its code is sparse across neurons, as Section 9 measures, but not in time. The configuration model with STDP + WTA uses about 126 neurons at about 192 Hz.

#### C3. The structure of the controls over 80 realizations

The table of structure in phase 02 described one realization of each control, that of seed 0. [`control_structure_stats.py`](../04-modeling/control_structure_stats.py) measured every realization the confirmatory analysis used.

| Property | Connectome | Configuration model | Random, one sign per neuron | Erdős–Rényi |
|---|---|---|---|---|
| Modularity Q | 0.3524 | 0.1305 ± 0.0021 | 0.1509 ± 0.0030 | 0.1531 ± 0.0033 |
| Louvain communities | 5 | 9.8 ± 0.9 | 10.4 ± 1.3 | 10.3 ± 1.2 |
| Mean clustering | 0.1835 | 0.1008 ± 0.0028 | 0.0300 ± 0.0005 | 0.0259 ± 0.0003 |
| Reciprocity | 0.1287 | 0.0414 ± 0.0016 | 0.0132 ± 0.0013 | 0.0131 ± 0.0011 |
| Neurons that send both signs | 0 | 4.2 ± 1.9 | 0 | 1,237.8 ± 1.0 |
| Excitatory connections out of the input layer | 960 | 960.3 ± 0.6 | 1,814 ± 38 | 851 ± 35 |

Mean ± standard deviation over seeds 15 to 94. The connectome with shuffled weights shares the edges of the connectome, and the configuration model with tied weights those of the configuration model in every seed.

One realization was representative. The values of seed 0 (modularity 0.1307, clustering 0.0963, reciprocity 0.0450 in the configuration model) fall within three standard deviations of the mean. The two random graphs have the same low structure, so keeping one sign per neuron changes how the graph works but not its shape. The last two rows say what each control keeps of the input. Almost every neuron of the Erdős–Rényi graph sends both signs, and in the random graph with one sign per neuron the input layer sends almost twice as many excitatory connections as in the connectome, the side effect stated before E5.

#### C4. Every difference and its test on the same seeds

The published tables gave each difference over all the seeds of its two arms, but tested it only on the seeds they shared, five when a static arm was involved. E1 runs every arm on seeds 0 to 94, so both can now come from the same seeds.

| Contrast with the connectome · STDP + WTA | Seeds 0 to 14 (15 pairs) | dz | Seeds 15 to 94 (80 pairs) | dz |
|---|---|---|---|---|
| Erdős–Rényi · STDP + WTA | +0.433 [+0.386, +0.479] | 5.12 | +0.433 [+0.409, +0.458] | 3.97 |
| Erdős–Rényi · static | +0.471 [+0.432, +0.510] | 6.69 | +0.456 [+0.438, +0.473] | 5.77 |
| Connectome · static | +0.333 [+0.286, +0.380] | 3.92 | +0.334 [+0.320, +0.348] | 5.35 |
| Configuration model · static | +0.303 [+0.264, +0.343] | 4.23 | +0.306 [+0.288, +0.325] | 3.70 |
| Configuration model · STDP + WTA | +0.107 [+0.023, +0.192] | 0.70 | +0.081 [+0.055, +0.107] | 0.70 |

Mean difference with its 95% CI. Every row holds after Holm's correction over the five rows of each set of seeds (largest p = 0.0167, on seeds 0 to 14).

The exploratory seeds now hold the 60 published runs plus ten new seeds for each static arm. The connectome with STDP + WTA still beats every other published arm there. The exception is plasticity. On those same fifteen seeds it helps the configuration model significantly too, by 0.196 [+0.106, +0.286] (p = 0.0004), and the published sentence that it pays off only on the biological wiring rested on five static seeds. The interaction against the configuration model, measured against the static arms, is +0.137 on seeds 0 to 14 and +0.109 on seeds 15 to 94. Section 13.3 shows that about 0.06 of it is the WTA pool.

The one-way ANOVA of the published report ignored that the arms share their seeds. A repeated-measures ANOVA, with the seed as the subject, and a linear mixed model with a random intercept per seed (Seabold & Perktold, 2010) replace it. Both find an effect of the wiring, of plasticity and of their interaction on both sets of seeds. On seeds 15 to 94 the F values are 794.6, 683.7 and 176.2, every p < 10⁻⁴. The mixed model puts the variance of the random intercept at zero, so no seed is easier than the others for every arm at once.

#### C5. Spikes per correct answer against the fair controls

| Connectome · STDP + WTA against | Its spikes per correct answer | Connectome | Fewer | p | Seeds where the connectome spends less |
|---|---|---|---|---|---|
| Configuration model | 8,523 | 6,314 | 26% | 7 × 10⁻¹² | 78 of 80 |
| Configuration model, tied weights | 7,582 | 6,314 | 17% | 1 × 10⁻⁹ | 61 of 80 |
| Connectome, shuffled weights | 7,397 | 6,314 | 15% | 6 × 10⁻¹⁵ | 69 of 80 |
| Erdős–Rényi | 25,097 | 6,314 | 75% | 4 × 10⁻²⁶ | 80 of 80 |

All with STDP + WTA, seeds 15 to 94, paired by seed. A secondary analysis, with no Holm correction.

The published abstract compared the connectome with the Erdős–Rényi graph, four times more spikes, a control that breaks Dale's principle. The fair comparison is with the configuration model, against which the connectome needs 26% fewer spikes per correct answer while being more accurate.

**Update, 27 December 2026.** These counts cover the 1,239 neurons of the circuit. The second round adds the 50 neurons of the WTA pool, and from then on that is the main measure (Section 13.7). With the pool the connectome needs 7,443 spikes per correct answer and the configuration model 10,066, still 26% fewer.

#### C1. The energy estimate, counted exactly

The published estimate multiplied the spikes of a network by the mean out-degree of the connectome, doubled the 250 ms count to get the 500 ms one and left out the WTA pool. [`energy_frontier_exact.py`](../04-modeling/energy_frontier_exact.py) repeated the same sweep on seeds 0 to 2 and counted every synaptic event. Each spike costs the out-degree of the neuron that fired it. Each circuit spike sends one event into the pool, and each pool spike costs the number of neurons it inhibits. The configuration model with STDP + WTA joined the sweep. The accuracies of the three published arms came out the same as before, as they should.

| Accuracy required | Cheapest conventional network | Cheapest spiking network | Ratio, exact | Ratio, published |
|---|---|---|---|---|
| ≥ 0.45 | linear, 5 windows: 0.0049 µJ | static connectome, 25 ms: 0.070 µJ | 14× | 9× |
| ≥ 0.60 | linear, 5 windows: 0.0049 µJ | connectome + STDP, 100 ms: 2.98 µJ | 614× | 108× |
| ≥ 0.75 | linear, 10 windows: 0.0095 µJ | connectome + STDP, 250 ms: 8.38 µJ | 885× | 172× |
| ≥ 0.88 | linear, 10 windows: 0.0095 µJ | connectome + STDP, 500 ms: 22.57 µJ | **2,384×** | 461× |
| ≥ 0.95 | linear, 10 windows: 0.0095 µJ | not reachable | n/a | n/a |

The spiking settings are the same as in the published table, so the change comes from the counting alone. At its gain and 500 ms, the connectome with STDP + WTA spends 956,543 synaptic events per song, against 184,859 in the published estimate. Two thirds of them, 67%, come from the WTA pool. The rest grows too, because the neurons that fire most have more connections than the average neuron. The static connectome, which has no pool, changes little, by 1.05 to 1.48 times at its calibrated gain.

![Exact counts widen the gap with conventional networks](../docs/figures/05-revision-energy-exact.png)

Grey markers are the conventional networks, each trained once. Solid lines are the best accuracy each spiking arm reaches for a given energy, with every event counted. The dashed line is the published estimate for the connectome with STDP + WTA.

A synaptic event would now have to cost 0.0099 pJ, 0.0066 times a MAC, for the spiking network to break even. The duty cycle below which silence makes it cheaper falls from 0.22% to 0.04% in its most accurate setting and from 1.81% to 0.32% in the intermediate one. It stays near 13% (12.87%) in the sparsest setting, where the accuracy is only 0.483. The configuration model with STDP + WTA reaches at most 0.713 on these three seeds, at 18.4 µJ.

#### What changes in our conclusions

- **The connectome is read from its quietest population.** Its lead does not come from more activity where the readout looks.
- **"Sparse" means sparse across neurons.** After learning a few neurons respond, at high rates.
- **The structure table holds**, now with its spread over 80 realizations.
- **"Plasticity pays off only on the biological wiring" fails on the published seeds too**, once every static arm has fifteen of them.
- **The spike advantage of the connectome is 26%, not four times,** measured against the control that keeps its degrees.
- **The energy gap with a conventional network grows about five times**, to 2,384 times. The published conclusion of no energy advantage gets stronger.

### 13.7 The second round of the review (December 2026)

Figures: `docs/figures/05-revision-stdp-over-wta.png` and `docs/figures/05-revision-ceiling-strict.png`

On 26 December 2026 the internal review read the revised manuscript, the summary for the directors and the corrected thesis. It also analyzed the stored runs again. It asked for one new run and for new looks at runs we already had. We wrote their rules into the [preregistration](preregistration.md#second-round-of-the-review) before the run. Omar had already computed several of these numbers, and we checked them before writing those rules. So only the new arm, most of the check on the later seeds and the check on uneven firing were blind. Part 7 of the notebook computes everything below.

#### Seeds 15 to 44 had been run before

The C version of the model that Omar wrote in the first round ran seeds 0 to 44 with the published songs. It took the songs, the noise and the controls from our code with the same seeds, and its results per seed reached us before the preregistration existed. Its static runs of the connectome are identical to ours on all 30 seeds from 15 to 44, and those of the configuration model on 27. So those seeds were not unseen, as this section and the manuscript said. The songs of E3, the random mapping of E4 and the graph Rd had never run on them.

We ran every confirmatory test again on seeds 45 to 94 alone.

| Test | Seeds 15 to 94 | Seeds 45 to 94 |
|---|---|---|
| H1.1, K − F with STDP + WTA | +0.081 [+0.055, +0.107] | +0.080 [+0.046, +0.114] |
| H1.4, extra gain of K from STDP | +0.045 [+0.013, +0.076] | +0.054 [+0.013, +0.095] |
| H3.2, K − F at the best gains (equivalence) | −0.019, 90% CI −0.048 to +0.009 | −0.022, 90% CI −0.057 to +0.012 |
| H4.2, K − F with a random mapping | +0.073 [+0.054, +0.093] | +0.084 [+0.059, +0.109] |
| H5.1, Rd − R with STDP + WTA | +0.139 [+0.103, +0.174] | +0.134 [+0.088, +0.181] |
| H5.2, F − Rd with STDP + WTA | +0.214 [+0.178, +0.250] | +0.219 [+0.170, +0.268] |
| H5.4, Rd, STDP + WTA − WTA only (equivalence) | −0.018, 90% CI −0.047 to +0.011 | −0.021, 90% CI −0.057 to +0.016 |

Mean difference with its 95% CI, or with its 90% CI for a claim of equivalence. Part 7.1 of the notebook gives all 22 tests.

Every test keeps its sign on the later seeds, and every test that was significant still excludes zero. Two claims of equivalence need all 80 seeds. On seeds 45 to 94 alone, the configuration model could lead the connectome at the best gains by a little more than 0.05 (H3.2). The same holds for H5.4. The connectome still has no advantage there. One number sits close to a line. H1.4 is +0.054 on the later seeds and +0.029 on seeds 15 to 44. The first is above the margin of 0.05 that a claim of a substrate of learning needs. On the 80 preregistered seeds it is +0.045, so that claim stays unsupported.

#### STDP adds nothing to the random graph with one sign per neuron (H5.4)

H5.3 measured what STDP + WTA adds to Rd against its static arm, +0.103. So it mixed the rule with the pool. The new arm keeps the pool and switches STDP off, at the gain of the STDP arm of Rd (10.075 nA), on seeds 15 to 94.

| Wiring | Static | WTA only | STDP + WTA | STDP + WTA − WTA only |
|---|---|---|---|---|
| Erdős–Rényi (R) | 0.426 | 0.474 | 0.449 | −0.025 (p = 0.026) |
| Erdős–Rényi, one sign per neuron (Rd) | 0.485 | 0.606 | 0.587 | −0.018 (p = 0.30) |
| Configuration model (F) | 0.576 | 0.548 | 0.801 | +0.253 (p = 4 × 10⁻³⁶) |
| Connectome (K) | 0.548 | 0.584 | 0.882 | +0.298 (p = 2 × 10⁻⁴⁸) |

Mean accuracy at 250 ms over seeds 15 to 94. Chance is 0.200. The p-values come from paired t-tests without correction.

![What STDP adds over the WTA pool alone](../docs/figures/05-revision-stdp-over-wta.png)

Light bars are static, hatched bars have the WTA pool alone and dark bars learn with STDP + WTA. Means with their 95% CI.

STDP adds nothing to Rd beyond the pool. The difference, −0.018 [−0.053, +0.017], is not significant, and its 90% CI, from −0.047 to +0.011, lies inside ±0.05 (TOST p = 0.036). By the rule fixed before the run, the +0.103 of H5.3 leaves the conclusions. It came from the pool, which lifts Rd by 0.121 over its static arm (p = 6 × 10⁻²²).

So STDP itself helps only the two wirings that keep the degree sequence of the connectome. One sign per neuron still matters, but through the pool. With the pool alone, Rd scores 0.132 more than the Erdős–Rényi graph. The ladder of accuracy with STDP + WTA stands, and now we know where each step comes from. The first one comes from the pool. The second comes from the rule, which works on the configuration model and not on Rd. The last one, +0.081, is in part the pool (+0.036 with the pool alone) and in part the rule (H1.4, +0.045).

#### A stricter input-only ceiling

The ceiling of E2 reads the 123 input neurons with a logistic regression trained on 100 songs. A single feature, the total spike count of the input layer, names more songs (Section 13.2). So the review asked for a harder yardstick. At each seed and window the ceiling is now the better of the two readouts. Both had been stored, so nothing new was simulated. This analysis is post hoc.

| Arm | Network | Ceiling of E2 | Stricter ceiling | Network − stricter ceiling [95% CI] | p (Holm) |
|---|---|---|---|---|---|
| Connectome · static | 0.548 | 0.397 | 0.483 | +0.064 [+0.052, +0.076] | 2.5 × 10⁻¹⁶ |
| Connectome · STDP + WTA | 0.882 | 0.453 | 0.553 | +0.329 [+0.315, +0.343] | 9.3 × 10⁻⁵⁹ |
| Configuration model · static | 0.576 | 0.350 | 0.446 | +0.129 [+0.110, +0.148] | 2.2 × 10⁻²¹ |
| Configuration model · STDP + WTA | 0.801 | 0.424 | 0.470 | +0.331 [+0.308, +0.354] | 6.3 × 10⁻⁴³ |
| Erdős–Rényi · static | 0.426 | 0.354 | 0.442 | −0.016 [−0.032, −0.0002] | 0.095 |
| Erdős–Rényi · STDP + WTA | 0.449 | 0.424 | 0.470 | −0.021 [−0.044, +0.001] | 0.095 |

At 250 ms over seeds 15 to 94, with Holm's correction over the six rows.

Four of the six published arms compute beyond their input, the connectome and the configuration model, with and without learning. The two Erdős–Rényi arms do not. Of the other arms, every one with STDP + WTA beats the stricter ceiling. The static Rd does not. At its low gain, 2.282 nA, the total count of its input names 0.615 of the songs, 0.130 more than the network. With the interval-only songs nothing changes. There the stricter ceiling stays between 0.213 and 0.268, and every arm beats it by 0.163 or more.

![Each network against the stricter ceiling](../docs/figures/05-revision-ceiling-strict.png)

Solid lines are the networks, dashed lines the stricter ceiling and dotted lines the ceiling of E2.

The stricter ceiling also falls from 25 to 100 ms. Both readouts count spikes over the whole window, and every song brings the same mean rate by design, so a longer window can say less about the class. The ceiling is what a readout of counts gets from the input. It is not a bound on the information in the input, which the linear classifier with time windows reads almost perfectly ([phase 04, Section 11](../04-modeling/results.md#11-comparison-with-conventional-networks)). At 25 ms the input alone beats every published arm, by 0.21 to 0.36.

#### The weights, the pool and uneven firing

- **Without learning the real weights hurt.** The static connectome scores 0.061 below its version with shuffled weights (p = 8 × 10⁻¹¹). The real weights also cost the static configuration wiring 0.053 (p = 2 × 10⁻⁶). STDP + WTA erases both gaps (+0.004 and +0.014). In the networks that learn, the lead of the connectome does not come from the weights.
- **Spikes per correct answer with the pool.** From now on the main count adds the 50 neurons of the WTA pool, about 15% more spikes in every arm with STDP + WTA. The ladder goes from 29,643 spikes per correct answer in the Erdős–Rényi graph to 19,832 with one sign per neuron, 10,066 in the configuration model and 7,443 in the connectome. The connectome still needs 26% fewer than the configuration model (p = 1 × 10⁻¹¹, fewer in 78 of 80 seeds). It needs 17% fewer than the configuration model with tied weights and 15% fewer than itself with shuffled weights. At the best gains it needs 36% fewer, and with a random mapping 15% fewer.
- **Uneven firing.** Over the 80 test seeds the static configuration model with tied weights fires between 5.0 and 27.8 Hz, and the static Rd between 2.6 and 43.9 Hz. We regressed the difference in accuracy of each seed on its difference in rate. At equal rates every contrast that uses these two arms keeps its sign and still excludes zero.
- **Two numbers of the manuscript.** H1.5 shares its corrected p-value with H1.1 because Holm's method never lets an adjusted value fall below the one before it. The highest gain of the revision, 50.037 nA, belongs to the connectome with STDP + WTA on the songs with three to seven pulses.

#### What changes in our conclusions

- **STDP needs the degrees.** It helps the connectome and the configuration model. It does nothing for the random graph with one sign per neuron and takes a little from the Erdős–Rényi graph. "Learning helps every wiring whose neurons keep one sign" goes. One sign per neuron helps through the WTA pool.
- **The ladder of accuracy stands.** With STDP + WTA each feature still raises accuracy, from 0.449 to 0.587, 0.801 and 0.882.
- **Four of the six published arms beat their own input** with the stricter ceiling. The two Erdős–Rényi arms do not.
- **The lead of the connectome comes from the wiring once the networks learn.** Without learning the real weights hurt.
- **The spike advantage stands with the pool counted,** 26% against the configuration model.
- **The overlap of seeds changes nothing we claim.** Two claims of equivalence need all 80 seeds, and the extra gain of the connectome from STDP comes out above the margin on the later seeds alone.

---

## 14. Conclusions

This section states what the project concludes after the revision and its second round. Where it differs from Section 12, this one holds. The numbers come from the 80 preregistered seeds, with the published songs unless said otherwise. Seeds 15 to 44 had been run before by a C version of the model, and every conclusion below keeps its sign on seeds 45 to 94 alone (Section 13.7).

1. **Biological features of the wiring make a network that learns more accurate.** With STDP + WTA a plain random graph reaches 0.449, a random graph whose neurons keep one sign 0.587, the configuration model, which also keeps the degrees, 0.801, and the connectome 0.882. Each step is significant. The spikes per correct answer, with those of the WTA pool, fall at every step, from 29,643 to 7,443.
2. **The real wiring leads the degree-preserving control by a moderate margin, 0.081.** The lead comes from where the connections go. It survives shuffling the weights of the connectome, giving the real weights to the control, tuning each wiring to its best gain (+0.050) and drawing the channel mapping at random (+0.073). This holds for the networks that learn. Without learning the real weights hurt.
3. **STDP needs the degrees.** Against the WTA pool alone, STDP adds 0.298 to the connectome and 0.253 to the configuration model. It adds nothing to the random graph with one sign per neuron (−0.018, equivalent within ±0.05) and takes 0.025 from the Erdős–Rényi graph. One sign per neuron helps through the pool, which alone lifts that graph by 0.121. STDP adds 0.045 more to the connectome than to the configuration model, below the margin we fixed (+0.054 on seeds 45 to 94 alone). With a random mapping, STDP + WTA adds no more to the connectome than to the control. So we do not claim that the wiring of the fly is a substrate of learning.
4. **Without learning the answer depends on the channel mapping.** With the published mapping the static connectome trails the configuration model by 0.028. With a random mapping it leads by 0.097.
5. **The lead does not come from reading the interval.** With songs whose pulses all have the same strength, the configuration model wins by 0.207 at the preregistered gains for 10 Hz, and the two are equivalent at their best gains. At 10 Hz, STDP adds only 0.051 to the connectome over its pool alone, against 0.341 to the configuration model. In the published songs the class also shows in how much input arrives, and that is most likely what the connectome reads better.
6. **The connectome is the cheapest network that learns.** Counting the spikes of the WTA pool, it needs 26% fewer per correct answer than the configuration model, 7,443 against 10,066. It also needs fewer at the best gains and with a random mapping.
7. **The networks compute beyond their input, with exceptions.** Against the better of two readouts of the input alone, four of the six published arms score higher at 250 ms. They are the connectome and the configuration model, with and without learning. The two Erdős–Rényi arms do not. At 25 ms the input alone beats every network.
8. **There is no energy advantage over a conventional network.** Counted exactly, the spiking network needs 2,384 times the energy of a linear classifier to reach 0.880.
9. **The pair of species stays easy.** The connectome with STDP + WTA tells 35 from 55 ms apart in 0.999 of the songs, against a two-class chance level of 0.500.

A lesson of method runs through all of it. A comparison of wirings needs the input-only ceiling measured like the networks, songs that carry no cue other than the one under study, controls that change one thing at a time, every network tuned as carefully as the others and the rules fixed before the runs. It also needs confirmatory seeds that no earlier run has touched. Each of these, applied in the revision, changed at least one published sentence.

---

## Scope and limitations

**Scope.** This phase compares **the spiking networks with one another**, which is what our evaluation objective asks. The comparison with conventional, second-generation neural networks is in the phase 04 [comparison with conventional networks](../04-modeling/results.md#11-comparison-with-conventional-networks), and it marks how far the conclusions reach. On this task a linear classifier is cheaper, because a subgraph of 1,239 neurons is oversized for a five-class problem. The energy advantage of spiking networks is motivation taken from the literature (Roy et al., 2019; Schuman et al., 2022), not a result of this work.

**Limitations.**

- **The task is a proxy.** The selectivity of the fly for the inter-pulse interval appears downstream of the circuit we model (Section 2).
- **The lead of the connectome depends on the songs.** With pulses of equal strength it no longer beats the configuration model (Section 13.1). What it reads better in the published songs is most likely how much input arrives, a reading we did not test directly.
- **One connectome.** The seeds repeat the noise, the songs and the draws of the controls, not the circuit. A second animal or a second circuit would be the real replication.
- **The published ceiling was measured another way.** It read the Poisson input over 500 ms. Read like the networks, the input alone scores 0.350 to 0.453 at 250 ms, and at 25 ms it beats every network (Section 13.2). Even the stricter ceiling of Section 13.7 only counts spikes, so it is a reference for a readout of counts, not a bound on the information in the input.
- **Seeds 15 to 44 had been run before.** A C version of the model ran them with the published songs before the preregistration. Every conclusion keeps its sign without them, but two claims of equivalence need all 80 seeds (Section 13.7).
- **The operating point is matched before learning, not after.** On seeds 15 to 94 the arms with plasticity end between 18 and 34 Hz, against 8 to 14 Hz for the static ones, so accuracy has to be read together with the spikes per correct classification. The 10 Hz is also the mean of two very different populations, the input layer and the readout (Section 13.6).
- **The parameters were set on the connectome.** The inhibition of the WTA pool, 0.6 nA, was chosen with the connectome and the Erdős–Rényi graph, and the configuration model inherited it and was checked afterwards. The synaptic currents and the variants of the learning rule were also set or tried on the connectome. The matched optimization of the gain (Section 13.3) answers part of this, but not for the other parameters.
- **The advantage over the degree-preserving control is moderate.** It is +0.081 [+0.055, +0.107] on 80 new seeds, with dz = 0.70, and should always be reported with its interval.
- **We do not claim an interaction between the wiring and learning.** STDP adds 0.045 more to the connectome than to the configuration model, below the margin of 0.05 fixed beforehand, and with a random channel mapping the difference is gone (Sections 13.3 and 13.4).
- **The published p-values were not corrected for multiple comparisons, and the static arms had five seeds.** The revision corrects within each experiment with Holm's method and runs every arm on the same seeds (Section 13.6).
- **The random graph with one sign per neuron spreads the input wider.** Its input layer sends almost twice as many excitatory connections as in the connectome, so E5 cannot tell the effect of the signs apart from that reach (Section 13.5). Its static arm also fires very unevenly from seed to seed, a spread that does not change any contrast once the rates are taken into account (Section 13.7).
- **The readout is linear.** A non-linear decoder could extract structure that logistic regression misses, and not necessarily to the same degree in every topology.
- **Five intervals, one carrier, synthetic songs.** The result should be checked with other carriers and with recorded natural songs.
- **No synaptic delays.** All transmission is instantaneous. In a temporal task, delays proportional to anatomical distance would give the spatial structure of the connectome an extra dynamic consequence.
- **Spike counts and the WTA pool.** The tables of Sections 3 to 13.6 count the spikes of the 1,239 neurons of the circuit. Since the second round the main count adds the pool (Section 13.7), and the exact energy estimate counts every event (Section 13.6).
- **The threshold sweep is small.** It compares the connectome only with the Erdős–Rényi graph, with three seeds per arm and no statistical test.
- **Selectivity and coverage summarize the response; they do not show what each neuron encodes** (Section 9).

---

## Next steps: from the fly to low-power devices

This project looks for a path toward **edge AI**, machine learning that runs inside small, battery-powered sensors instead of sending the data to the cloud. Spiking networks are good candidates because, on event-driven hardware, they spend energy only when something happens (Schuman et al., 2022). This section explains what the results suggest for getting there, and what is better left aside. None of it is a result of this repository.

### What we actually learned

The song of the fly is the **test bench, not the application**. What the project suggests is more general, although it rests on one circuit and one task, so it is a hypothesis to test.

> With the same number of neurons, **a well-organized wiring plus a local learning rule (STDP)** recognizes *how often a beat repeats* in a signal better than a random wiring does.

The revision makes this sharper (Section 13). The well-organized wiring does not have to be the real one. A random wiring that keeps the number of connections entering and leaving each neuron, the configuration model, learns almost as well with STDP. With the interval-only songs it matches or beats the connectome, and with the published ones it stays 0.05 to 0.08 behind. The Erdős–Rényi graph, the plain random network that many spiking models use, does not learn at all. With STDP it ends 0.353 below the configuration model on the published songs and 0.295 below it on the interval-only songs. For someone who builds a spiking network, that suggests a cheap recipe. Copy the degree sequence of a real circuit, not its exact wiring.

One caution came with it. Our Erdős–Rényi graph also lets a neuron send excitatory and inhibitory connections at once, which real neurons do not (Dale's principle). So the gap could come from the degrees, from the signs, or from both. Experiment E5 of the revision tested a random graph in which every neuron keeps one sign, and both count (Section 13.5). With one sign per neuron the random graph with STDP gains 0.139, and keeping the degrees adds another 0.214. The second round showed that the first gain comes through the WTA pool, while STDP itself needs the degrees (Section 13.7). The recipe, then, is to keep one sign per neuron and to copy the degree sequence.

We do not yet know over what range of rhythms this holds. The neurons and synapses of the model act on time scales of milliseconds to tens of milliseconds, and the intervals we tested go from 25 to 65 ms. We expect the advantage to hold for beats that repeat every few tens of milliseconds and to fade for rhythms of hundreds of milliseconds, such as the beat of a piece of music. That is a hypothesis to test.

On energy we have to be clear. Per decision, at the same accuracy (0.880), the cheapest conventional network, a linear classifier, spends **2,384 times less** than our network once every synaptic event is counted (461 times in the published estimate, Section 13.6). In the model, silence costs our network nothing if no input spikes arrive. A conventional network with a switch that turns it off when there is no signal would also spend almost nothing. With what we measured, **an energy advantage cannot be claimed**, and it would have to be measured on the complete device.

### Real-world signals with the same shape

- **Vibrating machines.** When a bearing of a motor is damaged, every turn produces a small impact, and the time between impacts reveals which part failed. Case Western Reserve University keeps a widely used public benchmark of bearing recordings (Case Western Reserve University Bearing Data Center, n.d.; Smith & Randall, 2015). With the motor turning at 1,797 rpm, the impacts come about every 6 ms when the inner race is damaged, 9 ms for the outer race and 7 ms for a rolling element. Those intervals are shorter than the 25 to 65 ms we tested, so the first question is whether the effect carries over to faster rhythms. Vibration sensors are wireless, run on batteries and spend most of their time measuring a healthy machine, which is where a spiking network could save energy. Early detection of machine faults is a representative industrial use case for ultra-low-power machine learning (Banbury et al., 2021).
- **Insects and frogs.** Crickets, katydids and frogs recognize the calls of their own species partly by how fast the pulses repeat, much as the fly does (Bush et al., 2009; Schöneich et al., 2015; Ward et al., 2013). Field sensors running on batteries or solar panels could use this to **monitor crop pests and measure biodiversity**.
- **What does not fit yet.** Heartbeats, footsteps or tremors repeat every few hundred milliseconds. If the advantage fades at that scale, as we expect, they would need slower neurons, and that is another project.

### Five steps, from the simplest to the most ambitious

**A. Check whether it works outside the fly** *(1–2 months, no new hardware).* Take public recordings of healthy and faulty motors and turn the vibration into spikes, the way we now turn sound into spikes. Then repeat the experiment with the methods of the revision. That means the connectome, the configuration model and the random graph with one sign per neuron, with and without learning, a preregistration, an input-only ceiling measured like the networks and the same tuning of the gain for every network. This step decides everything else. Bearing faults differ mainly in the interval between impacts, and E3 predicts that the connectome would then not beat the configuration model (Section 13.1). If it does, the principle works outside biology. If it does not, the result marks a second limit of the effect and the work turns toward step E. One caveat. We expect conventional networks to do very well on these recordings, so the argument would not be higher accuracy but lower cost and the ability to adapt without help.

**B. Shrink the network** *(1–2 months, alongside A).* The current network has 1,239 neurons for a problem with five options. It is like using a truck to deliver a letter, and together with the WTA pool, which makes two thirds of the synaptic events (Section 13.6), it is why the conventional network comes out 2,384 times cheaper. The pool is a target of this step too. The idea is to remove parts of the circuit step by step and measure when the advantage is lost, until only the **minimal circuit** that keeps it remains. The goal is to see whether it fits in a few hundred neurons. Shrinking is also a practical requirement, since low-power neuromorphic chips such as SynSense's Xylo Audio support about 1,000 neurons (SynSense, 2022).

**C. Run it on a real chip and measure fairly** *(3–6 months).* So far the energy has been estimated with published figures (Davies et al., 2018; Horowitz, 2014). The next step is to measure it. We would run the reduced network on the simulator of a commercial neuromorphic chip, and on the physical board if the budget allows. Xylo Audio is one candidate, with the open-source Python library Rockpool (Bos & Muir, 2023). The comparison should be with the right rival, a small conventional network on a typical microcontroller, **also with a switch for silence**. The question then stops being "how much does one decision cost?" and becomes **"how long does the battery of the sensor last?"**

**D. Let the device adapt by itself, without labels** *(2–3 months, after A).* This is the strongest argument for a spiking network in a small device. Conventional networks learn by backpropagation, which exceeds the memory of typical microcontrollers and becomes feasible only with specialized co-design (Lin et al., 2022). When conditions change, such a network is usually retrained on a computer and installed again. STDP updates each weight using only the spike times of the two neurons it connects, and it needs nobody to say which answer is correct. In the experiment we would train the readout with the motor at one load, change the load and let STDP readjust on unlabeled data. If accuracy holds, the result is **a sensor that calibrates itself to each machine without human intervention**. Here the revision matters directly. STDP worked on the two wirings that keep the degree sequence, and best on the connectome. So such a sensor would need the degrees of a real circuit to adapt, not its exact wiring.

**E. Use the connectome as a design recipe, not as a copy** *(6–12 months, a research line).* Today the network copies 1,239 neurons of the fly brain literally. It cannot change size, and it exists only for this circuit. Yet the results already hint at **which part of the wiring matters**.

*The hint.* The configuration model keeps how many connections each neuron has but draws at random where they go. With STDP + WTA it reaches 0.801 on the 80 preregistered seeds, against the 0.882 of the connectome. The number of connections explains a good part of the result, but not all of it. The missing 0.081 is most likely due to **how the connections are organized**. The table gives what the random draw destroys, averaged over the 80 realizations of each control (Section 13.6).

| Property | Connectome | Erdős–Rényi | Configuration model |
|---|---|---|---|
| Groups of tightly connected neurons (modularity Q) | **0.3524** | 0.1531 | 0.1305 |
| Neighbors in common (mean clustering coefficient) | **0.1835** | 0.0259 | 0.1008 |
| Two-way connections (reciprocity) | **0.1287** | 0.0131 | 0.0414 |

Modularity measures how strongly a network splits into groups that are densely connected inside and sparsely connected to each other. The clustering coefficient is the probability that two neighbors of a neuron are also connected, as when A talks to B, B talks to C and A also talks to C. Reciprocity is the fraction of connections from A to B that also have a connection back from B to A. The random draw of the configuration model leaves modularity even below that of the random network. That loss of organization is our main candidate for the missing 0.081. One caution comes from the revision. The lead is gone when only the interval tells the songs apart, so this search has to use a task where the lead exists and ask what the connectome reads better there.

A city makes a useful comparison. Copying the exact map of a city works for that city and nothing else. Learning **the planning rules** that make it work, its neighborhoods, roundabouts and two-way streets, lets one design new cities of any size.

*The experiment.* We would build artificial networks that add those properties one at a time. First only the number of connections, then the groups, then the two-way connections, then the neighbors in common. Then we would measure which of them recover the 0.081. The result would be a **recipe**, a short list of rules that produces networks that behave like the connectome without copying it.

*Why it would scale.*

1. **To any size.** With the recipe one could generate a network of 200 neurons for a tiny sensor or of 10,000 for a larger device, without needing a piece of brain of exactly that size. One concrete way to grow is to repeat the biological module once per frequency band. Auditory systems do map sound frequency in an orderly way (tonotopy), from the human auditory cortex (Saenz & Langers, 2014) to the first auditory stages of the fly (Patella & Wilson, 2018). The current subgraph has five natural groups (Louvain communities) of 188 to 279 neurons, and 3.8 input neurons per frequency channel (123 over 32 channels). Copying it whole as a module would give these sizes.

   | Goal | Copies | Resulting network |
   |---|---|---|
   | 32 channels (current) | ×1 | 1,239 neurons · 20,059 connections |
   | 64 channels | ×2 | 2,478 neurons · 40,118 connections |
   | 128 channels | ×4 | 4,956 neurons · 80,236 connections |
   | 128 channels, twice the neurons per channel | ×8 | 9,912 neurons · 160,472 connections |

   If each module were the minimal circuit of step B instead of the full subgraph, all those figures would shrink in the same proportion. Widening the frequency band is the easy part. [`snnlib/audio.py`](../snnlib/audio.py) fixes `F_MIN = 80` and `F_MAX = 380` Hz, and its sampling rate of 44,100 Hz already covers much more.
2. **To other tasks.** The fly brain has other circuits already mapped, for motion vision, smell or balance. Each could give its own recipe. If the recipes agree, there is a general principle. If not, we get a catalog, with one recipe for vibration and sound, another for moving images and another for odors that could serve electronic noses.
3. **To any chip.** The recipe can be fitted to the limits of each piece of hardware, such as its maximum number of neurons or of connections per neuron. There is no need to force a piece of brain into a space where it does not fit.
4. **To other brains.** We could test the recipe on the connectome of the male fly central nervous system (Berg et al., 2026) and on a cubic millimeter of mouse visual cortex (MICrONS Consortium et al., 2025). That would tell whether it belongs to the fly or to brains in general. The male connectome comes from a male fly, so comparing it with ours would also test sexual dimorphism, not only repeat the experiment.

It is the difference between saying "this network works for fly songs" and saying **"this method builds efficient networks for signals with a rhythm"**.

### In what order

- **A and B at the same time.** Together they decide whether the applied line has a future.
- **If A works, C and D.** Together they give a prototype of a vibration sensor that lasts longer on its battery and calibrates itself.
- **E in parallel**, as a research line. If A fails, E becomes the main path.

### What we leave aside

- Simulating the whole fly brain, about 139,000 neurons (Dorkenwald et al., 2024), for edge AI. It is the opposite of a small device. It makes sense for neuroscience, not for a sensor.
- Generic tasks with no rhythm, such as classifying still images or transcribing continuous speech.
- Claiming energy savings per decision against a conventional network.

> None of this changes the conclusions above. The declared scope is still the comparison of the spiking networks with one another, and the energy advantage over second-generation networks is still not claimed. This section describes how it could be put to the test, not a result we obtained.

---

## References

- Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A., Eckstein, N., Funke, J., Dickson, B. J., & Murthy, M. (2022). Neural network organization for courtship-song feature detection in *Drosophila*. *Current Biology, 32*(15), 3317–3333.e7. https://doi.org/10.1016/j.cub.2022.06.019
- Banbury, C., Janapa Reddi, V., Torelli, P., Jeffries, N., Kiraly, C., Holleman, J., Montino, P., Kanter, D., Warden, P., Pau, D., Thakker, U., Torrini, A., Cordaro, J., Di Guglielmo, G., Duarte, J., Tran, H., Tran, N., Niu, W., & Xu, X. (2021). MLPerf Tiny benchmark. In *Proceedings of the Neural Information Processing Systems Track on Datasets and Benchmarks* (Vol. 1). https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/hash/da4fb5c6e93e74d3df8527599fa62642-Abstract-round1.html
- Bennet-Clark, H. C., & Ewing, A. W. (1969). Pulse interval as a critical parameter in the courtship song of *Drosophila melanogaster*. *Animal Behaviour, 17*(4), 755–759. https://doi.org/10.1016/S0003-3472(69)80023-0
- Berg, S., Beckett, I. R., Costa, M., Schlegel, P., Januszewski, M., Marin, E. C., Nern, A., Preibisch, S., Qiu, W., Takemura, S.-y., Fragniere, A. M. C., Champion, A. S., Adjavon, D.-Y., Cook, M., Gkantia, M., Hayworth, K. J., Huang, G. B., Katz, W. T., Kämpf, F., . . . Jefferis, G. S. X. E. (2026). Sexual dimorphism in the complete *Drosophila* male central nervous system connectome. *Cell, 189*(18), 5504–5526.e15. https://doi.org/10.1016/j.cell.2026.08.015
- Bos, H., & Muir, D. (2023). Sub-mW neuromorphic SNN audio processing applications with Rockpool and Xylo. In *Embedded artificial intelligence: Devices, embedded systems, and industrial applications* (pp. 69–78). River Publishers. https://doi.org/10.1201/9781003394440-7
- Bush, S. L., Beckers, O. M., & Schul, J. (2009). A complex mechanism of call recognition in the katydid *Neoconocephalus affinis* (Orthoptera: Tettigoniidae). *Journal of Experimental Biology, 212*(5), 648–655. https://doi.org/10.1242/jeb.024786
- Case Western Reserve University Bearing Data Center. (n.d.). *Bearing information*. Retrieved October 14, 2026, from https://engineering.case.edu/bearingdatacenter/bearing-information
- Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc. https://web.archive.org/web/20060207174803/http://www.crisp-dm.org/CRISPWP-0800.pdf
- Cohen, J. (2013). *Statistical power analysis for the behavioral sciences* (2nd ed.). Routledge. https://doi.org/10.4324/9780203771587 (Original work published 1988)
- Davies, M., Srinivasa, N., Lin, T.-H., Chinya, G., Cao, Y., Choday, S. H., Dimou, G., Joshi, P., Imam, N., Jain, S., Liao, Y., Lin, C.-K., Lines, A., Liu, R., Mathaikutty, D., McCoy, S., Paul, A., Tse, J., Venkataramanan, G., . . . Wang, H. (2018). Loihi: A neuromorphic manycore processor with on-chip learning. *IEEE Micro, 38*(1), 82–99. https://doi.org/10.1109/MM.2018.112130359
- Deutsch, D., Clemens, J., Thiberge, S. Y., Guan, G., & Murthy, M. (2019). Shared song detector neurons in *Drosophila* male and female brains drive sex-specific behaviors. *Current Biology, 29*(19), 3200–3215.e5. https://doi.org/10.1016/j.cub.2019.08.008
- Dhiman, N. (2026). *Topological sensitivity in connectome-constrained neural networks* (arXiv:2604.04033) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2604.04033
- Dorkenwald, S., Matsliah, A., Sterling, A. R., Schlegel, P., Yu, S.-c., McKellar, C. E., Lin, A., Costa, M., Eichler, K., Yin, Y., Silversmith, W., Schneider-Mizell, C., Jordan, C. S., Brittain, D., Halageri, A., Kuehner, K., Ogedengbe, O., Morey, R., Gager, J., . . . The FlyWire Consortium. (2024). Neuronal wiring diagram of an adult brain. *Nature, 634*(8032), 124–138. https://doi.org/10.1038/s41586-024-07558-y
- Eccles, J. C. (1976). From electrical to chemical transmission in the central nervous system: The closing address of the Sir Henry Dale Centennial Symposium. *Notes and Records of the Royal Society of London, 30*(2), 219–230. https://doi.org/10.1098/rsnr.1976.0015
- Erdős, P., & Rényi, A. (1959). On random graphs I. *Publicationes Mathematicae Debrecen, 6*(3–4), 290–297. https://doi.org/10.5486/PMD.1959.6.3-4.12
- Fayyad, U., Piatetsky-Shapiro, G., & Smyth, P. (1996). From data mining to knowledge discovery in databases. *AI Magazine, 17*(3), 37–54. https://doi.org/10.1609/aimag.v17i3.1230
- Gibbon, J. (1977). Scalar expectancy theory and Weber’s law in animal timing. *Psychological Review, 84*(3), 279–325. https://doi.org/10.1037/0033-295X.84.3.279
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. https://www.jstor.org/stable/4615733
- Horowitz, M. (2014). 1.1 Computing’s energy problem (and what we can do about it). In *2014 IEEE International Solid-State Circuits Conference Digest of Technical Papers (ISSCC)* (pp. 10–14). IEEE. https://doi.org/10.1109/ISSCC.2014.6757323
- Kamikouchi, A., Inagaki, H. K., Effertz, T., Hendrich, O., Fiala, A., Göpfert, M. C., & Ito, K. (2009). The neural basis of *Drosophila* gravity-sensing and hearing. *Nature, 458*(7235), 165–171. https://doi.org/10.1038/nature07810
- Lin, J., Zhu, L., Chen, W.-M., Wang, W.-C., Gan, C., & Han, S. (2022). On-device training under 256KB memory. In *Advances in Neural Information Processing Systems 35* (pp. 22941–22954). https://doi.org/10.52202/068431-1667
- Matsuo, E., Yamada, D., Ishikawa, Y., Asai, T., Ishimoto, H., & Kamikouchi, A. (2014). Identification of novel vibration- and deflection-sensitive neuronal subgroups in Johnston’s organ of the fruit fly. *Frontiers in Physiology, 5*, Article 179. https://doi.org/10.3389/fphys.2014.00179
- MICrONS Consortium, Bae, J. A., Baptiste, M., Baptiste, M. R., Bishop, C. A., Bodor, A. L., Brittain, D., Brooks, V., Buchanan, J., Bumbarger, D. J., Castro, M. A., Celii, B., Cobos, E., Collman, F., da Costa, N. M., Danskin, B., Dorkenwald, S., Elabbady, L., Fahey, P. G., . . . Zhang, C. (2025). Functional connectomics spanning multiple areas of mouse visual cortex. *Nature, 640*(8058), 435–447. https://doi.org/10.1038/s41586-025-08790-w
- Molloy, M., & Reed, B. (1995). A critical point for random graphs with a given degree sequence. *Random Structures & Algorithms, 6*(2–3), 161–180. https://doi.org/10.1002/rsa.3240060204
- Newman, M. E. J., Strogatz, S. H., & Watts, D. J. (2001). Random graphs with arbitrary degree distributions and their applications. *Physical Review E, 64*(2), Article 026118. https://doi.org/10.1103/PhysRevE.64.026118
- Patella, P., & Wilson, R. I. (2018). Functional maps of mechanosensory features in the *Drosophila* brain. *Current Biology, 28*(8), 1189–1203.e5. https://doi.org/10.1016/j.cub.2018.02.074
- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
- Roy, K., Jaiswal, A., & Panda, P. (2019). Towards spike-based machine intelligence with neuromorphic computing. *Nature, 575*(7784), 607–617. https://doi.org/10.1038/s41586-019-1677-2
- Saenz, M., & Langers, D. R. M. (2014). Tonotopic mapping of human auditory cortex. *Hearing Research, 307*, 42–52. https://doi.org/10.1016/j.heares.2013.07.016
- Schöneich, S., Kostarakos, K., & Hedwig, B. (2015). An auditory feature detection circuit for sound pattern recognition. *Science Advances, 1*(8), Article e1500325. https://doi.org/10.1126/sciadv.1500325
- Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419
- Schuman, C. D., Kulkarni, S. R., Parsa, M., Mitchell, J. P., Date, P., & Kay, B. (2022). Opportunities for neuromorphic computing algorithms and applications. *Nature Computational Science, 2*(1), 10–19. https://doi.org/10.1038/s43588-021-00184-y
- Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011
- Smith, W. A., & Randall, R. B. (2015). Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study. *Mechanical Systems and Signal Processing, 64–65*, 100–131. https://doi.org/10.1016/j.ymssp.2015.04.021
- Song, S., Miller, K. D., & Abbott, L. F. (2000). Competitive Hebbian learning through spike-timing-dependent synaptic plasticity. *Nature Neuroscience, 3*(9), 919–926. https://doi.org/10.1038/78829
- SynSense. (2022). *Xylo Audio datasheet*. https://www.synsense.ai/wp-content/uploads/2023/06/Xylo-Audio-datasheet.pdf
- Treves, A., & Rolls, E. T. (1991). What determines the capacity of autoassociative memories in the brain? *Network: Computation in Neural Systems, 2*(4), 371–397. https://doi.org/10.1088/0954-898X_2_4_004
- Vinje, W. E., & Gallant, J. L. (2000). Sparse coding and decorrelation in primary visual cortex during natural vision. *Science, 287*(5456), 1273–1276. https://doi.org/10.1126/science.287.5456.1273
- Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., . . . Vázquez-Baeza, Y. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2
- Ward, J. L., Buerkle, N. P., & Bee, M. A. (2013). Spatial release from masking improves sound pattern discrimination along a biologically relevant pulse-rate continuum in gray treefrogs. *Hearing Research, 306*, 63–75. https://doi.org/10.1016/j.heares.2013.09.006
- Willmore, B., & Tolhurst, D. J. (2001). Characterizing the sparseness of neural codes. *Network: Computation in Neural Systems, 12*(3), 255–270. https://doi.org/10.1080/net.12.3.255.270
- Zhou, C., Franconville, R., Vaughan, A. G., Robinett, C. C., Jayaraman, V., & Baker, B. S. (2015). Central neural circuitry mediating courtship song perception in male *Drosophila*. *eLife, 4*, Article e08477. https://doi.org/10.7554/eLife.08477
