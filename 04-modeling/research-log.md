# Phase 04 research log

Modeling: auditory encoding and the comparison of three wirings.

This log follows the phase in chronological order. It records what we tried, what we found when we looked again and how we fixed it. The current results are in [`results.md`](results.md), and the code is in the four notebooks of this folder and in its scripts.

A few terms first. A **spiking neural network** (SNN) is a network whose neurons communicate with brief electrical events, **spikes**. Our neurons are **leaky integrate-and-fire** (LIF) neurons with three synaptic channels. Each adds up its input, leaks it slowly and fires when its voltage crosses a threshold. The wiring is the auditory circuit of Johnston's organ (JO), the fly's ear, taken from the FlyWire **connectome** in phase 02 (Dorkenwald et al., 2024). The networks learn with **spike-timing-dependent plasticity** (STDP), which strengthens a connection when the sending neuron fires just before the receiving one, and they are kept in check by **winner-take-all** (WTA) inhibition. We compare the connectome with two random **control topologies**, an Erdős–Rényi graph and a configuration model that keeps the number of connections of each neuron. Each wiring runs with and without plasticity, and each of these combinations is an experimental **arm**. A **seed** fixes the random generators so that a run can be repeated. A **linear readout** (a logistic regression) names the stimulus from the spike counts of the network. Its accuracy is compared with the **chance level** and with the **input-only ceiling**, the accuracy of the same readout on the input layer alone.

---

## Starting point (August 2026)

The phase began with four notebooks and a report. One notebook turned sounds into spike trains, one ran the random control with plasticity, one the connectome with fixed weights and one the connectome with plasticity.

The task was to tell apart six pure tones, grouped into six levels of difficulty. The measure was the Pearson correlation between the firing-rate profiles that two classes evoked, read as "low correlation means the network tells them apart".

---

## The measure did not measure what we wanted

Our evaluation calls for classification accuracy, convergence speed, spike efficiency, selectivity and synaptic stability. What we had was a correlation, and it had three problems. It was not what the evaluation asks for, it had no reference value that could be interpreted, and a handful of very active neurons dominated it.

We replaced it with a standard train, freeze and read-out protocol.

1. The network is trained with STDP on training stimuli.
2. Its weights are **frozen**.
3. Its responses to the training stimuli are recorded with the frozen weights.
4. Its responses to test stimuli it has **never seen** are recorded.
5. A linear readout is trained on (3) and evaluated on (4).

The readout is trained in every arm, the static ones included, so that the comparison measures how well the network separates the stimuli and not whether a decoder is present. The readout population leaves out the input neurons.

The new measure has a meaning. It is the proportion of correct answers on unseen stimuli, against a known chance level. It also gives the efficiency metrics that matter for edge AI, machine learning that runs inside small devices instead of in the cloud.

---

## Re-running every step (late August 2026)

At the end of August we re-ran every step of the encoding and of the experiment from the stored data instead of relying on the saved reports. Six problems came to light.

### The filterbank was broken

`scipy.signal.gammatone(ftype='fir')` returns **661 coefficients (15 ms) for every channel**, whatever its center frequency. The gammatone response at 80 Hz lasts much longer than that, so the filter was cut short. When we measured it, the bandwidth at −3 dB was **78.4 to 86.5 Hz in every channel**. The theoretical ERB, the bandwidth an auditory filter should have, goes from 33.3 to 65.7 Hz. At 80 Hz the filter was 2.5 times wider than it should be. The text of the notebook also claimed to use the recursive (IIR) filters of Slaney (1993), which is not what the code did.

We implemented the **analytic impulse response** of the gammatone filter (Patterson et al., 1992), with a length matched to each center frequency. Each response lasts eight time constants, which is 37.5 ms at 80 Hz and 19.0 ms at 380 Hz. We discarded `ftype='iir'`. At these frequencies its poles sit so close to the unit circle that the filter **diverges numerically**, and its output reaches between $10^{85}$ and $10^{92}$ for an input bounded by 1. The [audio-encoding notebook](01-audio-encoding.ipynb) shows both failures.

The bandwidth now matches the theoretical ERB within 1 Hz, and the excitation patterns of different frequencies are clearly separated instead of all looking alike.

### The normalization left a shortcut

The rate map of each stimulus was normalized by its **peak**. Since the ratio between mean and peak depends on the center frequency, the total number of spikes ended up different between classes. On the easiest level one class produced clearly more spikes than the other, enough for a classifier to succeed by **counting spikes** without using the frequency content at all.

The normalization now fixes the **mean rate** of the map. Every stimulus has the same expected number of spikes, and the shortcut, which would have inflated the accuracy of every arm alike and made the comparison blind to topology, is gone.

### An artifact that treated each frequency differently

The envelope was extracted with a 2 ms rectangular moving average, which does not smooth carriers of a few hundred hertz. When we tried longer windows something worse appeared. A moving average of *T* ms has **exact zeros at the multiples of 1/T**, so some tones came out perfectly smooth and others kept their ripple. That is a difference **between frequencies** that has nothing to do with the stimulus classes and that a classifier could exploit. The current notebook shows the same effect with the 2 ms window. The ripple that survives is 0.169 at 150 Hz and only 0.001 at 250 Hz, the carrier of the song.

