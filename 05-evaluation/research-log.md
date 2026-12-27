# Phase 05 research log

Evaluation: the final comparison of the three wirings.

This log follows the phase in chronological order. It records how the evaluation took shape, what we found when we checked it again and what we changed. The current results are in [`results.md`](results.md), and the code is in the notebooks [`01-comparative-evaluation.ipynb`](01-comparative-evaluation.ipynb), for the published evaluation, and [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb), for the revision of December 2026.

A few terms first. The project compares **spiking neural networks** (SNNs), networks whose neurons communicate with brief electrical events called **spikes**. One is wired like the auditory circuit of Johnston's organ (JO), the fly's ear, taken from the FlyWire **connectome** (Dorkenwald et al., 2024). The other two are random controls of the same size. An **Erdős–Rényi** graph keeps only the number of connections, and a **configuration model** also keeps how many connections enter and leave each neuron. Each wiring runs with fixed weights (static) and with **spike-timing-dependent plasticity** (STDP), a local learning rule, and each of these six combinations is an experimental **arm**. A **seed** fixes the random generators so that a run can be repeated. A linear **readout** names one of five songs from the spike counts of the network, so the **chance level** of the task is 0.200. Two arms are compared seed by seed with a **paired t-test**. Its **p-value** is the probability of a difference at least this large if there were none. The size of a difference is given by **Cohen's d**, the difference in units of standard deviation. The **input-only ceiling** is the accuracy of the same readout on the input layer alone, and the **operating point** is the common firing rate of 10 Hz at which every network starts. The **integration window** is how much of the response the readout counts, and the **difficulty gradient** compares the songs two at a time. **Selectivity** and **coverage** describe how concentrated the response is, and the mean weight change |Δw| and the **drift** say how much the weights moved and whether they settled.

---

## Starting point

The phase did not exist in the original structure of the project. The comparison was spread across the modeling notebooks of phase 04, each looking at one part of the problem. The control-network notebook reported the artificial wirings, the static-connectome notebook the static arm, and the notebook of the connectome with plasticity its own arm and, at the end, a factorial comparison.

It worked, but it had two problems. The comparison is the evaluation the project is built for, and it answers the research question. Yet it sat as an appendix of the last modeling notebook, mixed with the implementation details of a single arm. And the metrics were scattered. To answer "which network is best?" one had to open three notebooks and cross tables by hand.

---

## Creating the phase (1 September 2026)

We created a dedicated notebook that gathers every metric of the project in one place and ends in a reasoned verdict. Phase 04 keeps the modeling notebooks, which document **how** each network is built. Phase 05 answers **which one wins and why**.

The notebook has one section per measure.

| Section | What it measures | Why it is there |
|---|---|---|
| 1 | Classification accuracy and statistical contrasts | the main measure of the evaluation |
| 2 | Topology × plasticity interaction | the central finding of the project |
| 3 | Convergence speed | learning speed is part of the evaluation |
| 4 | Spike efficiency | the proxy for energy cost |
| 5 | Latency against integration time | what matters for small devices |
| 6 | Difficulty gradient by pair of songs | it includes the pair that separates two species |
| 7 | Selectivity and coverage | how each network represents the song |
| 8 | Weight stability | whether learning settled |
| 9 | Robustness to seed, channel mapping and contact threshold | rules out artifacts of the design |
| 10 | Quantitative verdict | a summary that can be checked |
| 11 | Conclusions and scope | what can be claimed and what cannot |

The research question now has its answer in one document, with every metric the evaluation calls for and the statistics behind each one. Separating "how it is built" (phase 04) from "which one wins" (phase 05) also makes the work easier to follow for someone coming from outside.

---

## Fifteen seeds instead of five (1 September 2026)

With five seeds per arm, the most important contrast, the connectome against the configuration model with plasticity, gave +0.156 with p = 0.17. It was not significant, largely because that control varied so much from seed to seed (standard deviation ± 0.215).

That left the conclusion half finished. The connectome clearly beat the random network, but we could not claim that it beat the control that keeps the degree sequence. That is precisely the comparison that rules out the most obvious alternative explanation, that the advantage comes from a few highly connected neurons. A recent preprint, not yet peer reviewed, also argues that topology advantages reported for connectome-constrained networks can disappear against degree-preserving controls (Dhiman, 2026).

We extended the three arms with plasticity to **fifteen seeds**, keeping the pairing by seed. The function `load_results` in `snnlib/evaluation.py` joins the two batches, so the notebooks see a single set of runs.

| | 5 seeds | 15 seeds |
|---|---|---|
| Δ against the degree-preserving control | +0.156 | **+0.107** |
| p | 0.17 (not significant) | **0.0167 (significant)** |
| Cohen's d | | **1.02** |

With fifteen seeds **the connectome with plasticity beats the other five arms with statistical significance**. On the ten added seeds alone the decisive contrast does not reach significance (+0.083, p = 0.0593), a point the results now state.

