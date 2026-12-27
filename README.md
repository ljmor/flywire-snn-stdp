# A spiking neural network wired like the auditory circuit of *Drosophila*

**Connectome topology and spike-timing-dependent plasticity on the FlyWire Johnston's organ subgraph**

[![DOI](https://zenodo.org/badge/1308220337.svg)](https://doi.org/10.5281/zenodo.24357468)

We copied the hearing circuit of the fruit fly into a simulated network, neuron by neuron and connection by connection. Then we asked whether that wiring helps a network that learns with a local rule. On the fly's courtship songs it does. With spike-timing-dependent plasticity, the fly's wiring names five song rhythms with an accuracy of 0.882. A random network that keeps the number of connections of every neuron reaches 0.801 with the same rule, and the fly's wiring needs 26% fewer spikes per correct answer.

Each biological feature we gave a random network made the same learning network more accurate. A plain random graph, whose neurons send excitatory and inhibitory connections at once, reaches 0.449. Giving each neuron a single sign, as in real neurons, lifts it to 0.587, through the inhibitory pool and not through the learning rule. Copying the number of connections of each neuron takes it to 0.801, and the real wiring adds the last 0.081. STDP itself only helps the networks that keep those numbers. The spikes spent per correct answer fall at every step, from 29,643 to 7,443.

The lead has limits, and we went looking for them. In the published songs a slow song also has stronger clicks. When every click has the same strength and only the interval tells the songs apart, the fly's wiring no longer beats the control. At the gains fixed beforehand the control wins, and at the best gain of each network the two are level. So its advantage most likely lies in reading how much input arrives, not the rhythm itself. And on this small task a conventional classifier is still far cheaper in energy.

These claims rest on 80 seeds that we fixed, with every test and decision rule, before running them ([preregistration](05-evaluation/preregistration.md)). Seeds 15 to 44 had been run once before, by a version of the model written for the review, and the claims keep their sign without them. The first version of this repository, v1.0.0, reported 60 runs on 15 seeds. Those runs come out the same today, number for number, but some of their readings changed. [The first version and what changed](#the-first-version-and-what-changed) says which.

This repository holds the whole study. Every stored result sits next to the notebook that prints it. A single pipeline rebuilds everything from the raw data, and a web demo lets you hear the songs the networks heard.

---

## The question

A **spiking neural network** (SNN) is a network whose neurons communicate through **spikes**, brief electrical events like those of real neurons. A **connectome** is a map of the neurons of a brain and of the connections between them. FlyWire has reconstructed one for the whole brain of an adult fruit fly, *Drosophila melanogaster*, from electron-microscopy images (Dorkenwald et al., 2024; Schlegel et al., 2024). We take from it the circuit of **Johnston's organ** (JO), the fly's ear, an organ in the antenna that picks up sound. We keep the auditory JO neurons and the neurons they send connections to, and only the connections made of at least five synaptic contacts, the single points where one neuron passes a signal to another. In FlyWire release v783 that leaves a circuit of 1,239 neurons and 20,059 connections.

The network learns with **spike-timing-dependent plasticity** (STDP). The rule strengthens a connection when the sending neuron fires just before the receiving one, and weakens it when the order is reversed (Song et al., 2000). It is a local rule. Each connection changes with the activity of the two neurons it joins and nothing else, with no error signal sent back from the output.

So the question is this.

> Does a spiking network wired like the fly's auditory circuit, and trained with STDP, classify sounds better and with fewer spikes than networks of the same size with artificial wiring?

**Yes on the songs we tested, with limits we measured.** The fly's wiring with STDP is the most accurate network we built, and among the networks that learn it spends the fewest spikes per correct answer. Its lead over the control that keeps the degree of every neuron is moderate, 0.081. In the networks that learn it comes from where the connections go, not from their weights, the input gain or the way the sound channels reach the input neurons. When only the interval between the clicks tells the songs apart, it reverses at the gains fixed beforehand and disappears at the best gain of each network. And STDP is not special to the real wiring. Measured against the inhibitory pool alone, it adds almost as much to the control that keeps the degrees (0.253) as to the real wiring (0.298). It adds nothing to the two random graphs that do not keep them.

The background, the objectives and the scope of the project are in [`01-problem-understanding/`](01-problem-understanding/README.md).

### The experiment in brief

**The task.** A male fly courts a female with a pulse song, a train of brief clicks made by vibrating one wing. The time between clicks is the **inter-pulse interval** (IPI). It is one of the main cues the female uses to recognize her own species, about 34 ms in *D. melanogaster* and about 48 ms in its sister species *D. simulans* (Bennet-Clark & Ewing, 1969; Kyriacou & Hall, 1980). Our networks hear synthetic songs with intervals of 25, 35, 45, 55 or 65 ms and have to say which one is playing. Every song has the same mean input rate, so a slow song has fewer clicks and each click is stronger. A second set of songs, added in the revision, removes that cue. All its clicks have the same strength and each song has four of them, so only their spacing differs. In the fly, selectivity for the interval appears downstream of the circuit we model (Baker et al., 2022; Zhou et al., 2015). The task is therefore a proxy that we impose on this circuit, not a function known to happen there.

**From sound to spikes.** An artificial ear splits each song into 32 frequency bands between 80 and 380 Hz. It uses a gammatone filterbank, a widely used model of auditory filters (Patterson et al., 1992). Each band drives three or four of the 123 JO neurons that send connections into the circuit, and those 123 neurons form the input layer.

**The network.** Its neurons are **leaky integrate-and-fire** (LIF) neurons. Each one adds up its input current, slowly loses it, and fires when its voltage crosses a threshold. A connection is excitatory, inhibitory or modulatory depending on the neurotransmitter, the chemical messenger that FlyWire predicts for the sending neuron (Eckstein et al., 2024). Each connection has a weight, set from its number of synaptic contacts, and during training STDP changes the weights. **Winner-take-all** (WTA) inhibition, a pool of 50 inhibitory neurons, holds the network back when too many neurons fire, so that a few of them specialize. Everything runs in the Brian2 simulator (Stimberg et al., 2019).

**The readout.** After training, the weights are frozen. A **linear readout**, a logistic regression (Pedregosa et al., 2011), names the song from how many spikes each of the other 1,116 neurons fired in 250 ms. The readout is trained with the names of the songs. The network never sees them.

**The controls.** Random networks of the same size serve as controls. They keep the neurons, the input layer and the number of connections of each sign. An **Erdős–Rényi** graph places those connections at random (Erdős & Rényi, 1959), so almost every neuron ends up sending excitatory and inhibitory connections at once. A real neuron releases the same transmitter at all of its synapses, so it sends a single sign, a rule known as Dale's principle (Eccles, 1976). A second random graph keeps that rule. A **configuration model** also keeps how many connections enter and leave each neuron, its degree (Molloy & Reed, 1995; Newman et al., 2001). The controls draw every weight at random from the weights of its sign. Two more networks tell the wiring apart from the weights. One is the connectome with its weights drawn that way, and the other is the configuration model with the real weights of each sending neuron.

**The design.** Each wiring runs without plasticity (static), with the WTA pool alone and with STDP + WTA. Before learning, every network is tuned to the same **operating point**, a mean firing rate of 10 Hz. A **seed** is the number that fixes the random draws, so that a run can be repeated exactly. Seeds 0 to 14 hold the published runs. Seeds 15 to 94 test the claims, under rules we wrote down before the runs, and the results below come from them.

**Reading the numbers.** Accuracy is the fraction of unseen test songs that the readout names correctly. With five classes, guessing gets 0.200 right, the **chance level**. The same readout applied to the input layer alone, with no network in between, gives the **input-only ceiling**. We measure it the way the networks are read, through the LIF input neurons, over 250 ms and at the gain of each network. The readout of the 123 input neurons gives 0.350 to 0.453, and a single feature, the total spike count of the input layer, gives more. Since the second round of the review the ceiling is the better of the two, 0.442 to 0.553 for the published networks. Two networks are compared seed by seed with a two-sided paired t-test. We give the mean difference with its 95% confidence interval (CI), and **dz**, the mean difference divided by the standard deviation of the differences (Cohen, 1988/2013). Within each experiment the p-values are corrected with Holm's method (Holm, 1979). To call two networks equivalent we require the 90% CI of their difference to lie within ±0.05, five test songs in 100, which is the two one-sided tests procedure (TOST; Schuirmann, 1987).

---

## Key results

Five-class accuracy with a 250 ms window, mean over seeds 15 to 94, with the published songs unless said otherwise. Chance is 0.200 and the input-only ceiling 0.442 to 0.553, depending on the gain of each network.

### Each biological feature makes the learning network more accurate

| Wiring | What it keeps from the fly | Static | WTA only | STDP + WTA | Spikes per correct answer, STDP + WTA |
|---|---|---|---|---|---|
| Erdős–Rényi | the number of connections of each sign | 0.426 | 0.474 | 0.449 | 29,643 |
| Random, one sign per neuron | also the sign of each neuron | 0.485 | 0.606 | 0.587 | 19,832 |
| Configuration model | also the degree of each neuron | 0.576 | 0.548 | 0.801 | 10,066 |
| **Connectome** | the real wiring | 0.548 | 0.584 | **0.882** | **7,443** |

The spikes are those of the 1,239 neurons of the circuit and of the 50 neurons of the WTA pool during the test.

With STDP + WTA every step up the table is significant. One sign per neuron adds 0.139 to the random graph (p = 4 × 10⁻¹¹), the degrees add another 0.214 (p = 1 × 10⁻¹⁸) and the real wiring the last 0.081 (p = 6 × 10⁻⁸), each after Holm's correction. STDP itself does not follow the whole ladder. Against the WTA pool alone it takes 0.025 from the Erdős–Rényi graph (p = 0.026). It adds nothing to the random graph with one sign per neuron (−0.018, equivalent within ±0.05). It adds 0.253 to the configuration model and 0.298 to the connectome. The second step of the table comes from the pool, which alone lifts the graph with one sign per neuron by 0.121. Against its static arm that graph gains 0.103 with STDP + WTA, the number we reported before its WTA-only arm ran.

One caution comes with the second row, and we stated it before the runs. When every neuron keeps its sign, the input neurons send about 1,800 excitatory connections instead of 960, so that graph also spreads the input wider. Its gain over the Erdős–Rényi graph mixes the two effects.

![What STDP adds over the WTA pool alone](docs/figures/05-revision-stdp-over-wta.png)

### The lead of the real wiring is in where the connections go

With STDP + WTA the connectome beats the configuration model by 0.081 (95% CI from +0.055 to +0.107, dz = 0.70, 63 of 80 seeds). We then changed one thing at a time.

| Change | Connectome − configuration model, STDP + WTA |
|---|---|
| none | +0.081 [+0.055, +0.107] |
| the connectome gets the weights drawn like the controls | +0.077 [+0.055, +0.099] |
| the configuration model gets the real weights of each sending neuron | +0.067 [+0.050, +0.084] |
| each network at its best input gain, chosen on separate seeds | +0.050 [+0.031, +0.068] |
| a random channel mapping, drawn for each seed | +0.073 [+0.054, +0.093] |

The connectome with its weights shuffled scores the same as the connectome (+0.004, equivalent by TOST), and the real weights do not help the configuration model. So the weights do not explain the lead, nor does the operating point, nor the mapping of sound channels to input neurons. The lead is in the wiring itself. Without learning the picture differs. The real weights then cost the connectome 0.061 and the configuration wiring 0.053, and STDP erases both gaps. Two recent preprints, not yet peer reviewed, warn that such leads can vanish against controls that keep the degrees (Dhiman, 2026) or that are tuned as carefully as the real wiring (Liu, 2026). Here the lead survives both, on the published songs.

![Wiring and weights, two by two](docs/figures/05-revision-weights-2x2.png)

### STDP needs the degrees

Against an arm with the WTA pool and no learning, STDP adds 0.298 to the connectome and 0.253 to the configuration model, both with p < 10⁻³⁴. On the two random graphs it adds nothing or takes a little away. It adds 0.045 more to the connectome than to the configuration model. That is below the 0.05 we had fixed before calling the wiring a substrate of learning, although on seeds 45 to 94 alone it comes out at 0.054. Measured against the static arms, STDP + WTA adds 0.109 more to the connectome with the published channel mapping, and nothing more with a random one (−0.024, p = 0.098). So the rule needs a wiring that keeps the degrees of a real circuit, and one sign per neuron helps through the inhibitory pool. It does not need the exact wiring of the fly.

### Without learning, the result depends on the channel mapping

Without plasticity the connectome trails the configuration model by 0.028 with the published mapping, which puts the low-frequency JO-B neurons on the low channels and the JO-A neurons on the high ones. With a random mapping it leads by 0.097 (p = 2 × 10⁻¹⁴). A plausible reading is that the published mapping sends the song, which has a single carrier, to neighbors that share many targets, and only the static connectome suffers from it.

![The channel mapping](docs/figures/05-revision-channel-mapping.png)

### Fewer spikes per correct answer

We count all the spikes that the 1,239 neurons of the circuit and the 50 neurons of the WTA pool fire during the test. Then we divide by the number of correct answers. On neuromorphic chips such as Loihi, hardware built to run spiking networks, energy is spent only when spikes occur (Davies et al., 2018; Schuman et al., 2022), so this count measures the activity a network needs. With STDP + WTA the connectome needs 7,443. That is 26% fewer than the configuration model (10,066, p = 1 × 10⁻¹¹, fewer in 78 of 80 seeds). It is also 17% fewer than the configuration model with the real weights (8,948, p = 1 × 10⁻⁹). Its advantage in spikes holds with a random mapping (15% fewer) and at the best gain of each network (36% fewer). Without the pool the counts are 6,314 and 8,523, the same 26%.

### Where the lead stops

With the interval-only songs the connectome no longer beats the configuration model. At the gains for 10 Hz it trails by 0.207, and there STDP adds only 0.051 to it over its pool alone, against 0.341 to the configuration model. At the best gain of each network the two are equivalent (0.706 against 0.725, 90% CI within ±0.05). With 3 to 7 clicks per song, read over 500 ms, it trails by 0.217. The networks do read the interval, since every arm scores far above its input, which stays at chance. STDP still helps both the connectome (+0.246) and the configuration model (+0.231) at their best gains, and still gives nothing to the Erdős–Rényi graph. The connectome keeps one edge there too, fewer spikes per correct answer (8,462 against 12,468 at the best gains).

![Songs that differ only in the interval](docs/figures/05-revision-interval-only.png)

So the real wiring does not read the rhythm better. In the published songs the class also shows in how much input arrives, because the input neurons fire 9 to 13% less for the slowest song, and that is most likely what the connectome reads better. In the interval-only songs it leads only in the windows shorter than the song, where the number of clicks heard so far still names the class (an exploratory analysis).

### How much the input tells on its own

The same readout applied to the 123 input neurons, read like the networks, names 0.350 to 0.453 of the songs at 250 ms, depending on the gain. The total spike count of the input layer names more, and the better of the two readouts names 0.442 to 0.553. Against that stricter ceiling, four of the six networks of the first version beat their own input. They are the connectome and the configuration model, with and without learning. The two Erdős–Rényi networks do not. In the shortest window, 25 ms, the input alone beats every network, because the first click of a slow song is already stronger.

![Each network against the stricter ceiling of its own input](docs/figures/05-revision-ceiling-strict.png)

### Speed, and the two species

The connectome with plasticity reaches 0.882 after hearing 250 ms of song, and twice that time adds little (0.890 at 500 ms). The pair of songs at 35 and 55 ms has a meaning of its own. The first interval is typical of *D. melanogaster*, and the second falls in the range reported for *D. simulans* (Deutsch et al., 2019). When the readout only has to tell these two apart, the connectome with plasticity gets 0.999 of them right, against a two-class chance level of 0.500. The configuration model gets 0.994.

---

## The first version and what changed

Version 1.0.0 of this repository and the thesis behind it reported 60 runs on seeds 0 to 14. They still come out the same, number for number.

| Wiring | Static (5 seeds) | STDP + WTA (15 seeds) |
|---|---|---|
| Connectome | 0.566 ± 0.082 | 0.875 ± 0.039 |
| Configuration model | 0.604 ± 0.050 | 0.768 ± 0.148 |
| Erdős–Rényi | 0.444 ± 0.057 | 0.443 ± 0.080 |

A co-author then reviewed the manuscript the way a referee would. We fixed the rules of every new experiment in the [preregistration](05-evaluation/preregistration.md) before running it, on 80 seeds that the first version had not used. Seeds 15 to 44 had been run once before, by the version of the model that the reviewer wrote in C. So a second round of the review checked every test without them. Some readings of the first version held and some did not.

- **Held.** The connectome with STDP beats the configuration model with STDP, by 0.107 in the first version and by 0.081 on the new seeds. The order of the networks and the result on the pair of species are the same.
- **Changed.** "Plasticity pays off significantly only on the biological wiring" does not hold. With five static seeds the gain of the configuration model looked unclear, and with 80 it is 0.226. Part of the extra gain of the connectome came from the WTA pool, which the static arms did not have, and part from the channel mapping.
- **Changed.** "Without learning the wiring gives no advantage" holds for the published mapping only.
- **Changed.** The input-only ceiling of 0.223 read the input spikes over 500 ms, before any neuron. Read the way the networks are read it is 0.350 to 0.453, and 0.442 to 0.553 with the better of two readouts.
- **Changed.** The first version compared spikes per correct answer with the Erdős–Rényi graph, which needs four times as many. The fair comparison is with the configuration model, and against it the connectome needs 26% fewer.
- **Changed.** The energy estimate left out the WTA pool and used the mean number of connections per neuron. Counted exactly, the gap with a conventional classifier grows from 461 to 2,384 times.
- **Changed.** The first version said that the controls changed only the wiring. They also give out the weights at random, and the two networks added in the revision show that the weights do not explain the lead.
- **New.** The lead of the connectome is gone when only the interval tells the songs apart.
- **Second round.** The gain of the random graph with one sign per neuron comes from the WTA pool, not from STDP, and the spike counts now include the pool.

Every published number keeps its place in the phase reports, with a note where a reading changed. The revision has its own sections, Section 13 of the [phase 05 results](05-evaluation/results.md#13-the-december-2026-revision), and its own notebook. Part 6 of that notebook corrects the published measures, and Part 7 holds the second round of the review.

---

## What this work does not claim

**No energy advantage over conventional networks.** The usual case for spiking networks is energy. On neuromorphic hardware they promise to compute with much less of it than conventional networks, whose units pass continuous values instead of spikes (Roy et al., 2019; Schuman et al., 2022). We tested that promise on this task, and it does not hold. A linear classifier on the input spikes, split into 10 time windows so that it sees when they occur, reaches 0.960 with 6,150 multiply-accumulate operations, the basic arithmetic step of a conventional network. Costed with published energies per operation (Davies et al., 2018; Horowitz, 2014), the spiking network needs about 2,384 times more energy to reach 0.880, once every synaptic event is counted, the WTA pool included. Neither the wiring nor the learning rule is to blame. The problem is scale, because a circuit of 1,239 neurons is far too large for a five-class task. The energy argument for spiking networks remains a motivation taken from the literature, and this work does not support it. The full analysis is in [Comparison with conventional networks](04-modeling/results.md#11-comparison-with-conventional-networks).

**No better reading of rhythm.** The connectome does not tell the interval apart better than the configuration model once the strength of the clicks gives nothing away.

**Other limits.** The task is a proxy, as explained above. There is one connectome, so the seeds repeat the noise, the songs and the draws of the controls, not the circuit. The operating point is matched before learning, and afterwards the arms with plasticity fire between 18 and 34 Hz on average, so accuracy should be read together with the spike counts. After learning, about 66 of the 1,116 readout neurons of the connectome respond to a song, at about 278 Hz each, so its code is sparse across neurons but not in time. The readout is linear, and a non-linear decoder might read each wiring differently. The songs are synthetic, with five intervals and a single carrier frequency, and the model has no synaptic delays.

Where this could lead, from the song of a fly to low-power sensors, is discussed in [Next steps](05-evaluation/results.md#next-steps-from-the-fly-to-low-power-devices). Nothing in that section is a result of this repository.

---

## The experiments of the revision

| Experiment | Question | Answer |
|---|---|---|
| E3 | Does the connectome keep its lead when only the interval differs? | No. At the best input gain of each wiring the connectome and the configuration model are equivalent, and at the gains for 10 Hz the configuration model wins. The connectome still needs fewer spikes per correct answer |
| E2 | How much does the input tell on its own, read the way the networks are read? | 0.350 to 0.453 at 250 ms, not 0.223. Five of the six published networks beat their own input, and four of them beat the stricter ceiling of the second round. At 25 ms the input alone beats every network |
| E1 | What do the wiring, the weights, the WTA pool and STDP each add, on the published songs? | The lead replicates at +0.081 and comes from the wiring, not from the weights. STDP helps the configuration model too, and the connectome only 0.045 more. Without learning the real wiring gives nothing with the published mapping. At the best gain of each wiring the lead is +0.050 |
| E4 | Does the comparison depend on which input neuron hears which sound channel? | The lead with STDP does not (+0.073). Without learning the connectome now leads too (+0.097), and STDP + WTA helps both wirings equally |
| E5 | Why does the Erdős–Rényi graph not learn? | Both of its differences count. With one sign per neuron it gains 0.139 with STDP + WTA, although part of that may come from the wider reach of its input layer. Keeping the degrees adds another 0.214 |
| Second round | What did the review still ask for? | Rd with the WTA pool alone. STDP adds nothing to it (H5.4), so its gain came from the pool. Against a stricter ceiling four of the six published networks beat their input. On seeds 45 to 94 alone every conclusion keeps its sign. With the spikes of the pool counted the connectome still needs 26% fewer |
| C1 to C5 | Corrections to published measures | Exact energy with the WTA pool, the rate of each population, the structure of the controls over 80 realizations, every test on the same seeds and spikes per correct answer against the configuration models |

One set of scripts runs every experiment of the revision. [`04-modeling/revision_specs.py`](04-modeling/revision_specs.py) lists every arm as data, [`revision_runner.py`](04-modeling/revision_runner.py) runs them and [`input_ceiling_runner.py`](04-modeling/input_ceiling_runner.py) measures the input-only ceilings. The runs go to [`04-modeling/outputs/revision/`](04-modeling/outputs/revision/), one JSON line per run, each with the commit of the code that made it. One notebook, [`05-evaluation/02-revision-analysis.ipynb`](05-evaluation/02-revision-analysis.ipynb), analyses them. It has a part for each experiment, one for the corrections and a last one for the second round of the review. The results are in [Section 13 of the phase 05 results](05-evaluation/results.md#13-the-december-2026-revision). The published scripts, notebooks and outputs stay as they were.

---

## How the study is organized

The folders follow the six phases of CRISP-DM, the Cross-Industry Standard Process for Data Mining (Chapman et al., 2000). The table also gives the matching step of the process of knowledge discovery in databases (KDD) described by Fayyad et al. (1996).

| Folder | CRISP-DM phase | KDD step | What happens there |
|---|---|---|---|
| [`01-problem-understanding/`](01-problem-understanding/README.md) | business understanding, here the research problem | understanding the domain and the goal | the question, the objectives and the scope |
| [`02-data-understanding/`](02-data-understanding/results.md) | data understanding | selection | extracting the JO subgraph from FlyWire and describing it |
| [`03-data-preparation/`](03-data-preparation/results.md) | data preparation | preprocessing and transformation | turning the graph into a spiking network and calibrating it |
| [`04-modeling/`](04-modeling/results.md) | modeling | data mining | running the experiments and storing their outputs |
| [`05-evaluation/`](05-evaluation/results.md) | evaluation | interpretation and evaluation | comparing the networks with statistics, and the preregistered revision |
| [`06-deployment/`](06-deployment/README.md) | deployment | using the discovered knowledge | the pipeline, the checks, the reproduction guide and the web demo |

Phases 02 to 05 each have two documents. `results.md` is the report of the phase. It gives the numbers and the figures, says what they mean and lists the limitations. `research-log.md` is the history of the phase, where it started and what we corrected along the way, and why. Each report can be read on its own. The numbers it quotes come from its notebook or from the scripts of its phase, and a few from a simple calculation on the stored outputs.

Only the scripts simulate. They store their results as JSON and CSV files in the `outputs/` folder of their phase, and the notebooks read those files and draw the figures. The one exception is the calibration notebook, which runs its own parameter sweeps.

---

## Repository layout

```
flywire-snn-stdp/
├── README.md                     this file
├── LICENSE                       MIT license of the code
├── CITATION.cff                  citation metadata
├── requirements.txt              Python packages, minimum versions
├── requirements-lock.txt         Python packages, the exact versions behind our numbers
├── data/                         FlyWire v783 files and the JO subgraph (see data/README.md)
│   ├── raw/                      the three FlyWire files (the large one is downloaded by hand)
│   ├── processed/                the JO subgraph that every phase uses
│   └── interim/                  subgraphs of the contact-threshold sweep, rebuilt on demand
├── snnlib/                       library shared by all phases
│   ├── extraction.py             FlyWire files -> JO subgraph
│   ├── graph.py                  loads the subgraph and builds the control networks
│   ├── audio.py                  courtship songs -> spike trains
│   ├── network.py                LIF network with STDP and WTA in Brian2
│   ├── calibration.py            matches the operating point
│   ├── evaluation.py             training, readout, input-only ceiling and metrics
│   └── stats.py                  paired tests, equivalence tests, Holm's correction and mixed models
├── 01-problem-understanding/     README.md
├── 02-data-understanding/        exploratory notebook, results.md, research-log.md
├── 03-data-preparation/          calibrate.py, calibrate_revision.py, calibration notebook, outputs/, results.md, research-log.md
├── 04-modeling/                  experiment scripts, revision runners, four notebooks, outputs/, results.md, research-log.md
├── 05-evaluation/                two notebooks (published evaluation, December 2026 revision), preregistration.md, results.md, research-log.md
├── 06-deployment/                pipeline.py, verify_outputs.py, the revision checks, README.md (reproduction guide)
│   └── demo/                     interactive web page (React, Three.js, Vite)
└── docs/figures/                 the 40 figures, prefixed with the phase that draws them
```

---

## Quick start

You need Python 3.12 or later (we used 3.14.6) and a C++ compiler, because Brian2 compiles the model before it simulates (on macOS, `xcode-select --install`). The web demo also needs Node.js 18 or later. We ran everything on macOS.

```bash
git clone https://github.com/ljmor/flywire-snn-stdp.git
cd flywire-snn-stdp
python3.14 -m venv env                   # Python 3.12 or later
source env/bin/activate
pip install -r requirements-lock.txt     # the exact versions behind our numbers
```

The two small FlyWire files are already in `data/raw/`. The connection table (212.1 MB) is above the 100 MB per-file limit of GitHub, so you have to download it from Codex, the FlyWire data portal, into the same folder. [`data/README.md`](data/README.md) explains how. Then run these commands from the root of the repository.

```bash
python 06-deployment/pipeline.py             # stages 0 to 6, from the raw files to the figures and the checks
python 06-deployment/pipeline.py --quick     # skips the extra seeds and the robustness and energy scripts
python 06-deployment/pipeline.py --stages 7  # the experiments of the revision, on a clean checkout
python 06-deployment/verify_outputs.py       # checks the outputs
```

On our machine, an Apple M4, the published part of the pipeline took 136.5 min and quick mode 46.0 min. The experiments of the revision add about 117 hours of computing on one core, which took a few days on four to nine workers. Every result is already stored in the repository, so you can read the notebooks, or run them again, without running the experiment scripts. Even without the connection table, `python 06-deployment/pipeline.py --stages 3 4 5 6 --quick` re-runs the calibration, the main experiment and the notebooks of phases 03 to 05.

In the web demo a courtship song plays and three networks listen to it at the same time. It runs locally with two commands.

```bash
cd 06-deployment/demo
npm ci              # installs the exact versions of package-lock.json
npm run dev         # local server at http://localhost:5173
```

The [reproduction guide](06-deployment/README.md) covers every stage, its run time, quick mode, the revision, the checks and the troubleshooting. The [demo README](06-deployment/demo/README.md) describes the page.

---

## Where to find each result

| Question | Where |
|---|---|
| Why this question, and why the ear of a fly? | [`01-problem-understanding/README.md`](01-problem-understanding/README.md) |
| Where does the circuit come from, and why these 1,239 neurons? | [Phase 02 results](02-data-understanding/results.md) |
| How were the parameters of the network chosen? | [Phase 03 results](03-data-preparation/results.md) |
| How does a song become spikes? | [Audio-encoding notebook](04-modeling/01-audio-encoding.ipynb) |
| What did each experiment give? | [Phase 04 results](04-modeling/results.md) |
| Which wiring wins, and by how much? | [Phase 05 results](05-evaluation/results.md), Section 13 for the confirmatory runs |
| Which rules were fixed before the new runs? | [Preregistration](05-evaluation/preregistration.md) |
| Is it more energy-efficient than a conventional network? | [Comparison with conventional networks](04-modeling/results.md#11-comparison-with-conventional-networks). It is not, and the section explains why. |
| How did the project reach its current form? | the `research-log.md` of each phase, from [phase 02](02-data-understanding/research-log.md) to [phase 05](05-evaluation/research-log.md) |
| What changed in the revision of December 2026? | [The first version and what changed](#the-first-version-and-what-changed), and [Section 13 of the phase 05 results](05-evaluation/results.md#13-the-december-2026-revision) |
| What could come next? | [Next steps](05-evaluation/results.md#next-steps-from-the-fly-to-low-power-devices) |
| How do I reproduce it all? | [Reproduction guide](06-deployment/README.md) |
| Can I see and hear it? | [Demo README](06-deployment/demo/README.md) |

---

## Data: FlyWire license and attribution

The connectome data come from FlyWire public release v783, downloaded from Codex (Matsliah et al., 2023) between August 25 and 28, 2026. FlyWire public-release data are licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (FlyWire, n.d.), which allows sharing them, with attribution, for non-commercial purposes. The two small files in `data/raw/` are unmodified copies. Everything we derived from them, starting with the JO subgraph in `data/processed/`, stays under the same license. The full notice, with the download date of each file, is in [`data/README.md`](data/README.md).

FlyWire was created at Princeton University with support from the US BRAIN Initiative (grants MH117815, MH129268 and U24 NS126935 to Murthy and Seung). FlyWire asks every user to cite Dorkenwald et al. (2024) and Schlegel et al. (2024), and each part of the data has its own references. For the files we use, these are Zheng et al. (2018) for the electron-microscopy volume, Buhmann et al. (2021) and Heinrich et al. (2018) for the synapses, Eckstein et al. (2024) for the neurotransmitters, Matsliah et al. (2024) and Deutsch et al. (2025) for the cell types, and Matsliah et al. (2023) for Codex.

---

## License

The code of this repository is released under the [MIT License](LICENSE). That covers `snnlib/`, the scripts, the code of the notebooks and the web demo.

The MIT License does not cover the data. The FlyWire files in `data/raw/` and everything derived from the connectome are distributed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/), the license of FlyWire public-release data. That includes the subgraphs in `data/processed/` and `data/interim/`, the experiment outputs in `03-data-preparation/outputs/` and `04-modeling/outputs/`, the figures in `docs/figures/` and the data files of the demo in `06-deployment/demo/public/data/`. You may share and adapt them for non-commercial purposes, with attribution to FlyWire and to the publications listed above.

---

## How to cite

If you use this code or its results, please cite the repository.

> Mora-Aguilar, L. J., & Alvarez-Torres, J. C. (2026). *A spiking neural network wired like the auditory circuit of* Drosophila (Version 1.2.0) [Computer software]. Universidad Técnica Particular de Loja. https://doi.org/10.5281/zenodo.24357468

Every release is archived in Zenodo except version 1.1.0, whose citation file Zenodo could not read. Version 1.1.1 holds the same work with a few small corrections, and version 1.2.0 adds the second round of the review. The DOI [10.5281/zenodo.24357468](https://doi.org/10.5281/zenodo.24357468) stands for all the versions and always resolves to the latest one.

[`CITATION.cff`](CITATION.cff) holds the same information in machine-readable form. If you use the data, please cite FlyWire as described above. If you run the simulations, please cite Brian2 (Stimberg et al., 2019) as well. The [data credits of the reproduction guide](06-deployment/README.md#10-data-credits-and-license) list the references of all the software the project uses.

---

## Authors

Luis Javier Mora-Aguilar ([ORCID 0009-0004-1318-2306](https://orcid.org/0009-0004-1318-2306)) and Jean Carlo Alvarez-Torres ([ORCID 0009-0004-9406-639X](https://orcid.org/0009-0004-9406-639X))\
Advisor: Alexandra Cristina Gonzáles-Eras\
Undergraduate thesis project, Computer Science program, Universidad Técnica Particular de Loja (UTPL), Ecuador, 2026

We thank Omar Alexander Ruiz-Vivanco, whose review of the manuscript started the revision of December 2026, the FlyWire Consortium, whose members proofread and annotated the connectome, and the Princeton FlyWire team, which develops and maintains it.

---

## References

- Baker, C. A., McKellar, C., Pang, R., Nern, A., Dorkenwald, S., Pacheco, D. A., Eckstein, N., Funke, J., Dickson, B. J., & Murthy, M. (2022). Neural network organization for courtship-song feature detection in *Drosophila*. *Current Biology, 32*(15), 3317–3333.e7. https://doi.org/10.1016/j.cub.2022.06.019
- Bennet-Clark, H. C., & Ewing, A. W. (1969). Pulse interval as a critical parameter in the courtship song of *Drosophila melanogaster*. *Animal Behaviour, 17*(4), 755–759. https://doi.org/10.1016/S0003-3472(69)80023-0
- Buhmann, J., Sheridan, A., Malin-Mayor, C., Schlegel, P., Gerhard, S., Kazimiers, T., Krause, R., Nguyen, T. M., Heinrich, L., Lee, W.-C. A., Wilson, R., Saalfeld, S., Jefferis, G. S. X. E., Bock, D. D., Turaga, S. C., Cook, M., & Funke, J. (2021). Automatic detection of synaptic partners in a whole-brain *Drosophila* electron microscopy data set. *Nature Methods, 18*(7), 771–774. https://doi.org/10.1038/s41592-021-01183-7
- Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc. https://web.archive.org/web/20060207174803/http://www.crisp-dm.org/CRISPWP-0800.pdf
- Cohen, J. (2013). *Statistical power analysis for the behavioral sciences* (2nd ed.). Routledge. https://doi.org/10.4324/9780203771587 (Original work published 1988)
- Davies, M., Srinivasa, N., Lin, T.-H., Chinya, G., Cao, Y., Choday, S. H., Dimou, G., Joshi, P., Imam, N., Jain, S., Liao, Y., Lin, C.-K., Lines, A., Liu, R., Mathaikutty, D., McCoy, S., Paul, A., Tse, J., Venkataramanan, G., . . . Wang, H. (2018). Loihi: A neuromorphic manycore processor with on-chip learning. *IEEE Micro, 38*(1), 82–99. https://doi.org/10.1109/MM.2018.112130359
- Deutsch, D., Clemens, J., Thiberge, S. Y., Guan, G., & Murthy, M. (2019). Shared song detector neurons in *Drosophila* male and female brains drive sex-specific behaviors. *Current Biology, 29*(19), 3200–3215.e5. https://doi.org/10.1016/j.cub.2019.08.008
- Deutsch, D., Matsliah, A., Crown, A., Wang, K., Dorkenwald, S., Mondal, A., Jana, S., Burke, A., Hebditch, J., Gager, J., Normand, E., Wang, M., MkKellar, C., Yu, S.-c., Sterling, A., Schlegel, P., Gerhard, S., Sterne, G., Costa, M., . . . Murthy, M. (2025). *Sexually dimorphic neurons in the Drosophila whole-brain connectome* [Preprint]. bioRxiv. https://doi.org/10.1101/2025.06.10.658788
- Dhiman, N. (2026). *Topological sensitivity in connectome-constrained neural networks* (arXiv:2604.04033) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2604.04033
- Dorkenwald, S., Matsliah, A., Sterling, A. R., Schlegel, P., Yu, S.-c., McKellar, C. E., Lin, A., Costa, M., Eichler, K., Yin, Y., Silversmith, W., Schneider-Mizell, C., Jordan, C. S., Brittain, D., Halageri, A., Kuehner, K., Ogedengbe, O., Morey, R., Gager, J., . . . The FlyWire Consortium. (2024). Neuronal wiring diagram of an adult brain. *Nature, 634*(8032), 124–138. https://doi.org/10.1038/s41586-024-07558-y
- Eccles, J. C. (1976). From electrical to chemical transmission in the central nervous system: The closing address of the Sir Henry Dale Centennial Symposium. *Notes and Records of the Royal Society of London, 30*(2), 219–230. https://doi.org/10.1098/rsnr.1976.0015
- Eckstein, N., Bates, A. S., Champion, A., Du, M., Yin, Y., Schlegel, P., Lu, A. K.-Y., Rymer, T., Finley-May, S., Paterson, T., Parekh, R., Dorkenwald, S., Matsliah, A., Yu, S.-C., McKellar, C., Sterling, A., Eichler, K., Costa, M., Seung, S., . . . Funke, J. (2024). Neurotransmitter classification from electron microscopy images at synaptic sites in *Drosophila melanogaster*. *Cell, 187*(10), 2574–2594.e23. https://doi.org/10.1016/j.cell.2024.03.016
- Erdős, P., & Rényi, A. (1959). On random graphs I. *Publicationes Mathematicae Debrecen, 6*(3–4), 290–297. https://doi.org/10.5486/PMD.1959.6.3-4.12
- Fayyad, U., Piatetsky-Shapiro, G., & Smyth, P. (1996). From data mining to knowledge discovery in databases. *AI Magazine, 17*(3), 37–54. https://doi.org/10.1609/aimag.v17i3.1230
- FlyWire. (n.d.). *Citing guidelines for publishing with FlyWire*. Retrieved October 14, 2026, from https://flywire.ai/guidelines
- Heinrich, L., Funke, J., Pape, C., Nunez-Iglesias, J., & Saalfeld, S. (2018). Synaptic cleft segmentation in non-isotropic volume electron microscopy of the complete *Drosophila* brain. In *Medical image computing and computer assisted intervention – MICCAI 2018* (pp. 317–325). Springer. https://doi.org/10.1007/978-3-030-00934-2_36
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics, 6*(2), 65–70. https://www.jstor.org/stable/4615733
- Horowitz, M. (2014). 1.1 Computing’s energy problem (and what we can do about it). In *2014 IEEE International Solid-State Circuits Conference Digest of Technical Papers (ISSCC)* (pp. 10–14). IEEE. https://doi.org/10.1109/ISSCC.2014.6757323
- Kyriacou, C. P., & Hall, J. C. (1980). Circadian rhythm mutations in *Drosophila melanogaster* affect short-term fluctuations in the male’s courtship song. *Proceedings of the National Academy of Sciences, 77*(11), 6729–6733. https://doi.org/10.1073/pnas.77.11.6729
- Liu, Y. (2026). *When does the real wiring win? Testing connectome structure-function claims against unmeasured physiology* (arXiv:2611.14508) [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2611.14508
- Matsliah, A., Sterling, A. R., Dorkenwald, S., Kuehner, K., Morey, R., Seung, H. S., & Murthy, M. (2023). *Codex: Connectome Data Explorer* [Preprint]. ResearchGate. https://doi.org/10.13140/RG.2.2.35928.67844
- Matsliah, A., Yu, S.-c., Kruk, K., Bland, D., Burke, A. T., Gager, J., Hebditch, J., Silverman, B., Willie, K. P., Willie, R., Sorek, M., Sterling, A. R., Kind, E., Garner, D., Sancer, G., Wernet, M. F., Kim, S. S., Murthy, M., Seung, H. S., & The FlyWire Consortium. (2024). Neuronal parts list and wiring diagram for a visual system. *Nature, 634*(8032), 166–180. https://doi.org/10.1038/s41586-024-07981-1
- Molloy, M., & Reed, B. (1995). A critical point for random graphs with a given degree sequence. *Random Structures & Algorithms, 6*(2–3), 161–180. https://doi.org/10.1002/rsa.3240060204
- Newman, M. E. J., Strogatz, S. H., & Watts, D. J. (2001). Random graphs with arbitrary degree distributions and their applications. *Physical Review E, 64*(2), Article 026118. https://doi.org/10.1103/PhysRevE.64.026118
- Patterson, R. D., Robinson, K., Holdsworth, J., McKeown, D., Zhang, C., & Allerhand, M. (1992). Complex sounds and auditory images. In Y. Cazals, L. Demany, & K. Horner (Eds.), *Auditory physiology and perception* (pp. 429–446). Pergamon. https://doi.org/10.1016/B978-0-08-041847-6.50054-X
- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
- Roy, K., Jaiswal, A., & Panda, P. (2019). Towards spike-based machine intelligence with neuromorphic computing. *Nature, 575*(7784), 607–617. https://doi.org/10.1038/s41586-019-1677-2
- Schlegel, P., Yin, Y., Bates, A. S., Dorkenwald, S., Eichler, K., Brooks, P., Han, D. S., Gkantia, M., dos Santos, M., Munnelly, E. J., Badalamente, G., Serratosa Capdevila, L., Sane, V. A., Fragniere, A. M. C., Kiassat, L., Pleijzier, M. W., Stürner, T., Tamimi, I. F. M., Dunne, C. R., . . . Jefferis, G. S. X. E. (2024). Whole-brain annotation and multi-connectome cell typing of *Drosophila*. *Nature, 634*(8032), 139–152. https://doi.org/10.1038/s41586-024-07686-5
- Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics, 15*(6), 657–680. https://doi.org/10.1007/BF01068419
- Schuman, C. D., Kulkarni, S. R., Parsa, M., Mitchell, J. P., Date, P., & Kay, B. (2022). Opportunities for neuromorphic computing algorithms and applications. *Nature Computational Science, 2*(1), 10–19. https://doi.org/10.1038/s43588-021-00184-y
- Song, S., Miller, K. D., & Abbott, L. F. (2000). Competitive Hebbian learning through spike-timing-dependent synaptic plasticity. *Nature Neuroscience, 3*(9), 919–926. https://doi.org/10.1038/78829
- Stimberg, M., Brette, R., & Goodman, D. F. M. (2019). Brian 2, an intuitive and efficient neural simulator. *eLife, 8*, Article e47314. https://doi.org/10.7554/eLife.47314
- Zheng, Z., Lauritzen, J. S., Perlman, E., Robinson, C. G., Nichols, M., Milkie, D., Torrens, O., Price, J., Fisher, C. B., Sharifi, N., Calle-Schuler, S. A., Kmecova, L., Ali, I. J., Karsh, B., Trautman, E. T., Bogovic, J. A., Hanslovsky, P., Jefferis, G. S. X. E., Kazhdan, M., . . . Bock, D. D. (2018). A complete electron microscopy volume of the brain of adult *Drosophila melanogaster*. *Cell, 174*(3), 730–743.e22. https://doi.org/10.1016/j.cell.2018.06.019
- Zhou, C., Franconville, R., Vaughan, A. G., Robinett, C. C., Jayaraman, V., & Baker, B. S. (2015). Central neural circuitry mediating courtship song perception in male *Drosophila*. *eLife, 4*, Article e08477. https://doi.org/10.7554/eLife.08477