The envelope is now the **Hilbert envelope**, the magnitude of the analytic signal, which uses no window (Smith et al., 2002). Its ripple is 0.000 at every frequency tested.

### The compression flattened the excitation pattern

After rectification the signal was compressed with an exponent of 1/3. That squeezes five orders of magnitude of energy into fewer than two, and after normalization the floor dominates the profile. In the current notebook the mean similarity between the patterns of different tones is 0.705 with the cube root and 0.301 with the replacement.

The replacement is the **rate-level function of an auditory fiber** (Sachs & Abbas, 1974). It is a sigmoid on the level in decibels, with a threshold and saturation, and it is referred to a fixed level of the model rather than to the peak of each stimulus. A real fiber has a threshold and fires only spontaneously below it, and the pattern of excitation recovers its peaked shape instead of a plateau. The fixed reference also avoids an automatic gain control per stimulus.

### The seeds encoded the class

The spike trains were generated with one seed for class A and the next seed for class B, at every level. Two classes never shared a realization of the random process, so even two identical stimuli would have produced different responses, and that difference added to any real one. Besides, the saved files held fewer distinct trains than files, and each model saw each stimulus exactly once, with no variability at all.

The seed now depends on the **repetition**, never on the class. Each stimulus is presented 20 times for training and 20 for testing, with disjoint seeds. Without this there is neither a test set nor any statistics.

### A comparison that changed two things at once

Every comparison so far set the **static connectome** against an **Erdős–Rényi network with STDP and WTA**. The two arms differed in topology and in plasticity at the same time. They also differed in 50 extra inhibitory neurons and in the weight ceiling. No difference could be pinned on the wiring. The notebook of the connectome with plasticity had, moreover, **never been run**. Its cells had no outputs and its results folder was empty, while the report listed those outputs and called that condition the central hypothesis.

We moved to a **full factorial design**. Each of the three topologies ran with and without plasticity and with five seeds, thirty runs in all, every one executed and every contrast paired by seed. It is the only way to answer the research question. With the earlier design, a difference could come from topology, from plasticity or from their interaction, and there was no way to tell.

---

## The task had a ceiling (28 August 2026)

With the measure fixed, a bigger problem showed up.

We trained the same linear readout **directly on the spike counts of the 123 input neurons**, with no network in between. It reached an accuracy of **1.000 at 100 ms**, the window in which the networks were compared.

The task was solved before the signal entered the circuit. The three topologies could only **degrade** that information, so the experiment measured which one destroyed least, not which one computed best. With that ceiling the research hypothesis could not be tested, and that alone explained why the control that scrambles the wiring most came out best.

It is the most important methodological finding of the phase, and it was hidden. Without this measurement, the results would have been read as a property of the topologies when they were a property of the task.

---

## Changing the task: from pure tones to the courtship song (30 August 2026)

We replaced the task with the discrimination of the **inter-pulse interval** of the courtship song, the time between the clicks that a male produces with his wing. It is one of the main cues a female uses to recognize her species (Bennet-Clark & Ewing, 1969). Our network covers only the first stage of the song pathway. In the fly the selectivity for the interval appears further downstream (Baker et al., 2022; Zhou et al., 2015), so the interval is a proxy task imposed on this circuit.

It had the property we needed. Two songs with the same carrier have the same spectrum (cosine 0.99996), so **the interval is not in the rate code of the input**. The input-only ceiling dropped to 0.226 with the five seeds of the time, and it was 0.223 over the sixty runs of the final design. The December 2026 revision found that the strength of the pulses still changes with the class, and that the input read like the networks names 0.350 to 0.453 of the songs.

A design decision came with the change. **The readout counts spikes in a window, with no temporal resolution.** A readout with temporal resolution would read the interval straight from the input and bring the ceiling back. By counting, the network has to turn temporal structure into differences in firing rate.

This change turned a negative result that could not be interpreted into a positive and significant one. With tones, plasticity made the connectome slightly worse. With songs, on the same five seeds, it improved it by **+0.314** (p = 0.0047), and the connectome with plasticity beat the random network with plasticity by +0.452 (p = 0.0006). The central finding appeared at once. **Plasticity pays off on the biological topology** (+0.314), and much less on the controls (+0.120, not significant, on the degree-preserving control, and −0.016 on the random network). With fifteen seeds the published values are +0.309, +0.164 and −0.001, as [`results.md`](results.md) reports. Their direction is the same. On the 80 seeds of the December 2026 revision they are +0.334, +0.226 and +0.023, so the gain of the configuration model is significant after all.

The ceiling check became a **permanent metric**. Every run now reports `input_accuracy` next to the accuracy of the network.

---

## The axis of difficulty

On the tone task, with 500 ms stimuli, every condition came close to perfect accuracy. Adding Gaussian noise did not help, because the filterbank averages it out, and accuracy stayed at the top even with strong noise.