The estimated difference went **down** when seeds were added, from +0.156 to +0.107. The five-seed estimate had been inflated by noise. What changed is not that the effect grew, but that it was measured precisely enough to tell it apart from zero.

---

## Two problems in the figures (1 September 2026)

When we generated the figures of the phase we found two legibility problems. In the panel of the gain from plasticity, the label of the topology with no effect overlapped its own value, because its bar had almost zero length. We sorted the bars by size, moved all value labels to the same side and removed the redundant vertical axis. In the figures with a double code, color for topology and shade for plasticity, the legend patches used the color of the first topology, which suggested a false correspondence. We replaced them with neutral gray patches that code only plasticity.

---

## Tables brought up to fifteen seeds (28 September 2026)

The report of the phase still held five-seed means for the three plastic arms in its latency and gradient tables, from before the extension described above. The notebook already had the right values; only the report was behind. We regenerated both tables from the stored results. The most visible changes were in the gradient, where the configuration model with plasticity rose in every column and the hardest pair of the connectome with plasticity settled at **0.955**, against **0.682** for the random network.

We also added to each table the chance line that applies to it, **0.200** for latency, a five-class task, and **0.500** for the gradient, where the songs are compared two at a time. The two tables were being read as if they shared a scale, and that confusion made the hardest pair (0.750, against a two-class chance of 0.500) look better solved than the five-class task (0.566, against 0.200). The [phase 04 research log](../04-modeling/research-log.md) tells how the same problem was fixed in the figures.

No conclusion changed. The connectome with plasticity is still first on all five pairs and, from 50 ms on, along the whole latency curve.

---

## The weight table (29 September 2026)

Re-checking the phase 04 report showed that its weight-stability table and the one of this report still held five-seed means. Both also had the connectome and Erdős–Rényi **swapped** in the mean weight change |Δw|. They said the connectome moves more weight than the random network, when it is the other way round. With fifteen seeds the values are 0.543 for the connectome, 0.602 for Erdős–Rényi and 0.858 for the configuration model, with final drifts of 0.0124, 0.0252 and 0.0146. The firing rate of the connectome with plasticity in the representation section was also corrected to **17.7 Hz**.

The reading does not change. All three networks move a substantial amount of weight, and only in the connectome does that change turn into accuracy.

---

## Final consistency pass (29 September 2026)

We re-ran the notebook in full and checked every cell against its stored output and against the report. None of the inconsistencies we found was in a measured value.

**A claim the data did not support.** The report said that the connectome with plasticity "reaches 90 % of its final accuracy with fewer training presentations than the controls". It does not. **The three plastic arms reach it with the same 50 presentations**, Erdős–Rényi included, whose final value is 0.443. The indicator is relative to each network, so a poor network crosses it early without that meaning anything. What does set the connectome apart, and what the report now says with its table, is that **it is ahead at all five points of the curve**. With ten presentations it is already at 0.543. We added the same warning about the relative threshold to the notebook.

**"The only one that grows steadily."** The report described the latency curve of the connectome with plasticity that way, and so did the phase 04 report. In latency **two** curves grow steadily, the connectome and the degree-preserving control. What sets the connectome apart is that it **levels off within the range** (0.875 at 250 ms and 0.877 at 500 ms), while the control keeps rising to the end. We corrected both reports.

**An advantage that contradicted the notebook.** The section on robustness gave an advantage of the connectome over the random network at threshold 5 taken from a separate run of a threshold comparison. The notebook prints **+0.397**, from the threshold sweep. We now quote the sweep.

**The input-only ceiling, again.** The note on the ceiling at the start of the notebook said 0.226, right below a cell that prints 0.223. We adopted **0.223**, the mean over all sixty runs, and explain the other two values where they appear.

**One standard deviation printed two ways.** The robustness section printed a standard deviation of 0.037 for the connectome with plasticity, while the tables said 0.039. The first came from the population formula (`numpy.std`, ddof = 0) and the second from the sample formula (`pandas.std`, ddof = 1). We use the sample formula everywhere except in the shaded bands of the latency figure, including that value and the error bars of the accuracy figure. Cohen's d keeps the population variance, and the code now says so.

**The gradient.** Its figure drew the chance line at 0.500 without a label, and neither the notebook nor the report said that the section is a two-class task. Both say so now, the line carries its value, and the text explains that the pairs are ordered by **relative** difference. 35 vs 45 ms and 45 vs 55 ms are both 10 ms apart, and the second is harder because 10 ms is 22 % of a 45 ms interval against 29 % of a 35 ms one.

**Minor.** "20,059 synapses" became "20,059 connections (338,013 synaptic contacts)", following the convention of phase 02. The range of rates after learning became 17.7 to 33.9 Hz.

