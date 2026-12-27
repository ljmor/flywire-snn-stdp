# Phase 03 research log

From the biological subgraph to a spiking network we can simulate and compare.

This log follows the phase in chronological order. It records what we tried, what we found when we looked again and how we fixed it. The current results are in [`results.md`](results.md), and the code and its outputs are in the [calibration notebook](01-calibration.ipynb) and in [`calibrate.py`](calibrate.py).

A few terms first. A **spiking neural network** (SNN) is a network whose neurons communicate with brief electrical events, **spikes**; the number of spikes per second is the **firing rate**. Our neurons are **leaky integrate-and-fire** (LIF) neurons, which add up their input, leak it slowly and fire when their voltage crosses a threshold. The wiring is the auditory subgraph of Johnston's organ (JO), the fly's ear, taken from the FlyWire connectome in phase 02 (Dorkenwald et al., 2024). The network learns with **spike-timing-dependent plasticity** (STDP), which strengthens a connection when the sending neuron fires just before the receiving one, and it is kept in check by **winner-take-all** (WTA) inhibition. We compare the connectome with two random **control topologies**, an Erdős–Rényi graph and a configuration model, each with and without plasticity. Each of these six combinations is an experimental **arm**, and a **seed** is the number that fixes a random generator so that a run can be repeated.

---

## Starting point (July 2026)

The phase began as five exploratory notebooks, each testing one way of turning the subgraph into a network that can be simulated. One kept the modulatory connections in their own channel, one turned them into excitatory connections and one deleted them. A fourth tested plasticity under several weight normalizations, and the last one calibrated the lateral inhibition. Two reports summarized them.

Their conclusions fixed the configuration that the modeling phase then used. The modulatory connections kept their own slow channel with a gain of 1.0, and the weights were normalized by the mean. The winner-take-all layer was sparse, with `wta_p = 0.25` and `wta_inh = 0.1 nA`. A configuration counted as good when it met four targets together. The firing rate had to fall between 15 and 30 Hz. The other three were a minimum coverage, a minimum "propagation ratio" (the activity of the second-order neurons relative to the input layer) and a window of selectivity. Before all this, a preliminary experiment with single-channel neurons had checked that the connectome could be moved into Brian2 at all.

---

## Re-running every step (27 August 2026)

At the end of August we re-ran every step from the stored data instead of relying on the saved reports. Part of the work held up well. Every table in the two reports matched the notebook outputs number by number. The Brian2 implementation was also correct, from the units and the direction of the connections to the sign of the STDP update, the event-driven traces and the isolation between simulations. The problems were in the experimental design, and two of them invalidated the configuration that phase 04 was using.

### The chosen configuration did not replicate

The learning configuration had been chosen because it was the only one that met the four targets at once. That measurement came from a single seed, with a rate of 15.87 Hz. When we repeated it with four other seeds, the rate fell to between 11.2 and 14.2 Hz, below the minimum that the calibration itself required. The configuration had described one lucky realization.

Since then every sweep in this phase runs with five seeds and reports the mean and the standard deviation. Having the spread in view showed something else too. The random network varies much more from seed to seed than the connectome, and that is a result in itself.

### A target that made the task worse

One target asked the second-order neurons to reach a minimum fraction of the activity of the input layer. Meeting it had required raising the gain of the modulatory channel. The threshold had been set with uniform random input and no classification task, a limitation the report itself acknowledged. With real stimuli it could only be met by pushing the modulatory gain until the slow channel acted as a depolarizing floor. The whole network then fired alike and the response stopped depending on the stimulus.

We dropped that target. A calibration criterion that degrades the task it is meant to serve is not a criterion worth keeping.

### Arms that fired at different rates

Each topology used to run with the same input gain and fire at whatever rate came out. Phase 04 was thus comparing networks that ran anywhere between 2 and 77 Hz. A network that simply fires more hands more spikes to the classifier and looks like a better one.

We added a calibration step. For each of the six arms a bisection tunes the input gain `w_input` until the network reaches a common mean rate of 10 Hz, averaged over five seeds. The result is saved in `outputs/operating_point.json`, which phase 04 reads directly. The calibration was informative in its own right. The connectome needs about twice the input gain of the random network to reach the same rate, because its wiring dissipates more of the excitation. All three wirings have the same number of inhibitory connections, so the difference lies in where the connections are placed. That factor of two is the confound that would have contaminated every comparison without matching.

### Comparisons that changed two things at once

The comparison of how to treat the modulatory connections changed two things at once. Deleting them also removed eight neurons, four of them JO neurons, so that variant ran on a smaller network with fewer inputs than the report stated. Another variant used a single synaptic channel with one time constant for excitation and inhibition, while the report described two channels.