The axis of difficulty became the **integration window**, the length of the response that the readout counts, from 25 to 500 ms. All the windows come from the same simulation, and only the stretch that is counted changes. This axis has no ceiling, and on the interval task it can be read mechanically, since a short window holds only a few song pulses. It is also the variable that matters for low-power devices, where a shorter window means fewer spikes, less energy and less latency.

---

## A channel mapping anchored to anatomy

The 32 channels of the filterbank were assigned to the input neurons in order of their FlyWire identifier (`root_id`), a statistical proxy with no anatomical basis. Once phase 02 recovered the JO-A and JO-B subtypes, the mapping was anchored to anatomy, with JO-B on the low channels and JO-A on the high ones. Four mappings now run as comparable conditions. Besides the anchored one there is its inverse, the earlier proxy and a random assignment.

The control rules out a lucky assignment. With all four mappings the connectome with plasticity stays between 0.880 and 0.920. It also showed something we had not expected to see so clearly. In the interval task tonotopic anchoring **does not help**, which makes sense because the five songs share the carrier and there is no frequency axis to exploit. We kept the anchored mapping anyway, because it is the **conservative** choice. The connectome reaches its advantage from the least favorable of the four mappings.

---

## Validating the contact threshold (31 August 2026)

The subgraph keeps only connections with at least 5 synaptic contacts, a threshold that removes a third of the JO neurons. We rebuilt the subgraph at thresholds of 1, 3, 5 and 10 contacts. At each one we recalibrated the operating point and ran the whole task (details in [`results.md`](results.md) and in the [phase 02 research log](../02-data-understanding/research-log.md)).

Without a threshold, performance drops. At threshold 3 the advantage of the connectome looks larger mainly because the random control gets worse. The advantage holds at every threshold that can be calibrated (+0.680, +0.397 and +0.370 at 3, 5 and 10 contacts). We kept 5, a value fixed before any result and the one used by Dorkenwald et al. (2024).

---

## Comparison with conventional networks (1 September 2026)

The motivation of the project appeals to the energy efficiency of spiking networks. We checked whether that advantage shows up on this task.

The first comparison was against a fixed reference perceptron, and it made the spiking network look cheaper. A fixed model is an arbitrary yardstick, so we built the **energy-accuracy frontier** of both families instead, the cheapest model of each kind at every level of accuracy. The result reversed the picture. A **linear** classifier on 10 time windows reaches an accuracy of 0.960 with 6,150 multiply-accumulate operations, 0.0095 µJ. The spiking network needs 184,859 synaptic events to reach 0.880. **The gap is 461×, and no tuning closes it.** To break even, a synaptic event would have to cost 0.034 times a multiply-accumulate operation, and published costs point the other way.

The cause is neither the topology nor plasticity but the **scale of the problem**. A subgraph of 1,239 neurons is oversized for a five-class task that a linear model solves with 6,150 operations.

The one advantage we found is silence, and it rests on an assumption. If silence produces no input spikes, the spiking network fires nothing and costs nothing, while a conventional network runs a full inference in every window. In an always-on setting the spiking network is cheaper below a duty cycle of 13.06 % in its sparsest regime, and below 0.22 % in its most accurate one.

**What this means for the project.** The claim of energy efficiency over conventional networks **cannot be made**. It lies outside the declared scope, which compares the spiking networks with one another, and there the connectome needed 4.0 times fewer spikes per correct answer than the random network. The revision made the fair comparison, with the configuration model, and it is 26% fewer.

---

## Control of the plasticity rule

When the weight ceiling `wmax` was corrected in phase 03, so that no connection is clipped before learning, the ceiling rose from four times the mean excitatory weight to about 16 times. That leaves more room for potentiation, which could be a problem in itself. We ran a control with four variants of the rule on the connectome, two ceilings times two learning rates, with three seeds each.

On the tone task none of the variants made plasticity useful. On the song task the standard configuration already gave a large gain, so the problem had been the task, not the rule. The stored output of the control still came from the tone task, and it was only re-run on the song task in October 2026 (see the section on re-running the pipeline, below).

---

## Two tasks that were easy to confuse (28 September 2026)

The phase measures accuracy in two ways, and the figures did not say so. Five-class accuracy has its chance level at 0.200. The difficulty gradient compares the songs **two at a time**, so its chance level is 0.500. In the figure of the static connectome the two panels sat side by side with both axes labeled just "Accuracy" and with two chance lines at different heights. The natural reading, that the hardest pair (0.750) does better than the five-class task (0.566), was the wrong reading.

The notebook of the static connectome now explains both tasks before showing any number, with their chance levels and how to read one against the other. Each accuracy is read against its own chance line, 0.566 against 0.200 and 0.750 against 0.500, and the two are not compared. The figures now label their axes as five-class or two-class accuracy and write the value of each chance line next to it. Under each bar of the gradient they name the two songs being compared. The report says plainly that chance rises from 0.200 to 0.500. No measured value or conclusion changed. It was a labeling problem.

---