No conclusion changed. The connectome with plasticity is still the best arm in accuracy and representation, the cheapest in spikes among the plastic arms, and it still beats the other five with significance.

---

## Rethinking the next steps (6 October 2026)

An earlier version of the next steps proposed two moves. The first was to replicate the result on the connectome of a male fly. The second was to grow the network to about 9,900 neurons by copying the subgraph eight times as columns. The goal was to detect keywords in the Google Speech Commands dataset (Warden, 2018), against a baseline that Blouw et al. (2019) ran on the Loihi chip.

We changed it for four reasons.

1. **It went against the aim of the project.** We work toward **edge AI**, machine learning inside small battery-powered devices. The gap of 461 times in energy against a linear classifier comes precisely from the network already being too large for the task. Multiplying it by eight, with the same activity per neuron, also multiplies by eight the synaptic events that have to be paid for.
2. **The argument of silence was weaker than it looked.** Our network spends nothing in silence. Against a conventional network that runs all the time, it becomes cheaper below a **duty cycle** (the fraction of time with a signal) of 0.22 %, 1.81 % or 13.06 %, depending on its configuration. But a real device switches the conventional network off when there is no signal. With that switch we expect the advantage to almost disappear.
3. **Speech does not fall in the range where we expect the effect.** Words last hundreds of milliseconds, and we expect the advantage to fade on that time scale. Nothing supported betting on the level of phonemes. It seemed more prudent to start with real signals whose rhythm is closer to the one we tested.
4. **"It only works for fly songs" is not an applicable result.** We needed to state the general principle the work does show and to look for real signals with the same shape.