We repeated the comparison on the same network. The "no modulators" condition now keeps every neuron and sets the gain of the modulatory channel to zero, with the same time constants everywhere. The conclusion changed. The earlier claim that the modulatory connections changed the dynamics by 12 to 27 % did not survive. After the per-neuron neurotransmitter assignment of phase 02 they are only 0.5 % of the connections, and moving their gain between 0 and 2 barely affects the network. Most of the earlier modulatory labels had been classifier noise.

### A normalization scheme that was an identity

Four normalization schemes were compared. The report pointed out that two of them gave bit-identical results, the median scheme and one based on the constant weight per synapse of Shiu et al. (2024). That was not a finding. The median weight of this subgraph is exactly 10. The second scheme divided by a constant and rescaled the amplitudes by 10, so the two were the same model written two ways. We kept only the three genuinely different schemes and explained why.

### The weight ceiling clipped the strongest connections

Every plastic run capped the weights at four times the mean weight. Because the connectome's weights have a long tail, that ceiling clipped 230 excitatory connections (2.70 %), which carried 16.7 % of the excitatory weight mass, before any learning took place.

We raised the ceiling to the largest initial excitatory weight, so no connection is clipped at the start, and kept a parameter, `wmax_factor`, that reproduces the earlier criterion for comparison. The comparison between the static and the plastic connectome no longer mixes learning with a truncation of the structure.

### The inhibition had been tuned on the connectome alone

The inhibition strength `wta_inh` had been set to 0.1 nA by looking at the biological network only. We swept it on the connectome and on the random network, with five seeds, and chose the value that keeps both stable, 0.6 nA. At 0.1 nA the random network ran away to 76.60 Hz, 18.7 times the rate of the connectome, and its weight drift was 4.3 times larger. A comparison made there would have measured which network loses stability first, not the effect of the wiring.

### Where each parameter comes from

The protocol document said that the LIF parameters were the standard ones of the literature and cited Shiu et al. (2024) and Diehl and Cook (2015). We checked each value against those papers. The resting, reset and threshold potentials do follow the published code of Diehl and Cook. The membrane time constant and the refractory period are not those of the excitatory neurons in either paper. In the code of Diehl and Cook the same two values appear only for the inhibitory neurons. The current amplitudes came from an undocumented sweep with a helper script. The notebook now says where each value comes from. The potentials follow Diehl and Cook, and the membrane parameters lie in the ranges commonly used for LIF models (Gerstner et al., 2014). The amplitudes are presented as our own calibration, with the sweep in view.

### Retiring the preliminary experiment

The preliminary experiment had concluded that STDP lowers the firing rate. The effect came from two other changes made at the same time. One was a dense winner-take-all layer, which this phase later discarded because it silenced the network. The other was an initial clipping of weights that reduced the total excitation before learning began. We removed the experiment. The shared simulation code in `snnlib/network.py`, which the notebooks of phases 03 and 04 use, now covers what it was meant to check.

---

## From five notebooks to one

The five exploratory notebooks were merged into a single calibration notebook. It answers the same questions in order, now with the corrections applied, from the treatment of the modulatory connections on the same network to the weight ceiling. The script `calibrate.py` runs the matching of the operating point and stores the result, so that no notebook of phase 04 carries a parameter written by hand.

---

## Recalibrating with the courtship song (30 August 2026)

Phase 04 changed its task at the end of August. Instead of telling apart pure tones, the network now had to tell apart the interval between the pulses of the courtship song, so we recalibrated the operating point with the new stimulus. The operating point depends on the input, so calibrating it with a different stimulus from the one used later would be inconsistent.

---

## Extending the inhibition sweep to three topologies (September 2026)

The inhibition sweep had covered the connectome and the Erdős–Rényi network, the only two arms at the time. When the configuration model became a full arm of the design (see the [data-understanding log](../02-data-understanding/research-log.md)), it inherited the value of 0.6 nA without a check of its own. We listed that as an open limitation.

The new sweep runs the three topologies in a single pass, and `outputs/wta_sweep.csv` grew from 10 to 15 rows. The ten earlier rows came out exactly the same, which also confirmed that the simulations are deterministic once the seeds are fixed. The configuration model falls between the other two on every measure. At 0.6 nA its rate is 4.43 Hz, between 2.57 for the connectome and 13.07 for Erdős–Rényi. Its drift and its weight change also fall in between. The shared value therefore holds it in range, as had been argued.