## Tables updated to fifteen seeds (28 September 2026)

The three arms with plasticity went from five to fifteen seeds on 1 September, with `extra_seeds.py`, because five seeds could not resolve the contrast with the configuration model. Some tables of the report still held five-seed means, although the notebooks had already been re-run. We regenerated them from the stored results and noted under each table how many seeds each arm has. The most visible change was in the pair that separates the two species, where the connectome with plasticity had been described as perfect and scores 0.998 with fifteen seeds. The conclusion stands, and the adverb became "almost".

No conclusion changed. The connectome with plasticity is still first on all five pairs of the gradient and, from 50 ms on, along the whole latency curve. At 25 ms it is still slightly below two static arms, as before. With so short a window every arm sits between 0.328 and 0.444, and the order between them says little.

---

## Final consistency pass (29 September 2026)

We re-ran the four notebooks in full and checked every cell, both reports and every output file against each other. None of the inconsistencies we found was in a measured value. They included leftovers of the tone task (a notebook still announced six tones above a cell that prints a chance level of 0.200), five-seed figures that had survived the extension to fifteen seeds, and a table of thresholds that mixed two different runs, which we split. They also included two p-values copied wrongly, standard deviations computed with a different convention from the rest of the report, an error in one row of the energy frontier, "synapses" written where the text meant connections, and a description of the difficulty gradient that suggested an order by milliseconds instead of by relative difference.

---

## Re-running the pipeline for this repository (October 2026)

When we prepared this repository we re-ran the whole pipeline in a fresh environment and checked every number against its output. The stored results came out identical, with one expected exception. The control of the plasticity rule ran on the song task for the first time. The configuration we use turned out to be the best of the four variants (0.863 ± 0.045 over three seeds), and every slower or more constrained variant does worse.

The check also corrected a few readings.

- One notebook compared the anchored and random channel mappings after sorting each list of accuracies by value instead of pairing them by seed. Paired by seed, the difference (−0.170) gives p = 0.0327, the same value as the notebook of the connectome with plasticity.
- The duty cycle below which the sparsest spiking network becomes cheaper is 13.06 %, and the break-even cost of a synaptic event, once the additions of the linear classifier are counted, is 0.034 times a multiply-accumulate operation.
- In the two Erdős–Rényi arms the hardest pair of the gradient comes out slightly better than the next one. The order by relative difference holds in four of the six arms, not in all six.
- The band of the `scipy` FIR filter is 78.4 to 86.5 Hz, as the notebook measures it.
- With the shortest integration window (25 ms) every arm is well above chance, between 0.328 and 0.444. An earlier description said almost none of them was.

---

## Revision round, step 1: getting the code ready (16 December 2026)

In December 2026 Omar Ruiz-Vivanco sent us a review of the manuscript. He is a co-author of the article, and he wrote it the way a referee would. He had also built his own version of the model in C and run it with new seeds. Three of his points concern this phase.

Plasticity helps the configuration model too, not only the connectome. The input-only ceiling of 0.223 was measured under easier conditions than the networks face. And the control networks change more than the wiring, because each of their weights is drawn at random from the whole polarity.

We checked each point with our own code before touching anything. His simulator gives exactly our fifteen published static runs. Our Brian2 code, reading the input layer over 250 ms after its LIF neurons, gives 0.37 to 0.47 for the ceiling, the values he found. The weights are a real difference too. In the connectome, the excitatory connections that leave the input layer have a mean weight of 0.53. The other excitatory connections average 1.02. In the controls the first group becomes average, about 0.96.

Those checks were pilots, run outside the repository, and nothing here depends on them. The runs that will decide what we report are fixed in [`../05-evaluation/preregistration.md`](../05-evaluation/preregistration.md), on seeds that nobody has seen yet.

This step only prepares the code. These are the changes in `snnlib/`.

- `graph.py` has three new wirings. `connectome_shuffled_weights` keeps the real wiring and draws the weights the way the controls do. `configuration_tied_weights` keeps the connections of the configuration model and gives each one a real weight of its sending neuron. `er_dale` is a random graph in which every neuron keeps the sign of its outputs. A table in the module docstring says what each wiring keeps.
- `audio.py` can make songs with a fixed number of pulses, and songs in which every pulse has the same strength.
- `evaluation.experiment()` has a `stimulus` option, to choose the songs, and an `extended` option. With `extended`, a run also reports the readout on the input neurons inside the network and the rates of the input layer and of the readout population. It also counts the synaptic events exactly, WTA pool included.
- `evaluation.input_ceiling()` is new. It reads the input layer alone the way the networks are read, for every window and every input gain.
- `network.py` returns the out-degree of each neuron and, when asked, the spikes of the WTA pool.

Three scripts run the new experiments. `revision_specs.py` writes every arm of the revision as data. `revision_runner.py` runs them in parallel, picks up where it stopped and refuses to run from uncommitted code. `input_ceiling_runner.py` does the same for the ceiling.