We rewrote the closing section of the notebook and replaced the old plan with five steps, A to E, written so that they can be followed without the jargon. They are in the [Next steps](results.md#next-steps-from-the-fly-to-low-power-devices) section of the results, the only place where the plan is described. Two ideas of the old plan survive inside step E. Growing by columns becomes one way to scale a design recipe, and the male connectome (Berg et al., 2026) becomes a test of whether the recipe belongs to one brain only. It comes from a male fly, so the comparison would test sexual dimorphism, not just repeat the experiment.

---

## Re-running the evaluation for this repository (October 2026)

When we prepared this repository we re-ran the notebook in a fresh environment, on the outputs that phase 04 regenerated. Every number came out identical. Reading each text against its output again led to a few corrections.

- The convergence section said that ten presentations already beat what "the two random networks" reach with a hundred. That holds for the two Erdős–Rényi networks (0.444 and 0.443), not for the configuration model, which reaches 0.604 static and 0.768 with plasticity.
- The latency section said that the four curves without steady growth move "around chance". They do not. All of them stay well above 0.200 and end between 0.504 and 0.562 at 500 ms.
- The efficiency section said that the static arms spend fewer spikes than the connectome with plasticity. That is true for the static connectome and configuration model, not for static Erdős–Rényi (9,235 spikes per correct answer against 6,278).
- The representation section read the high selectivity of the connectome with plasticity as real specialization, "not the trivial selectivity of a network where almost no one fires". Its coverage is in fact the lowest of the six arms, 5.851 % of the readout neurons, and a response spread evenly over so few neurons would already reach a selectivity of about 0.94. The report now says that learning concentrates the response on a small group, and that selectivity alone does not prove specialization.
- The pair 35 vs 55 ms was described as the discrimination that the real circuit performs in nature. In the fly the selectivity for the interval appears downstream of the circuit we model, so the report now presents the task as a proxy.
- Earlier versions of the next steps quoted the range of intervals where the effect holds and where it disappears, from exploratory runs whose code is not part of this repository. We now present those limits as hypotheses to test. The literature figures of that section were checked against their sources and corrected where needed.

---

## Three checks on the decisive contrast (18 November 2026)

On a later review of the statistics we looked again at the contrast between the connectome and the configuration model, both with plasticity. The notebook reported a paired t-test for it and said nothing about the assumptions of that test. We added three things to the cell of the statistical contrasts.

The first is the 95% confidence interval of the mean paired difference, which runs from +0.023 to +0.192. The second is a Shapiro–Wilk test on the fifteen differences. It rejects normality (p = 0.0153), and two seeds stand out, with differences of +0.52 and +0.35. The third is a Wilcoxon signed-rank test, which does not assume normality and gives p = 0.0084. The cell also counts the seeds in which the configuration model matches or beats the connectome, 4 of 15.

None of this changes the verdict. The rank test agrees with the t-test, and the interval excludes zero by a small margin, which is what the effect size already suggested. No simulation was run again. The cell reads the same stored results as before.

---

## Revision round: the rules come first (16 December 2026)

Omar Ruiz-Vivanco, co-author of the article, reviewed the manuscript and asked for new runs (see the [phase 04 log](../04-modeling/research-log.md)). The decisive contrast of this phase was already the weakest point of the work. It reached significance only after we added seeds, and only at two of the five windows. So this time we wrote down every rule of the analysis before running anything.

[`preregistration.md`](preregistration.md) holds those rules. The claims will rest on 80 new seeds, 15 to 94. The published seeds, 0 to 14, are reported apart. The paired t-test stays as the main test, now with its confidence interval and the paired effect size dz in every contrast. A Wilcoxon test and a bootstrap interval come with it. Saying that one network has no advantage over another now needs a test of its own. The difference must stay below 0.05, five of the 100 test songs, with 90% confidence. Holm's correction applies within each experiment. A repeated-measures ANOVA, with the seed as subject, replaces the one-way ANOVA that ignored the shared seeds. The file also fixes the design of experiment E3, including what result would count as a yes and what as a no. The sections for the other experiments will be added before each of them runs.

The tests are in `snnlib/stats.py`. `06-deployment/check_stats.py` compares each function with SciPy, with statsmodels or with a worked example. It also recomputes two published numbers from the stored runs. The decisive contrast comes out at +0.107 (p = 0.0167, CI from +0.023 to +0.192, Wilcoxon p = 0.0084). The interaction with the configuration model comes out at +0.194 (p = 0.0988, five pairs). Both match the report. The repeated-measures models need statsmodels, which we added to the environment. Installing it changed none of the pinned packages.

---

## Experiment E3: the analysis (16 December 2026)

[`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) is the second notebook of this phase. It reads the runs of the revision and applies the rules of the preregistration. It runs no simulation. Its first part covers E3, and the later experiments will get their own sections.

The verdict is E3-NO. With songs that differ only in the interval, the connectome with STDP has no advantage over the configuration model. At the gains for 10 Hz it is 0.21 behind with both sets of songs (Holm p below 10⁻²¹). At the best gain of each wiring the two are equivalent, −0.019, with a 90% CI from −0.048 to +0.009. Every network still scores well above its own input-only ceiling, so the verdict does not come from a task the networks cannot do.

Two details deserve a note. The rank test of H3.2 gives p = 0.02 in favor of the configuration model, although the t-test does not. And the best gain of the connectome with STDP lay at the edge of the tuning grid. So we went below the grid, as an exploratory step whose rule we fixed first. On the tuning seeds the connectome peaked at 0.25 times its gain. On the confirmatory seeds that gain gave 0.697, still 0.029 behind the configuration model. A lower gain does not change the verdict.

The connectome does keep one edge, and it is about cost. At its best gains it needs 7,188 spikes per correct answer against 10,549 for the configuration model, and 5,579 at the lower gain. Spikes per correct answer were a secondary measure in the preregistration.

The results are written up in Section 13 of [`results.md`](results.md). Section 12 now carries a note, because its conclusions hold for the published songs only. The figure is `docs/figures/05-revision-interval-only.png`.

The next experiments go back to the published songs. E2 measures the input-only ceiling the way the networks are read. E1 changes the wiring, the weights, the WTA pool and STDP one at a time, to find where the published lead comes from.

---

## Keeping the revision in one place (16 December 2026)

The revision adds a second task, the interval-only songs, to the published one. The discussion will use both, so we tidied the repository to keep them apart and easy to find. Sections 1 to 12 of [`results.md`](results.md) keep the published numbers. Every result of the revision goes into Section 13, one subsection per experiment. The revision notebook now has one part per experiment as well. The README gained a short section on the two tasks, the experiments and where each one lives, and the [reproduction guide](../06-deployment/README.md) gained the commands that run them. The published scripts, notebooks and outputs were not touched.

We also wrote the preregistration of E2 and E1, before running either. The six published arms belong to both experiments, so both sections had to be fixed before those arms ran on new seeds. The matched optimization of E1 starts at a quarter of the calibrated gain, because in E3 the grid stopped too early.

Last, the next steps in the results gained a note on what the configuration model suggests for anyone who builds spiking networks. It comes with a caution about Dale's principle, which experiment E5 would settle.

---

## Experiment E2: the analysis (17 December 2026)

Part 2 of [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) covers E2. It first checks that the 60 published runs, run again, give the same numbers. They do.

The published ceiling of 0.223 was too low as a yardstick. It read the Poisson input over 500 ms, before the LIF neurons. Read the way the networks are read, the input alone names 0.350 to 0.453 of the songs at 250 ms, and more at a higher gain. Five of the six published arms beat their own ceiling after Holm. The connectome with STDP + WTA is the furthest above, by 0.429. The Erdős–Rényi graph with STDP + WTA is not, at +0.025 with p = 0.055. By the rule we fixed first, we dropped the claim that it computes anything beyond its input.

Two findings were not among the tests. At 25 ms the input alone beats every network. And one feature, the total spike count of the input layer, does better than the readout of all 123 input neurons. It names 0.44 to 0.55 of the songs at 250 ms. Only the connectome and the configuration model beat it there. Every published song has the same mean Poisson rate, so this cue appears in the LIF input neurons. They give the song with the strongest pulses 9 to 13% fewer spikes. So the published songs carry their class in how much input arrives, which agrees with E3.

The results are in Section 13.2 of [`results.md`](results.md). Sections 1, 3 and 12 now carry a note on the ceiling, and the limitations gained one bullet. The figure is `docs/figures/05-revision-ceiling-by-window.png`. The README, the phase 01 and phase 04 reports and the docstring of `snnlib/evaluation.py` say the same. The web demo still shows 0.223. It will be brought up to date with the rest of the revision, once E1 is in.

---

## Experiment E1: the analysis (17 December 2026)

Part 3 of [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) covers E1, twenty arms on the published songs. The six published arms were already checked in Part 2.

Four of the six preregistered tests went the way the rules call clear. The lead of the connectome with STDP + WTA over the configuration model replicates on seeds 15 to 94, at +0.081 instead of the published +0.107. It holds against the configuration model with the real weights too, at +0.067. And it does not come from the weights. The connectome with shuffled weights is equivalent to the connectome, +0.004 with a 90% CI from −0.009 to +0.017. So the wiring adds something beyond the degrees and the weights.

The fifth test changed our reading of the published work. STDP helps the configuration model as well, by 0.253 against its WTA-only arm. With five static seeds that gain had not been significant, and we had written that plasticity pays off only on the biological wiring. The README no longer says it, and Sections 4 and 12 of [`results.md`](results.md) keep it with a dated note.

The sixth test fell between the two outcomes we had planned for. STDP adds 0.045 more to the connectome than to the configuration model. That is significant after Holm (p = 0.0056), but below the 0.05 we required before calling the wiring the substrate of learning, and the TOST cannot call it equivalent to zero. So the claim cannot be made, and it cannot be ruled out. The published interaction, measured against the static arms, is larger, +0.109. About 0.06 of it is the WTA pool, which helps the connectome and hurts the configuration model even without STDP.

Two secondary results deserve a place in the paper. Without learning the real wiring gives no advantage. The static connectome is 0.028 behind the configuration model, and with shuffled weights it does better than with its own. And with STDP the connectome is the cheapest learner, with 26% fewer spikes per correct answer than the configuration model and 15% fewer than the connectome with shuffled weights.

The matched optimization needed the extension of the grid that the preregistration had foreseen. Three arms peaked at 2, the top of the grid, so they ran at 3, and the two static ones then at 4. All four ended up peaking inside the grid. At its best gain the connectome with STDP + WTA still leads, by 0.050, and the two static arms are equivalent.

The results are in Section 13.3 of [`results.md`](results.md), with two figures, `docs/figures/05-revision-factorial-extended.png` and `docs/figures/05-revision-weights-2x2.png`. Sections 3, 4 and 12 and the limitations carry notes. The README, the phase 03 and phase 04 reports say the same.

---

## Experiment E4 joins the revision (18 December 2026)

Our plan ran E4 only if E3 came out in favor of the connectome. It did not, so E4 had been left out. E1 changed our mind. The lead of the connectome with STDP + WTA, on the published songs, is now the main positive result that survives, and it was measured with one channel mapping only. The published report had tried other mappings on the connectome alone, and a random one lifted its static arm from 0.566 to 0.736. A referee could ask whether the lead, or the static result, depends on the mapping. So we added E4 to the [preregistration](preregistration.md) before any of its runs. It runs the connectome and the configuration model, static and with STDP + WTA, with a random mapping per seed and their own gains. E5 stays out for now.

---

## Experiment E4: the analysis (18 December 2026)

Part 4 of [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) covers E4. All three preregistered tests settled.

The lead of the connectome with STDP + WTA survives a random mapping, at +0.073 against +0.081 with the published one. The two are equivalent (TOST p = 0.001). So the lead does not depend on which input neuron hears which channel.

The surprise was without learning. With a random mapping the static connectome beats the static configuration model by 0.097 (Holm p = 1.8 × 10⁻¹⁴). The random mapping lifts the static connectome by 0.134 and barely moves the control. With the published mapping the static connectome had been 0.028 behind. So the published finding that the wiring helps only when the network learns came from the mapping we chose. With a random mapping STDP + WTA adds as much to the configuration model as to the connectome, measured against the static arms, and the published interaction is gone (−0.024, p = 0.098). E4 had no arms with the pool alone, so it says nothing about the extra 0.045 of STDP alone.

This changes the account that E1 had left us with. On the published songs the real wiring helps with and without learning. What it does not do is help learning more than it helps a static network. The sentence "without learning the real wiring gives no advantage" now carries "with the published mapping" in Section 13.3, in the README and in the phase 04 report.

The results are in Section 13.4 of [`results.md`](results.md), with the figure `docs/figures/05-revision-channel-mapping.png`. Sections 4, 11 and 12, the limitations, the README and the phase 03 and 04 reports carry notes.

---

## Experiment E5 joins the revision (18 December 2026)

E5 was optional in our plan. We run it to close the experiments of the revision. STDP has never helped the Erdős–Rényi graph, and the paper says why only in passing. That graph breaks Dale's principle, since almost all of its neurons send both signs, and it does not keep the degrees. E5 adds a random graph in which every neuron keeps one sign. We wrote its rules into the [preregistration](preregistration.md) first. One side effect of that graph went into the preregistration too. Its input layer sends about twice as many excitatory connections as in the other wirings, so E5 cannot tell the signs apart from that larger reach.

---

## Experiment E5: the analysis (18 December 2026)

Part 5 of [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) covers E5. The three preregistered tests all held.

A random graph whose neurons keep one sign does better than the Erdős–Rényi graph, by 0.139 with STDP + WTA. Some of that may come from the larger reach of its input layer, as we wrote before the runs. The configuration model is still 0.214 ahead of it, so keeping the degrees matters on top of the signs. And STDP now helps the random graph, by 0.103, about half of what it adds to the configuration model. The Erdős–Rényi graph gets nothing from it, as before.

So the failure of the Erdős–Rényi graph has two causes, and the rule of the paper changes with it. STDP helps a random wiring once its neurons keep one sign, and it helps most when the degrees are kept too. The static arm of the new graph fires very unevenly from seed to seed, so its accuracy is the least certain number of the experiment.

The results are in Section 13.5 of [`results.md`](results.md), with the figure `docs/figures/05-revision-dale.png`. Section 12, the next steps and the README carry notes. With E5 the experiments of the revision are complete.

---

## Corrections to the published measures: the plan (21 December 2026)

With the experiments done, we turn to four published measures that the review found incomplete. The energy estimate left out the WTA pool and used the mean out-degree. The rate of 10 Hz mixed the input layer with the population we read. The table of structure showed one realization of each control. And the published tables tested fewer seeds than they averaged. None of this asks a new question. Two of the fixes need new runs, though, so we wrote what we will measure into the [preregistration](preregistration.md) before running them. To count the events of the circuit apart from those of the WTA pool, the extended output of `snnlib/evaluation.py` gains one field. No published field changes.

---

## Corrections to the published measures: the analysis (21 December 2026)

Part 6 of [`02-revision-analysis.ipynb`](02-revision-analysis.ipynb) covers the corrections, and Section 13.6 of [`results.md`](results.md) reports them.

The energy gap grew the most. Counted exactly, the connectome with STDP + WTA spends 956,543 synaptic events per song instead of 184,859, two thirds of them in the WTA pool, so a linear classifier now does the task for 2,384 times less energy, not 461. Our conclusion of no energy advantage only gets stronger. The rates of the two populations showed that the static connectome is read from its quietest population, 5.4 Hz at calibration against 7.3 Hz in the configuration model, and that after learning about 66 neurons respond at about 278 Hz each. The structure of the controls over 80 realizations matched what seed 0 had shown.

The statistics on the same seeds held one surprise. With every static arm now run on all fifteen published seeds, plasticity helps the configuration model significantly there too, by 0.196. So the published sentence that it pays off only on the biological wiring rested on five static seeds, not on the wiring. Against the configuration model, the connectome needs 26% fewer spikes per correct answer, the number that replaces "four times fewer" in the abstract.

With this the revision is complete. We added Section 14 to `results.md` with the conclusions that hold now, renamed Section 12 to mark it as the published one, and rewrote the limitations and the parts of the next steps that the revision had made stale. The next steps had one wrong number of their own. The Erdős–Rényi graph with STDP + WTA ends 0.353 below the configuration model on the published songs, not 0.325.

---

## A coherence pass before version 1.1.0 (21 December 2026)

Before the release we read the whole repository against the conclusions of Section 14, with four independent read-throughs, one for phases 01 to 03, one for phase 04, one for this phase and one for the rest. Most findings were wording, and no measured value changed.

- **STDP against STDP + WTA.** E4's −0.024 and the +0.103 of the random graph with one sign per neuron compare STDP + WTA with the static arms. H1.4 compares STDP with the WTA pool alone. Several sentences read the first as if it settled the second. They now say which contrast they mean, and the analysis of E4 notes that it had no arms with the pool alone.
- **Rounding.** Means that fall exactly halfway are now rounded up everywhere. Six values moved by 0.001, to 0.037 (the WTA pool alone on the connectome), 0.191 (the random graph with one sign per neuron above its ceiling), 0.353 (the gap between the configuration model and the Erdős–Rényi graph with STDP + WTA), 0.697 (the connectome at a quarter of its gain), and 0.539 and 0.383 (the connectome with STDP + WTA on the two sets of interval-only songs, at the gains for 10 Hz). Two other values were wrong. The readout of the static connectome at test is 5.2 Hz, not 5.3, and the cost of the static connectome changes by 1.05 to 1.48 times across gains, not 1.1 to 1.5.
- **Traceability.** The tables of the [revision notebook](02-revision-analysis.ipynb) now print small p-values in scientific notation instead of 0.0000. They also print the bootstrap interval and the range left when one seed is dropped, which the preregistration promised for every confirmatory test. Both agree with the t-tests except for H2.6. Its bootstrap interval just misses zero while the t-test does not, and the decision stays with the t-test, as a dated note in the preregistration explains. The notebook also prints a few numbers that `results.md` quoted and no output showed.
- **The published notebook.** [`01-comparative-evaluation.ipynb`](01-comparative-evaluation.ipynb) keeps its numbers and now carries dated notes where Section 14 changed its reading.
- **Results.** The random graph with one sign per neuron carries the caveat of its wider input reach wherever its gain is read. The next steps now state what experiment E3 predicts for bearing faults, use the methods of the revision and make the WTA pool, which spends two thirds of the events, a target of the work on energy.

The web demo had already moved to the 80 seeds in the commit that followed the analysis. This pass corrected two of its numbers, 0.398 and 0.968, and a few sentences.

---

## Version 1.1.1 (21 December 2026)

Zenodo did not archive version 1.1.0. Its GitHub integration answered the release with a server error, and the most likely cause is the citation file, which now lists two licenses, MIT for the code and CC BY-NC 4.0 for the data. Zenodo reads a `.zenodo.json` before the citation file, so we added one with the same metadata and the MIT license, and kept both licenses in `CITATION.cff` for GitHub. The tag v1.1.0 stays as it was published. Version 1.1.1 also carries the corrections we found while preparing the article, among them two means that fall exactly halfway, now rounded up like the rest (0.539 and 0.383 in the table of E3).

**22 December 2026.** The ORCID iDs of the two authors were swapped in `README.md`, `CITATION.cff` and `.zenodo.json`, and the Zenodo record of version 1.1.1 took them from there. We checked both iDs in the ORCID registry and swapped them back. Luis Javier Mora-Aguilar is 0009-0004-1318-2306 and Jean Carlo Alvarez-Torres is 0009-0004-9406-639X. The record of version 1.1.1 has to be fixed on Zenodo itself, and the next release will read the corrected files.

---

## The second round of the review (27 December 2026)

On 26 December 2026 Omar Ruiz-Vivanco sent a second round of his simulated review. He had read the revised manuscript, the summary we wrote for the directors and the corrected thesis, and he had analyzed the stored runs of version 1.1.1 again. He asked for four changes and several small ones. We checked every number he gave against the stored runs before doing anything, and all of them came out the same.

We then wrote a new section of the [preregistration](preregistration.md#second-round-of-the-review) and pushed it, with the one new arm, before that arm ran. The section also says which of the analyses were not blind, because Omar or we had already computed them.

What we found, all in Part 7 of the [revision notebook](02-revision-analysis.ipynb) and in Section 13.7 of [`results.md`](results.md):

- **Seeds 15 to 44 had been run before.** The C version of the model that Omar wrote in the first round ran seeds 0 to 44 with the published songs, and its results reached us before the preregistration. So those seeds were not unseen, as we had written. On seeds 45 to 94 alone every confirmatory test keeps its sign, and every significant one stays significant. Two claims of equivalence, H3.2 and H5.4, need all 80 seeds, and the extra gain of the connectome from STDP (H1.4) is +0.054 there, just above the margin. A dated deviation in the preregistration records the overlap.
- **STDP adds nothing to Rd beyond the WTA pool.** The new arm, Rd with the pool and without STDP, scores 0.606, and Rd with STDP + WTA 0.587. H5.4 is −0.018 and equivalent within ±0.05. So the +0.103 of H5.3 came from the pool, and STDP itself helps only the wirings that keep the degrees. Section 14 changed with it.
- **A stricter ceiling.** The better of two readouts of the input layer alone. Four of the six published arms beat it, and neither Erdős–Rényi arm does.
- **Smaller points.** Without learning the real weights hurt (−0.061 and −0.053). With the spikes of the WTA pool counted, the connectome still needs 26% fewer spikes per correct answer than the configuration model (7,443 against 10,066). That count is now the main one. The two static arms that fire unevenly do not change any contrast once their rates enter a regression. H1.5 shares its corrected p-value with H1.1 because of how Holm's method steps down.

Besides Part 7 and Section 13.7 we rewrote Section 14, the limitations and two of the next steps, and added dated notes to Sections 1, 3, 13.2, 13.3, 13.5 and 13.6. A dated note in the published notebook says the same. One rounding was wrong in the table of Section 13.3. The configuration model with tied weights and the WTA pool alone scores 0.4675, which rounds up to 0.468, not 0.467. Omar also pointed out that we called the revision "the 2027 revision" although it was done in December 2026. Every text of the repository now calls it the December 2026 revision. The branch `revision-2027` keeps its name, and the preregistration kept its rules and only changed its title.

Before the commit we read every number of this round against the stored runs, in the repository, the article, the thesis, the abstracts and the summary for the directors. A few places still gave the first-round ceiling alone, quoted the spikes without the pool in a current claim, or said 115 hours instead of 117. We fixed them in the results of phases 03 and 04, in the deployment guide and in the notes of the phase 04 notebooks. Short notes in Parts 2, 5 and 6 of the revision notebook now point to Part 7. Section 13 says that its spike counts before Section 13.7 leave out the pool.

---

## Where the phase stands

```
05-evaluation/
  01-comparative-evaluation.ipynb   every metric and the verdict
  02-revision-analysis.ipynb        analysis of the December 2026 revision, one part per experiment, one for the corrections and one for the second round
  preregistration.md                rules of the December 2026 revision, written before its runs
  results.md                        findings of the phase and next steps
  research-log.md                   this document
```

Figures, in `docs/figures/`: `05-accuracy-by-topology`, `05-topology-plasticity-interaction`, `05-readout-convergence`, `05-spike-efficiency`, `05-latency-integration-window`, `05-difficulty-gradient`, `05-representation`, `05-weight-change-vs-accuracy` and, from the December 2026 revision, `05-revision-interval-only`, `05-revision-ceiling-by-window`, `05-revision-factorial-extended`, `05-revision-weights-2x2`, `05-revision-channel-mapping`, `05-revision-dale`, `05-revision-energy-exact` and, from the second round, `05-revision-stdp-over-wta` and `05-revision-ceiling-strict`.

---

## Open questions

- **The operating point is matched before learning**, not after, so accuracy must always be read together with the spikes per correct classification.
- **The advantage over the degree-preserving control is moderate.** It was +0.107 on the fifteen published seeds and is +0.081 on 80 new seeds, and it should always be reported with its interval.
- **The readout is linear.** A non-linear decoder could change the order of the topologies, and not necessarily in the same way for all of them.
- **What does the real wiring do with the published songs?** E1 places the lead in where the connections go, not in their weights, and E4 shows it with and without learning once the mapping is random. With songs that differ only in the interval the lead disappears (E3), and in the published songs the class is also carried by how much input arrives (E2). So the real wiring may be better at reading how much input arrives. No experiment has tested that directly.
- **Why does the WTA pool help the connectome and hurt the configuration model?** Without STDP it moves them in opposite directions, by about 0.03 each. It also lifts the two random graphs, by 0.048 and 0.121. We have not looked into it.
- **Is the readout short of training songs?** It fits one weight per neuron and class from 100 songs. On the input layer, a single sum of spikes beats the full readout of the 123 neurons. A readout with fewer features, or more training songs, might read the networks differently.

---

## References

- Berg, S., Beckett, I. R., Costa, M., Schlegel, P., Januszewski, M., Marin, E. C., Nern, A., Preibisch, S., Qiu, W., Takemura, S.-y., Fragniere, A. M. C., Champion, A. S., Adjavon, D.-Y., Cook, M., Gkantia, M., Hayworth, K. J., Huang, G. B., Katz, W. T., Kämpf, F., . . . Jefferis, G. S. X. E. (2026). Sexual dimorphism in the complete *Drosophila* male central nervous system connectome. *Cell, 189*(18), 5504–5526.e15. https://doi.org/10.1016/j.cell.2026.08.015
- Blouw, P., Choo, X., Hunsberger, E., & Eliasmith, C. (2019). Benchmarking keyword spotting efficiency on neuromorphic hardware. In *Proceedings of the 7th Annual Neuro-inspired Computational Elements Workshop (NICE ’19)* (pp. 1–8). ACM. https://doi.org/10.1145/3320288.3320304
- Dhiman, N. (2026). *Topological sensitivity in connectome-constrained neural networks* (arXiv:2604.04033) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2604.04033
- Dorkenwald, S., Matsliah, A., Sterling, A. R., Schlegel, P., Yu, S.-c., McKellar, C. E., Lin, A., Costa, M., Eichler, K., Yin, Y., Silversmith, W., Schneider-Mizell, C., Jordan, C. S., Brittain, D., Halageri, A., Kuehner, K., Ogedengbe, O., Morey, R., Gager, J., . . . The FlyWire Consortium. (2024). Neuronal wiring diagram of an adult brain. *Nature, 634*(8032), 124–138. https://doi.org/10.1038/s41586-024-07558-y
- Warden, P. (2018). *Speech Commands: A dataset for limited-vocabulary speech recognition* (arXiv:1804.03209) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.1804.03209
