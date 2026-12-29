# Possible SuperCollider bugs found by FaustCollision

FaustCollision translates SynthDefs to Faust and compares every UGen sample by sample with
scsynth. Along the way some UGens turned out to behave in ways that look unintended. This
page collects them for the SuperCollider developers, to use as they see fit.

**Made with an AI assistant.** The translator, the analysis and the texts in this folder were
written largely with Claude (Anthropic), directed by the maintainer. The measurements come
from scsynth itself and can be repeated with the scripts below. The readings of the C++ and
the suggested fixes should be checked by someone who knows the code.

**Versions.** Everything here was first measured on 3.13.0. The first table was measured again
on `develop` at [`9311a66eb`](https://github.com/supercollider/supercollider/commit/9311a66ebeb36a9db20ac22c2a973710e89eb0ca)
(3.15.0-dev, 27 December 2026), and all 16 still happen. Tests: Linux x86-64, scsynth only (not
supernova), offline rendering (NRT), 48 kHz, block size 64.

## No existing report found

Each number links to a note with a short example, the measured result, the cause and a suggestion.
The notes quote 3.13.0 line numbers; the links in the last column point to `develop`.

| Note | UGen | Behaviour | Measured on develop | Code |
| --- | --- | --- | --- | --- |
| [13](13-blit-kr-above-375Hz.md) | Saw.kr, Pulse.kr, Blip.kr | inf/NaN at any frequency above SampleRate/128 | every sample non-finite from 375 Hz on | [OscUGens.cpp:2253](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/OscUGens.cpp#L2253), [OscUGens.cpp:2396](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/OscUGens.cpp#L2396), [OscUGens.cpp:2535](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/OscUGens.cpp#L2535) |
| [22](22-NRand-default-NaN.md) | NRand | NaN with its default arguments (n = 0) | `NRand.new` is NaN, `NRand(0, 1, 3)` is not | [NoiseUGens.cpp:829](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/NoiseUGens.cpp#L829) |
| [21](21-Gendyn-mirroring-lower-bound.md) | Gendy2, Gendy3 | amplitude walk folded to the wrong side of the lower bound | `Gendy2.ar` peaks near 1.47, 2.9 % of samples beyond ±1 | [GendynUGens.cpp:351](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/GendynUGens.cpp#L351) |
| [20](20-Gendy-kr-defaults-unbounded.md) | Gendy1.kr, Gendy2.kr, Gendy3.kr | default arguments leave ±1: one breakpoint per sample at most | peaks about 9e4, 1.5e5, 500 | [GendynUGens.cpp:232](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/GendynUGens.cpp#L232), [GendynUGens.cpp:398](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/GendynUGens.cpp#L398), [GendynUGens.cpp:613](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/GendynUGens.cpp#L613) |
| [19](19-FreqShift-phase-ignored.md) | FreqShift | constant or kr phase ignored: a factor is read before it is set | phase 0.5 gives the same output as phase 0 | [FilterUGens.cpp:3793](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L3793) |
| [15](15-IEnvGen-integer-curve.md) | IEnvGen | curvature truncated to an integer | curve -4.5 is read as -4, 0.7 as linear | [LFUGens.cpp:3263](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/LFUGens.cpp#L3263), [LFUGens.cpp:3312](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/LFUGens.cpp#L3312) |
| [06](06-EnvGen-forced-release-ar.md) | EnvGen, audio-rate gate | a forced release (gate <= -1) fails | 3.13.0: drops to 0 at once; develop: holds its level (0.565) and never releases | [LFUGens.cpp:2572](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/LFUGens.cpp#L2572), [LFUGens.cpp:2709](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/LFUGens.cpp#L2709) |
| [17](17-Lag3UD-third-stage.md) | Lag3UD | the third stage picks its lag time from the first two | differs from three LagUD by up to about 0.2 | [FilterUGens.cpp:822](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L822), [FilterUGens.cpp:836](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L836) |
| [05](05-AllpassC-startup.md) | AllpassC | silent until the delay line fills, unlike AllpassN and AllpassL | 0 for the first 9599 samples of a 0.2 s delay | [DelayUGens.cpp:2675](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/DelayUGens.cpp#L2675) |
| [08](08-Formant-phase-overflow.md) | Formant | int32 overflow in the phase sync | first restart at phase 118 instead of 17895393 | [OscUGens.cpp:2199](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/OscUGens.cpp#L2199) |
| [12](12-BEQSuite-audio-rate-reads.md) | BEQSuite, audio-rate inputs | coefficients read only from the first part of each block | a freq change in samples 24-63 (46-63 for BBandPass, BBandStop, BHiShelf) has no effect | [FilterUGens.cpp:4258](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L4258) |
| [16](16-filter-kr-one-block-late.md) | Resonz.kr, Ringz.kr, TwoPole.kr, TwoZero.kr, MidEQ.kr, OneZero.kr, APF.kr | coefficient changes one block late; APF.kr passes its input through | Resonz.kr matches a one-block-late model to 3e-8; APF.kr equals its input (the others: 3.13.0 only) | [FilterUGens.cpp:2744](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L2744) |
| [11](11-PeakFollower-decay-ramp.md) | PeakFollower | the decay ramp starts at the new value and overshoots | bit-exact with the code as written; 78 % of samples differ from a ramp starting at the old value | [TriggerUGens.cpp:2018](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/TriggerUGens.cpp#L2018) |
| [14](14-VarLag-stale-step.md) | VarLag | changing time after the ramp ended adds one stale step | one sample at 1.0007 on a 0-1 step | [FilterUGens.cpp:878](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/FilterUGens.cpp#L878) |
| [18](18-TWindex-out-of-range.md) | TWindex | index outside the array when the weights sum to less than 1 | index 5 for 3 weights, on 21 % of triggers | [OscUGens.cpp:533](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/OscUGens.cpp#L533) |
| [07](07-LocalIn-first-block.md) | LocalIn | default skipped when the synth starts in the server's first block (NRT) | 0 instead of 0.5 | [SC_Graph.cpp:506](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/scsynth/SC_Graph.cpp#L506), [IOUGens.cpp:2263](https://github.com/supercollider/supercollider/blob/9311a66ebeb36a9db20ac22c2a973710e89eb0ca/server/plugins/IOUGens.cpp#L2263) |

"No existing report found" means that searching the issues and pull requests gave no match.

## Already reported

Except for number 23, these were measured on 3.13.0 only.

| Note | UGen | Issue | What this adds |
| --- | --- | --- | --- |
| [01](01-rrand-audio-rate.md) | rrand, audio rate | [#6188](https://github.com/supercollider/supercollider/issues/6188) | kr measured within the range on 3.13.0; only the audio-rate version is bipolar |
| [02](02-unsignedRightShift-fill.md) | unsignedRightShift, fill | [#5607](https://github.com/supercollider/supercollider/issues/5607) (related: the language side) | on the server both compute a + b |
| [03](03-scaleneg-sclang.md) | scaleneg | [#3708](https://github.com/supercollider/supercollider/issues/3708) | the demand-rate BinaryOpUGen uses the same function |
| [04](04-APF-not-allpass.md) | APF | [#885](https://github.com/supercollider/supercollider/issues/885) (a failing test) | the cause |
| [09](09-ar-reads-kr-input-as-buffer.md) | audio-rate UGens reading a kr or constant input past its end | [#6803](https://github.com/supercollider/supercollider/issues/6803) (triggers), [#2705](https://github.com/supercollider/supercollider/issues/2705) (Vibrato) | also MantissaMask, TRand, TIRand, TExpRand, CoinGate, Ball, Spring, Hilbert. InRange, Clip, Fold and Wrap have a rate check in develop |
| [10](10-LinExp-mixed-rate-bounds.md) | LinExp | [#7556](https://github.com/supercollider/supercollider/issues/7556) | nothing new |
| 23 (no draft) | BPeakEQ, BLowShelf, BHiShelf, audio-rate inputs | [#5928](https://github.com/supercollider/supercollider/issues/5928) (BLowPass) | output changes when an input is also used elsewhere in the synth: the output buffer overwrites an input not yet read. Rendered on both versions; declaring the three with `DefineSimpleCantAliasUnit` removes the difference on develop |

## Running the reproducers

[`repro/repro.scd`](repro/repro.scd) holds the SynthDefs for the first table and number 23;
[`repro/run.py`](repro/run.py) renders them offline and prints one line per number. It takes a
few seconds and needs Python with numpy and soundfile:

```bash
python docs/issues/repro/run.py 3.13.0 /usr
```

The second argument is the installation prefix, whose `bin` holds `sclang` and `scsynth`.

Other scsynth behaviour met while porting, most of it not bugs, is in
[`../sc-findings.md`](../sc-findings.md). `faust-01` and `faust-02` in this folder are about the
Faust compiler, not SuperCollider.