Every new option has a default that gives the old behavior. We tested that with `06-deployment/check_backward_compat.py`. The published wirings, channel maps and songs give the same hashes as before the changes. Five published runs, simulated again, come out identical to the stored ones, field by field. Two of them had the new metrics switched on, one with the WTA pool recorded, and still did not move.

Two things came out of these tests. The first is about energy. The published estimate multiplies the spikes by the mean out-degree, 16.19. Counted neuron by neuron, the static connectome (seed 0) needs 62,246 synaptic events per song at 250 ms, not about 52,300. That is 19% more, because the neurons that fire carry more connections than the average neuron. The WTA pool, still missing from that figure, adds more in the plastic arms. The energy frontier will be computed again in a later step of the revision. The second is a check of the new songs. The four-pulse song reproduces the pilot run exactly (static connectome, seed 0, accuracy 0.51). At 250 ms it gives the LIF neurons of the input layer, inside the network, the same number of spikes for every class, between 1,693 and 1,709, so the spike count no longer names the song. These count the spikes of the input neurons, not the expected Poisson spikes that the stimulus check below reports.

---

## Experiment E3, step 1: checking the new songs (16 December 2026)

E3 asks whether the networks read the interval between pulses. Before any network ran, [`e3_stimulus_check.py`](e3_stimulus_check.py) checked the songs alone, on the 80 confirmatory seeds and with the same training and test songs the networks will hear. The five checks and their limits come from the preregistration.

The published songs show the problem that started E3. Their peak rate grows from 117 Hz at 25 ms to 288 Hz at 65 ms, averaged over the jittered songs of seeds 15 to 94 (115.8 and 285.3 Hz for the songs without jitter). Within the first 250 ms the classes also get different numbers of input spikes (from 1,195 to 1,321), because the mean rate is fixed over the whole 500 ms and not over the window the readout uses. A readout that sees only the total input count already scores 0.440. That is double chance, and a stronger cue than the 0.223 we published as the ceiling.

The songs with one pulse strength and full-length trains are worse. A fast song brings more pulses, and the total count alone names the class 98% of the time. We do not use them.

The two new tasks passed every check. In `interval4` (four pulses, read at 250 ms) the five classes get 904 to 908 expected Poisson input spikes and exactly the same peak rate. The slowest song ends at 221 ms. The readout on the 123 input neurons scores 0.203, and the total count 0.199, both at chance. In `interval_rand` (3 to 7 pulses, read at 500 ms) the figures are 1,260 to 1,265 spikes, an end at 416 ms, and 0.204 and 0.199. A readout that sees the input in 25 time bins still names every song, so the interval is there for a network that can use timing.

The check also turned up a detail of the encoder. `audio.envelope()` takes the Hilbert transform with the FFT, which treats each 500 ms sound as if it repeated. The onset of the first pulse therefore leaks into the last 4.5 ms or so of every sound, at up to 91% of the peak. It is the same in all classes, since every song starts with a pulse at time zero and the songs of one repetition share its jitter. It also lies outside the 250 ms window. We noted it as a deviation in the preregistration, because check 3 had to learn to ignore it. We found it on pilot seeds, before the confirmatory run.

![The songs of E3](../docs/figures/04-revision-interval-stimuli.png)

---

## Experiment E3, steps 2 to 4: the runs (16 December 2026)

The ten arms were calibrated first (see the [phase 03 log](../03-data-preparation/research-log.md)). Then [`revision_runner.py`](revision_runner.py) ran the experiment in four parts, all from committed code.

- **Main run.** Eight arms on `interval4`, seeds 15 to 94. 640 runs.
- **Tuning.** Four arms at 0.5, 0.75, 1, 1.5 and 2 times their gain, on seeds 100 to 109. 200 runs. `--select-best` then wrote the winning gain of each arm into the operating-point file.
- **Best gains.** Those four gains on seeds 15 to 94. 320 runs.
- **Random pulse count.** Four arms on `interval_rand`, seeds 15 to 94. 320 runs.

[`input_ceiling_runner.py`](input_ceiling_runner.py) then read the input layer alone at each of the 13 gains, on the same seeds. That took 1,040 more runs. The network runs needed about four and a half hours on nine processes, and the ceilings almost two hours on six. We stopped once for an hour to let the computer cool. The runners pick up where they left off, so the pause changed nothing.

The tuning held a surprise. The connectome with STDP + WTA did best at the lowest multiplier, 0.5, and its accuracy fell steadily as the gain rose, from 0.705 to 0.402. The configuration model with STDP + WTA peaked at 0.75 (0.736) and moved much less. So the gain that brings the connectome to 10 Hz, 30.0 nA, is far from its best. At that gain its input layer fires at 37.8 Hz, against 23.8 Hz in the configuration model. One likely reason is the weak connections that leave its input layer (see the revision entry above). They force a high gain, and the input then drives the learning rule too hard. Experiment E1 will test the weights directly.