The sweep also brought a new detail. At 0.6 nA the configuration model has the largest relative spread across seeds of the three topologies (15.9 %, against 13.0 % for Erdős–Rényi and 4.8 % for the connectome). That fits with it being the arm with the largest variance in accuracy in phase 04, and it is a plausible reason why that contrast needed fifteen seeds to be resolved. The value of the inhibition did not change, so no result of phases 04 and 05 was affected.

---

## Final consistency pass (29 September 2026)

A final consistency pass re-ran the notebook and checked the text against the stored outputs. The inhibition sweep came out digit for digit the same in its fifteen rows. None of the changes touched a measured number.

The parameter table of the neuron model prints the **default** values of the simulation code, where `wta_inh` is 0.1 and `w_input` is 3.0, two of the values that the notebook recalibrates. A reader looking only at that table would take away the wrong values, so a note above it now says which ones are recalibrated, where, and to what.

The text had said that the logarithmic normalization makes all weights nearly equal. What we measure is a compression. The ratio between the strongest connection and the median falls from 34.7× with the mean scheme to 2.4× with the logarithmic one, about fourteen times less contrast but not equal weights, and the argument for discarding it holds just as well stated with the exact number.

The summary table still said the inhibition was swept on two topologies, and two sections shared the same number. Both were fixed. The text on open questions also gave the rates of the plastic arms after learning from the five-seed runs; with fifteen seeds they are 17.74 to 33.94 Hz.

---

## Revision round: one more reason for the factor of two (16 December 2026)

This log says above that the connectome needs about twice the input gain of the random network. It puts that down to where the connections are placed. That may not be the reason. Omar Ruiz-Vivanco, co-author of the article, reviewed the manuscript and pointed out that the controls also change the weights. Each control draws every weight from the whole polarity, so a connection forgets which neuron it leaves.

That matters at the input. The excitatory connections that leave the input layer are weak in the connectome, with a mean weight of 0.53 against 1.02 for the rest. In the controls they become average, about 0.96. The input layer then pushes the controls almost twice as hard for the same gain. In his C version of the model, the connectome with its weights drawn like the controls reached 10 Hz with about 5.2 nA instead of 10.1. We have not checked that number in Brian2 yet. The calibration of that arm belongs to experiment E1 of the revision.

For the revision we wrote [`calibrate_revision.py`](calibrate_revision.py). It applies the same rule as `calibrate.py` to the new arms and writes `outputs/operating_point_revision.json`. The published `outputs/operating_point.json` is not touched. We copied its six arms into the new file, so that every gain of the revision is read from one place. The calibration functions in `snnlib/calibration.py` gained four options. All of them are off by default, so the published calibration does not change.

- The songs to use.
- The window over which the rate is measured.
- The channel mapping.
- A second search up to 80 nA when 40 is not enough.

The new songs need the second option. Their pulses end early, so the rate is measured over the window the readout uses (250 or 500 ms) and the silence after the song does not count. We tested the script on one arm, the static connectome with the four-pulse song and three seeds. It reached 9.97 Hz with 15.06 nA. The real calibration uses seeds 0 to 4 and runs with E3.

---

## Operating points of experiment E3 (16 December 2026)

Experiment E3 uses new songs, so its ten arms were calibrated again with [`calibrate_revision.py`](calibrate_revision.py). The rule is the published one, a mean of 10 Hz over seeds 0 to 4. This time the rate is measured over the window the readout uses. That is 250 ms for the songs with four pulses and 500 ms for the songs with 3 to 7. All ten arms converged, between 9.54 and 10.37 Hz.

| Arm | Four pulses (250 ms) | 3 to 7 pulses (500 ms) | Published songs |
|---|---|---|---|
| Connectome, static | 15.06 nA | 25.04 nA | 10.08 nA |
| Connectome, STDP + WTA | 30.03 nA | 50.04 nA | 17.56 nA |
| Configuration model, static | 8.83 nA | 15.06 nA | 6.33 nA |
| Configuration model, STDP + WTA | 25.04 nA | 37.51 nA | 15.06 nA |
| Erdős–Rényi, static | 6.33 nA | not run | 5.09 nA |
| Erdős–Rényi, STDP + WTA | 25.04 nA | not run | 15.06 nA |

The new songs need more gain than the published ones. Within 250 ms they bring the input layer about 906 spikes, against 1,195 to 1,321 for the published songs. The connectome again needs the most. Its static arm takes 1.7 times the gain of the static configuration model, close to the published 1.6. With STDP + WTA the ratio drops to 1.2 with four pulses and 1.3 with 3 to 7.

The arms with WTA and no STDP were not calibrated on their own. They take the gain of the STDP arm of their wiring and run at about 8 Hz. The tuning runs of phase 04 later tried each of four arms at other gains too.

---

