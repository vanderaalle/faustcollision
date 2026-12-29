// sclang repro.scd <outDir>: one SynthDef and one NRT score per draft
(
var dir = thisProcess.argv[0], sr = 48000, w, defs;
w = { |name, dur, func|
	try {
		var n, def = SynthDef(name, { var x = SynthDef.wrap(func).asArray.flat; n = x.size; Out.ar(0, x) });
		Score([[0.0, ['/d_recv', def.asBytes]], [0.0, ['/s_new', name, 1000, 0, 0]], [dur, ['/c_set', 0, 0]]])
			.writeOSCFile(dir +/+ name ++ ".osc");
		"JOB % %".format(name, n).postln;
	} { |e| "FAILED % %".format(name, e.errorString).postln };
};
w.("d13", 2, { var f = Line.kr(300, 450, 2); K2A.ar([Saw.kr(f), Pulse.kr(f), Blip.kr(f, 200)]) ++ K2A.ar(f) });
w.("d21", 10, { [Gendy1.ar, Gendy2.ar, Gendy2.ar(ampscale: 1, durscale: 1), Gendy3.ar] });
w.("d20", 10, { K2A.ar([Gendy1.kr, Gendy2.kr, Gendy3.kr, Gendy1.kr(minfreq: 1, maxfreq: 10)]) });
w.("d22", 0.1, { [NRand.new, NRand(0, 1, 0), NRand(0, 1, 3)] * DC.ar(1) });
w.("d19", 1, { var x = SinOsc.ar(440) * 0.5; [FreqShift.ar(x, 100, 0.5), FreqShift.ar(x, 100, 0), FreqShift.ar(x, 100, DC.ar(0.5))] });
w.("d15", 1, { var i = Line.ar(0, 1, 1); [IEnvGen.ar(Env([0, 1], [1], -4.5), i), IEnvGen.ar(Env([0, 1], [1], 0.7), i), i] });
w.("d17", 2, { var x = LFPulse.ar(7, 0, 0.3) + (LFNoise0.ar(40) * 0.3); [Lag3UD.ar(x, 0.005, 0.08), LagUD.ar(LagUD.ar(LagUD.ar(x, 0.005, 0.08), 0.005, 0.08), 0.005, 0.08), x] });
w.("d06", 0.3, { var g = K2A.ar(Line.kr(1, -1.012, 0.05)); [EnvGen.ar(Env.perc(0.01, 0.3), g), EnvGen.ar(Env.perc(0.01, 0.3), A2K.kr(g)), g] });
w.("d05", 0.5, { var x = WhiteNoise.ar(0.5); [AllpassL.ar(x, 0.2, 0.2, 1), AllpassC.ar(x, 0.2, 0.2, 1), x] });
w.("d08", 1, { Formant.ar(440, 1760, 880) });
// d12: the modulator changes only in samples 24..63 (or 46..63) of each block
w.("d12", 1, {
	var x = WhiteNoise.ar(0.3), p = Phasor.ar(0, 1, 0, 64), f = SinOsc.ar(3) * 500 + 2000, q = SinOsc.ar(5) * 0.3 + 0.7, z = DC.ar(6);
	var a = f + ((p >= 24) * 1000), b = f + ((p >= 46) * 1000), c = f + ((p < 10) * 1000);
	[BLowPass, BHiPass, BAllPass].collect { |u| [u.ar(x, f, q), u.ar(x, a, q), u.ar(x, c, q)] }
	++ [BBandPass, BBandStop].collect { |u| [u.ar(x, f, q), u.ar(x, b, q), u.ar(x, c, q)] }
	++ [BPeakEQ, BLowShelf].collect { |u| [u.ar(x, f, q, z), u.ar(x, a, q, z), u.ar(x, c, q, z)] }
	++ [[BHiShelf.ar(x, f, q, z), BHiShelf.ar(x, b, q, z), BHiShelf.ar(x, c, q, z)]] ++ [p, f, q, z, a, b, c, x]  // inputs kept in use: see d23
});
w.("d16", 1, { var x = LFNoise0.kr(200), f = (Line.kr(0, 1, 0.5) >= 1) * 40 + 30; K2A.ar([Resonz.kr(x, f, 0.5), APF.kr(x, 50, 0.9), x, f]) });
w.("d11", 2, { var x = SinOsc.ar(110) * Decay.ar(Impulse.ar(2), 0.3), d = Line.ar(0.99, 0.9999, 2); [PeakFollower.ar(x, d), x, d] });
w.("d14", 0.2, { var x = Line.ar(0, 1, 0.05) >= 1, t = (Line.kr(0, 1, 0.1) >= 1) * 0.01 + 0.02; VarLag.ar(x, t, warp: \lin) });
w.("d18", 10, { TWindex.ar(Impulse.ar(200), [0.2, 0.3, 0.3], 0) });
// d23: the same filter, with its inputs used by nothing else (0) or also sent out (1)
[BPeakEQ, BLowShelf, BHiShelf].do { |u| [0, 1].do { |keep| w.("d23_" ++ u.name ++ keep, 1, {
	var x = SinOsc.ar(300, 0, 0.3), f = SinOsc.ar(3) * 500 + 2000, q = SinOsc.ar(5) * 0.3 + 0.7;
	var y = u.ar(x, f, q, SinOsc.ar(2) * 3 + 3);
	if(keep == 1) { [y, x, f, q] } { y }
}) } };
defs = [0, 1].collect { |o| SynthDef("li" ++ o, { var x = LocalIn.ar(1, 0.5); LocalOut.ar(x * 0); Out.ar(o, x) }) };
Score([[0.0, ['/d_recv', defs[0].asBytes]], [0.0, ['/d_recv', defs[1].asBytes]], [0.0, ['/s_new', "li0", 1000, 0, 0]],
	[64.5 / sr, ['/s_new', "li1", 1001, 0, 0]], [0.1, ['/c_set', 0, 0]]]).writeOSCFile(dir +/+ "d07.osc");
"JOB d07 2".postln;
"VERSION %".format(Main.version).postln;
0.exit;
)