Since the best gain sat at the edge of the grid, we added an exploratory run after the confirmatory one. `e3_tuning_low` tried the two STDP arms at 0.25 and 0.375 times their gain, and then the connectome alone at 0.1875 and 0.125, on the tuning seeds only (60 runs). The connectome kept improving down to 0.25 (0.763) and fell below it (0.709 at 0.1875, 0.653 at 0.125). The configuration model was already falling (0.534 at 0.375, 0.436 at 0.25). Following a rule we wrote down first, the connectome then ran at 0.25 on seeds 15 to 94 (`e3_low_check`, 80 runs). There it scored 0.696. That is no better than at 0.5, and still behind the configuration model. Both steps are recorded as deviations in the preregistration and do not enter the verdict.

The analysis is in phase 05, in [`02-revision-analysis.ipynb`](../05-evaluation/02-revision-analysis.ipynb) and Section 13 of its [results](../05-evaluation/results.md). In short, the connectome loses its lead. With the gains for 10 Hz the configuration model wins by about 0.21 on both sets of songs. With the best gain of each, the two are equivalent. Every network still scores well above its own input.

---

## Experiment E2: the runs (17 December 2026)

E2 goes back to the published songs. It asks how much the input layer tells on its own when it is read like the networks. Its rules were written into the preregistration before the runs, together with those of E1.

Two runs were needed. [`input_ceiling_runner.py`](input_ceiling_runner.py) read the input layer alone with the published songs, at the five gains of the six published arms, on seeds 0 to 94. That made 475 runs in 54 minutes. Then [`revision_runner.py`](revision_runner.py) ran the six published arms again, with the published code and gains, on the same seeds. These arms are also six of the twenty arms of E1, so they went into `outputs/revision/e1.jsonl`. That made 570 runs in 110 minutes on six processes. No run used uncommitted code.

The first thing we checked was that nothing had moved. Seeds 0 to 14 of the plastic arms and 0 to 4 of the static ones are the 60 published runs. Run again with the code of the revision, all 60 gave the same accuracy, the same spike counts and the same accuracy at every window. So the options that the revision added to `snnlib` leave the published task alone, as the hash check of [`check_backward_compat.py`](../06-deployment/check_backward_compat.py) had already suggested.