## Operating points of experiment E1 (17 December 2026)

E1 goes back to the published songs and adds two wirings. One is the connectome with its weights drawn like the controls draw them (Ks). The other is the configuration model with the real weights of each sending neuron (Ft). Each of the five wirings also runs with the WTA pool and no STDP at its own gain for 10 Hz (`wta_recal`). That made nine new calibrations, with the published rule, 10 Hz over the whole presentation and seeds 0 to 4. All nine converged, between 9.50 and 10.20 Hz.

| Wiring | Static | STDP + WTA | WTA only, recalibrated |
|---|---|---|---|
| Connectome (K) | 10.08 nA (published) | 17.56 nA (published) | 30.03 nA |
| Connectome, shuffled weights (Ks) | 5.24 nA | 12.57 nA | 20.05 nA |
| Configuration model, tied weights (Ft) | 5.71 nA | 15.06 nA | 35.01 nA |
| Configuration model (F) | 6.33 nA (published) | 15.06 nA (published) | 25.04 nA |
| Erdős–Rényi (R) | 5.09 nA (published) | 15.06 nA (published) | 30.03 nA |

This answers the question left open in the revision entry above, on the factor of two. With its weights shuffled, the static connectome needs 5.24 nA, half of its 10.08. Omar's C version had predicted 5.2. So the factor of two is not about where the connections go. It is not about the weights alone either. The configuration model with the weights of the connectome needs 5.71 nA, close to the 6.33 of the plain configuration model, although its input layer keeps the same weak connections. Only the real weights on the real wiring need the double gain.

One arm deserves a caution. The static configuration model with tied weights reaches 10.12 Hz on average, but its five seeds spread widely, with a standard deviation of 4.31 Hz against 0.46 for the connectome. Each seed draws a new wiring, and with the real weights some draws fire much more than others. The calibration only fixes the mean.

---

## Operating points of experiment E4 (18 December 2026)

E4 gives the input neurons a random channel mapping, a new one for each seed, in the connectome and the configuration model. During the calibration each of the seeds 0 to 4 used its own mapping. All four arms converged, between 9.94 and 10.35 Hz.

| Wiring | Static | STDP + WTA |
|---|---|---|
| Connectome, random mapping | 7.58 nA (10.08 with the published mapping) | 15.06 nA (17.56) |
| Configuration model, random mapping | 5.71 nA (6.33) | 15.06 nA (15.06) |

The mapping moves the gain of the connectome much more than that of the control. With the published mapping the static connectome needs 1.6 times the gain of the static configuration model. With a random one it needs 1.3 times. So part of the factor of two discussed above comes from which input neurons hear the song.

---

## Operating points of experiment E5 (18 December 2026)

E5 adds a random graph in which every neuron keeps one sign (`er_dale`). Both arms converged on seeds 0 to 4. The static arm needs 2.28 nA, far less than the 5.09 nA of the Erdős–Rényi graph, and the arm with STDP + WTA needs 10.08 nA, against 15.06.

The low gain has a simple cause. In this graph the input neurons send about 1,790 excitatory connections, nearly twice as many as in any other wiring, so a weak drive is enough to bring the circuit to 10 Hz. The static arm also spreads widely across seeds, with a standard deviation of 5.89 Hz during the calibration. Each seed draws a new graph, and in some draws the input reaches much more of the circuit than in others. As for the configuration model with tied weights, the calibration only fixes the mean.

---

## Rates of the two populations (21 December 2026)

The review asked how the common 10 Hz splits between the input layer and the population that the readout reads. The arms calibrated in the revision already stored both rates. The six published arms did not, so `calibrate_revision.py --split-published` measured them again, at the published gains, on seeds 0 to 4 and with the call the published calibration made. We declared that run in the preregistration before making it. The rate of the whole circuit came out exactly as stored in all six arms, and no gain changed.

The two populations differ a lot. The input layer fires at 34 to 56 Hz and the readout at 5.4 to 7.3 Hz. The static connectome has the busiest input layer, 56.1 Hz, and the quietest readout, 5.4 Hz, against 7.3 Hz in the static configuration model. So the connectome is read from its least active population. The note in Section 6 of [`results.md`](results.md) and Section 13.6 of the [phase 05 results](../05-evaluation/results.md#136-corrections-to-the-published-measures-c1-to-c5) give the full table.

---

## Notes for the revision (21 December 2026)

Before releasing version 1.1.0 we read this phase again against the final conclusions of the December 2026 revision. The notebook still offered the modular organization of the connectome as a likely cause of its double gain. The calibrations of E1 rule that out, because the connectome with shuffled weights needs half the gain. Cells 21 and 23 now leave the cause open, and cell 24 carries the dated note that [`results.md`](results.md) already had. Cell 16 no longer calls the contrast of rates the biological property under test, and cell 21 no longer says that a matched mean rate settles the question of excitability, since the two populations inside that mean differ a lot. In cells 10 and 23 two printed sentences were split in two.

In `results.md` the header now lists the calibration script and the operating points of the revision. The readout of the static Erdős–Rényi graph is 7.1 Hz, not 7.2. The published rates and spike counts are labeled as such, with the values of the 80 new seeds next to them, and the limitation on the 10 Hz target gained a note on the matched optimization. No calibration changed.

---

## The second round of the review (27 December 2026)

The second round of the review added one arm, the random graph with one sign per neuron with the WTA pool alone. It takes the gain of the STDP arm of the same graph, so this phase calibrated nothing new. The texts of the phase now call the revision by its month, December 2026, instead of 2027. The [results](results.md) now quote the spikes per correct answer with the WTA pool counted, 7,443 against 10,066, and keep the counts without it.

---

## Where the phase stands

```
03-data-preparation/
  01-calibration.ipynb        the five decisions, with sweeps over several seeds
  calibrate.py                matching of the operating point, runnable on its own
  calibrate_revision.py       the same matching for the arms of the December 2026 revision
  results.md                  findings of the phase
  research-log.md             this document
  outputs/
    operating_point.json      calibrated input gains of the six arms
    operating_point_revision.json   gains of the December 2026 revision, published arms included
    wta_sweep.csv             sweep of the lateral inhibition
```

The configuration fixed in this phase is a three-channel LIF neuron (time constants of 5, 10 and 50 ms), weights normalized by the mean, the modulatory channel at gain 1.0, a sparse winner-take-all layer with `wta_inh = 0.6 nA`, STDP capped at the largest initial weight, and an input gain calibrated per arm so that every arm, published or added in the revision, runs at 10 Hz before learning.

---

## Open questions

- **The operating point is matched before learning, not after.** Plasticity moves it. The plastic arms end between 17.74 and 33.94 Hz in the published runs, and between 18 and 34 Hz on the 80 seeds of the revision. The common 10 Hz also hides an input layer at 34 to 56 Hz and a readout at 5.4 to 7.3 Hz. Phase 04 compensates by reading the accuracy together with the spikes per correct classification and with the energy frontier, and a calibration that fixed the rate after learning would bring its own confound, one that the results judge worse than the problem (see the limitations in [`results.md`](results.md)).
- **The 10 Hz target is a reasoned choice**, not a value taken from recordings of these neurons. No such rates have been published, and repeating the factorial design at other targets is the control that is still missing. Experiment E3 of the revision shows why it matters. With the new songs, the gain for 10 Hz left the connectome with STDP far from its best gain (see the [phase 04 log](../04-modeling/research-log.md)). With the published songs, the lead of the connectome with STDP survives the matched optimization of the gain (+0.050), so there the choice of 10 Hz does not decide it.

---

## References

- Diehl, P. U., & Cook, M. (2015). Unsupervised learning of digit recognition using spike-timing-dependent plasticity. *Frontiers in Computational Neuroscience, 9*, Article 99. https://doi.org/10.3389/fncom.2015.00099
- Dorkenwald, S., Matsliah, A., Sterling, A. R., Schlegel, P., Yu, S.-c., McKellar, C. E., Lin, A., Costa, M., Eichler, K., Yin, Y., Silversmith, W., Schneider-Mizell, C., Jordan, C. S., Brittain, D., Halageri, A., Kuehner, K., Ogedengbe, O., Morey, R., Gager, J., . . . The FlyWire Consortium. (2024). Neuronal wiring diagram of an adult brain. *Nature, 634*(8032), 124–138. https://doi.org/10.1038/s41586-024-07558-y
- Gerstner, W., Kistler, W. M., Naud, R., & Paninski, L. (2014). *Neuronal dynamics: From single neurons to networks and models of cognition*. Cambridge University Press. https://doi.org/10.1017/CBO9781107447615
- Shiu, P. K., Sterne, G. R., Spiller, N., Franconville, R., Sandoval, A., Zhou, J., Simha, N., Kang, C. H., Yu, S., Kim, J. S., Dorkenwald, S., Matsliah, A., Schlegel, P., Yu, S.-c., McKellar, C. E., Sterling, A., Costa, M., Eichler, K., Bates, A. S., . . . Scott, K. (2024). A *Drosophila* computational brain model reveals sensorimotor processing. *Nature, 634*(8032), 210–219. https://doi.org/10.1038/s41586-024-07763-9