The ceiling came out between 0.350 and 0.453 at 250 ms, and the Erdős–Rényi graph with STDP did not beat its own. A single sum of the input spikes did even better than the readout of the 123 input neurons. The analysis is in Part 2 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb) and in Section 13.2 of the [phase 05 results](../05-evaluation/results.md#132-how-much-the-input-tells-on-its-own-e2).

---

## Experiment E1: the runs (17 December 2026)

E1 runs twenty arms on the published songs, five wirings in four modes. Six of them were already in `outputs/revision/e1.jsonl` from E2. The other fourteen made 1,330 runs on seeds 0 to 94. They took about four hours of running on four to six processes. We stopped three times to let the machine cool and lowered the number of processes each time. The runner skips the jobs already in its file, so every stop resumed where it left off.

Those stops left a small mark in the outputs. Before each restart we stored the partial file in a local commit, because the runner refuses to start from a modified file. We then folded those commits into one before pushing. So 771 runs record a commit, `d9f0044`, `e3642d6` or `78f3e96`, that is not on the branch. Each of those commits differed from `04d1481` only in `e1.jsonl`, and we checked that with `git diff`. So those runs used the code of `04d1481`. Since then every partial file gets a commit of its own.

The matched optimization ran the connectome and the configuration model, static and with STDP + WTA, at 0.25 to 2 times their gain for 10 Hz, on the tuning seeds 100 to 109. Three arms did best at 2, the top of the grid. By the rule of the preregistration we added 3 for those three, in [`revision_specs.py`](revision_specs.py), and committed it before running. The two static arms then did best at 3, so they got 4, the last point the rule allows. Neither improved at 4. In all, 330 tuning runs in about an hour. `--select-best` then picked 3 for both static arms, 0.75 for the connectome with STDP + WTA and 2 for the configuration model with STDP + WTA. The four winners made 320 runs on seeds 15 to 94, in 70 minutes.

The input-only ceiling had to follow every new gain. [`input_ceiling_runner.py`](input_ceiling_runner.py) takes them from the operating-point file, so we ran it twice. The first time covered the seven distinct gains of the nine new calibrations, 665 runs in about 90 minutes. Two of the nine share a gain with another arm. The second covered the four best gains, 380 runs. No run used uncommitted code.

The analysis is in Part 3 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb) and in Section 13.3 of the [phase 05 results](../05-evaluation/results.md#133-wiring-weights-wta-and-stdp-one-at-a-time-e1).

---

## Experiment E4: the runs (18 December 2026)

E4 gives each input neuron a random channel, drawn anew for each seed, and runs the connectome and the configuration model, static and with STDP + WTA. Its rules went into the preregistration first. Before the runs, `check_backward_compat.py` passed in full. The four calibrations converged between 9.94 and 10.35 Hz (see the [phase 03 log](../03-data-preparation/research-log.md)). The 320 runs on seeds 15 to 94 took about 70 minutes on four processes, with one pause to let the machine cool.

One detail of the ceiling runner. It takes its gains from the arms with the published mapping only, so it did not pick up the gains of E4 by itself. Three of the four were already there, 5.711 nA for the static configuration model and 15.062 nA for both arms with STDP + WTA. We ran the fourth, 7.581 nA for the static connectome, with `--gains`. The ceiling uses the published mapping, which is fine here. A random mapping only changes which input neuron gets which channel, and the readout of the input layer alone treats every neuron the same way.

No run used uncommitted code. The analysis is in Part 4 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb) and in Section 13.4 of the [phase 05 results](../05-evaluation/results.md#134-a-random-channel-mapping-e4).

---

## Experiment E5: the runs (18 December 2026)

E5 runs a random graph in which every neuron keeps one sign, static and with STDP + WTA, on the published songs. Its rules went into the preregistration first. The hash check of `check_backward_compat.py` passed, and both arms converged in the calibration ([phase 03 log](../03-data-preparation/research-log.md)). The 160 runs on seeds 15 to 94 took 34 minutes on four processes. The ceiling runner found one new gain, 2.282 nA for the static arm, and ran it on seeds 0 to 94 in 14 minutes. The gain of the arm with STDP, 10.075 nA, already had its ceiling, since the static connectome uses it too. No run used uncommitted code.

This closes the experiments of the revision. The analysis is in Part 5 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb) and in Section 13.5 of the [phase 05 results](../05-evaluation/results.md#135-a-random-graph-with-one-sign-per-neuron-e5).

---

## Corrections C1 and C3: the runs (21 December 2026)

Two of the corrections that the review asked for needed new runs. We wrote both into the preregistration before running them.

The first repeats the energy sweep of Section 11 with an exact count of the synaptic events. The extended output of `snnlib/evaluation.py` gained one field, the events of the circuit without the WTA pool, so the two parts can be told apart. No published field changed, and the hash check of `check_backward_compat.py` passed. [`energy_frontier_exact.py`](energy_frontier_exact.py) then ran the four arms, the three of the published sweep plus the configuration model with STDP + WTA, at five gains on seeds 0 to 2. That made 60 runs in about 15 minutes on four processes, all from committed code. As a check, the accuracies of the three published arms came out the same as in `energy_frontier.json`, to the last digit. The counts did not. With the WTA pool and the real out-degree of each neuron, the connectome with STDP + WTA spends about five times the events of the published estimate.

The second measures the structure of the controls over many realizations. [`control_structure_stats.py`](control_structure_stats.py) needs no simulation. It took half a minute for the 240 graphs of seeds 15 to 94.

The results are in Section 11 of [`results.md`](results.md), in Part 6 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb) and in Section 13.6 of the [phase 05 results](../05-evaluation/results.md#136-corrections-to-the-published-measures-c1-to-c5).

---

## Notes for the revision in the notebooks (21 December 2026)

The four notebooks of this phase still read as they did in October, and none of them said that the revision had changed some of their claims. We added dated notes, the same ones that [`results.md`](results.md) carries, without running anything again. The notebook of the encoding now says that a slow song also has stronger pulses, that inside 250 ms the classes get different numbers of input spikes, and that the ceiling measured like the networks is 0.350 to 0.453. The notebooks of the controls and of the static connectome note the weights that the controls redraw, the cause of the double gain, the significant gain of the configuration model on more seeds and the random mapping of E4. The notebook with STDP gained a note after its conclusions that says which of the four held. Where a sentence of the notebooks or of a printed line used a colon to introduce an explanation, we split it in two. The printed numbers are the ones the notebooks gave when they ran. One of them was off. The encoding notebook counts the pulses of each song by dividing 500 ms by the interval, which gives 14 and 7 pulses where the songs have 15 and 8, and a note there now says so.

The same pass corrected this log and `results.md` where they still stated published values as current, and it marked [`energy_frontier.py`](energy_frontier.py) as the published estimate that [`energy_frontier_exact.py`](energy_frontier_exact.py) replaces. The open questions below gained one, what the connectome reads better in the published songs.

---

## The second round of the review: one more run (27 December 2026)

The second round of the review asked for one new arm, the random graph with one sign per neuron with the WTA pool and without STDP. Its rules went into the preregistration first (section R2, commit a31e5d7, pushed before the run). The arm is `e5_wta` in [`revision_specs.py`](revision_specs.py). It runs at the gain of the STDP arm of Rd, 10.075 nA, like every other WTA-only arm, so it needed no calibration.

Before the run we checked that the new entry worked with one throwaway job on seed 999, which belongs to no set of seeds and enters no analysis. Then `06-deployment/check_backward_compat.py` passed. The 80 runs, seeds 15 to 94, took 13.8 minutes on four workers, 0.88 hours of computing in all. Every line records commit a31e5d7 and a clean tree. The analysis is in Part 7 of the [revision notebook](../05-evaluation/02-revision-analysis.ipynb). STDP adds nothing to that graph beyond the pool, so the gain we had reported for it came from the pool.

The texts of this phase, its scripts and the docstrings of `snnlib/` now call the revision by its month, December 2026, instead of 2027. No code changed. The [results](results.md) gained notes where the second round changed a reading, on the ceiling, on the pool and on the spike counts. The notes of the four notebooks give the stricter ceiling too.

---

## Where the phase stands

```
04-modeling/
  01-audio-encoding.ipynb        auditory encoding, with its checks
  02-control-networks.ipynb      Erdős–Rényi and configuration-model controls
  03-connectome-static.ipynb     connectome with fixed weights
  04-connectome-stdp.ipynb       connectome with plasticity and the factorial comparison
  run_experiments.py             factorial design and comparison of mappings
  extra_seeds.py                 ten more seeds for the three plastic arms
  control_stdp.py                variants of the plasticity rule
  threshold_sweep.py             robustness to the contact threshold
  plot_threshold_validation.py   figure of the threshold validation
  energy_frontier.py             energy-accuracy frontier of the SNN
  baseline_ann.py                energy-accuracy frontier of conventional networks
  revision_specs.py              arms of the December 2026 revision, written as data
  revision_runner.py             runs them in parallel and resumes if stopped
  input_ceiling_runner.py        input-only ceiling, read like the networks
  e3_stimulus_check.py           checks the songs of E3 before any network runs
  energy_frontier_exact.py       the energy sweep again, with every synaptic event counted
  control_structure_stats.py     structure of the controls over 80 realizations
  results.md                     findings of the phase
  research-log.md                this document
  outputs/                       every result, in JSON
  outputs/revision/              runs of the December 2026 revision, one JSON line per run
```

---

## Open questions

- **The operating point is matched before learning**, not after.
- **The readout is linear.** A non-linear decoder could extract structure that logistic regression misses, and not necessarily to the same degree in every topology.
- **Five intervals, one carrier.** The result should be checked with other carriers and with recorded natural songs.
- **No synaptic delays.** In a temporal task, delays proportional to anatomical distance would give the spatial structure of the connectome an extra dynamic consequence.
- **What does the connectome read better in the published songs?** Most likely how much input arrives, since the lead is gone when only the interval differs. No experiment has tested that directly.
- **Why does the connectome need so little gain in E3?** With STDP it does best at a quarter to a half of the gain that brings it to 10 Hz. The real weights on the real wiring are one candidate, since neither the wiring nor the weights alone ask for the high gain that brings it to 10 Hz. E1 shows the same pattern on the published songs. There the connectome with STDP does best at 0.75 times its gain, and the configuration model at twice its own. E1 did not tune the connectome with shuffled weights, so the question stays open.

---

## References

- Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A., Eckstein, N., Funke, J., Dickson, B. J., & Murthy, M. (2022). Neural network organization for courtship-song feature detection in *Drosophila*. *Current Biology, 32*(15), 3317–3333.e7. https://doi.org/10.1016/j.cub.2022.06.019
- Bennet-Clark, H. C., & Ewing, A. W. (1969). Pulse interval as a critical parameter in the courtship song of *Drosophila melanogaster*. *Animal Behaviour, 17*(4), 755–759. https://doi.org/10.1016/S0003-3472(69)80023-0
- Dorkenwald, S., Matsliah, A., Sterling, A. R., Schlegel, P., Yu, S.-c., McKellar, C. E., Lin, A., Costa, M., Eichler, K., Yin, Y., Silversmith, W., Schneider-Mizell, C., Jordan, C. S., Brittain, D., Halageri, A., Kuehner, K., Ogedengbe, O., Morey, R., Gager, J., . . . The FlyWire Consortium. (2024). Neuronal wiring diagram of an adult brain. *Nature, 634*(8032), 124–138. https://doi.org/10.1038/s41586-024-07558-y
- Patterson, R. D., Robinson, K., Holdsworth, J., McKeown, D., Zhang, C., & Allerhand, M. (1992). Complex sounds and auditory images. In Y. Cazals, L. Demany, & K. Horner (Eds.), *Auditory physiology and perception* (pp. 429–446). Pergamon. https://doi.org/10.1016/B978-0-08-041847-6.50054-X
- Sachs, M. B., & Abbas, P. J. (1974). Rate versus level functions for auditory-nerve fibers in cats: Tone-burst stimuli. *The Journal of the Acoustical Society of America, 56*(6), 1835–1847. https://doi.org/10.1121/1.1903521
- Slaney, M. (1993). *An efficient implementation of the Patterson–Holdsworth auditory filter bank* (Apple Computer Technical Report No. 35). Apple Computer. https://engineering.purdue.edu/~malcolm/apple/tr35/PattersonsEar.pdf
- Smith, Z. M., Delgutte, B., & Oxenham, A. J. (2002). Chimaeric sounds reveal dichotomies in auditory perception. *Nature, 416*(6876), 87–90. https://doi.org/10.1038/416087a
- Zhou, C., Franconville, R., Vaughan, A. G., Robinett, C. C., Jayaraman, V., & Baker, B. S. (2015). Central neural circuitry mediating courtship song perception in male *Drosophila*. *eLife, 4*, Article e08477. https://doi.org/10.7554/eLife.08477
