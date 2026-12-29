"""Run the reproducers of the issue drafts on one SuperCollider installation (offline, a few seconds).

    python run.py <label> <prefix>      e.g. python run.py 3.13.0 /usr

<prefix>/bin must hold sclang and scsynth. Renders go to build/repro/<label>. Needs numpy and
soundfile. User extensions are not loaded. dNN is the number of the draft in docs/issues.
"""
import os, sys, subprocess, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(f"{H}/../../../build/repro")
label, prefix = sys.argv[1:3]
D = f"{W}/{label}"; os.makedirs(D, exist_ok=True)
for d in ("cfg", "data"): os.makedirs(f"{W}/{d}", exist_ok=True)
env = dict(os.environ, QT_QPA_PLATFORM="offscreen", XDG_CONFIG_HOME=f"{W}/cfg", XDG_DATA_HOME=f"{W}/data")  # no user extensions
p = subprocess.run([f"{prefix}/bin/sclang", f"{H}/repro.scd", D], env=env, capture_output=True, text=True, timeout=100)
open(f"{D}/sclang.log", "w").write(p.stdout + p.stderr)
L = p.stdout.splitlines(); jobs = [l.split()[1:] for l in L if l.startswith("JOB")]
print(*[l for l in L if l.startswith(("VERSION", "FAILED"))], len(jobs), "jobs")
def render(j):
    n, ch = j
    r = subprocess.run([f"{prefix}/bin/scsynth", "-N", f"{D}/{n}.osc", "_", f"{D}/{n}.wav", "48000", "WAV", "float", "-o", ch, "-m", "65536", "-w", "1024"], env=env, capture_output=True, text=True, timeout=60)
    t = r.stdout + r.stderr; open(f"{D}/{n}.log", "w").write(t)
    return n, r.returncode, [l for l in t.splitlines() if "FAIL" in l or "ERROR" in l or "exceeded" in l]
with ThreadPoolExecutor(6) as ex:
    for n, rc, e in ex.map(render, jobs):
        if rc or e: print("render problem", n, rc, e[:3])
def rd(n): return sf.read(f"{D}/{n}.wav", dtype="float32", always_2d=True)[0].T
f4 = np.float32
def out(n, s): print(f"{n}: {s}")
def t(f):
    try: f()
    except Exception as e: print(f.__name__, "CHECK FAILED", repr(e))
def d13():
    *s, f = rd("d13"); bad = [~np.isfinite(x) for x in s]
    out("13", "; ".join(f"{n}: {b.sum()} non-finite of {len(b)}, first at f={f[b.argmax()] if b.any() else 0:.1f}" for n, b in zip(("Saw", "Pulse", "Blip"), bad)))
def d21(): out("21", "max|x| G1 G2 G2(1,1) G3: " + " ".join(f"{np.abs(x).max():.3f} ({(np.abs(x)>1).mean()*100:.1f}%>1)" for x in rd("d21")))
def d20(): out("20", "max|x| G1kr G2kr G3kr G1kr(1,10): " + " ".join(f"{np.abs(x).max():.4g}" for x in rd("d20")))
def d22(): out("22", "NRand.new, n=0, n=3: " + " ".join(str(x[200]) for x in rd("d22")))
def d19():
    a, b, c = rd("d19"); out("19", f"max|kr .5 - kr 0| {np.abs(a-b)[64:].max():.3g}; max|kr .5 - ar .5| {np.abs(a-c)[64:].max():.3g}")
def d15():
    a, b, i = rd("d15"); i = i.astype(float); c = lambda k: (1-np.exp(k*i))/(1-np.exp(k)); s = slice(64, 47900)
    out("15", f"-4.5 asked: err vs -4.5 {np.abs(a-c(-4.5))[s].max():.2g}, vs -4 {np.abs(a-c(-4))[s].max():.2g}; 0.7 asked: vs 0.7 {np.abs(b-c(.7))[s].max():.2g}, vs linear {np.abs(b-i)[s].max():.2g}")
def d17():
    a, b, x = rd("d17"); u, d = (float(f4(np.exp(np.log(.001)/(float(f4(v))*48000)))) for v in (.005, .08))
    def sim(fixed):
        p = q = r = float(x[0]); o = []
        for v in x.astype(float).tolist():
            p = v + (u if v > p else d)*(p-v); q = p + (u if p > q else d)*(q-p)
            r = q + (u if (q > r if fixed else p > q) else d)*(r-q); o.append(r)
        return np.array(o)
    out("17", f"vs three LagUD: {(np.abs(a-b)>1e-4).sum()} of {len(a)} differ, max {np.abs(a-b).max():.3g}; model as written: max err {np.abs(a-sim(0)).max():.2g}; model corrected: {np.abs(a-sim(1)).max():.2g}")
def d06():
    a, k, g = rd("d06"); i = int((g <= -1).argmax())
    out("06", f"gate <= -1 at {i}; ar {a[i-1]:.4f} -> {a[i]:.4f} {a[i+1]:.4f} {a[i+100]:.4f}; kr {k[i-1]:.4f} -> +100: {k[i+100]:.4f}, +300: {k[i+300]:.4f}, zero {int((np.abs(k[i:])<1e-6).argmax())} later")
def d05():
    l, c, x = rd("d05"); nz = int((c != 0).argmax()); s = slice(1, 9598)
    out("05", f"AllpassC zero until sample {nz}; AllpassL/in {np.median((l/x)[s]):.4f}; C-L after 9700: {np.abs(l-c)[9700:].max():.2g}")
def d08():
    x = rd("d08")[0]; T = np.sin(2*np.pi*np.arange(8192)/8192).astype(f4).tolist(); one = 0x20000000; tq = 0x18000000
    cp = float(f4(8192*(1/48000)*65536)); f1, f2, f3 = (int(f4(cp)*f4(v)) for v in (440, 1760, 880)); m = max(f1, f3)
    w32 = lambda v: (v + 2**31) % 2**32 - 2**31
    def sim(wrap):
        a = b = c = 0; o = []; first = None
        for _ in range(len(x)):
            if c < one: o.append((T[((c+tq) >> 16) & 8191]+1)*T[(b >> 16) & 8191]); c = w32(c+m)
            else: o.append(0.)
            a += f1; b = w32(b+f2)
            if a > one:
                a -= one; g = w32 if wrap else (lambda v: v); b, c = int(g(a*f2)/f1), int(g(a*f3)/f1); first = first or (a, b)
        return np.array(o), first
    (A, fa), (B, fb) = sim(1), sim(0); r = lambda s: np.sqrt(np.mean((x-s)**2)/np.mean(x**2))
    out("08", f"rel. RMS vs int32-wrap model {r(A):.2g}, vs 64-bit model {r(B):.3g}; first restart phase2 {fa[1]} (should be {fb[1]})")
def d12():
    y = rd("d12"); p = y[24]; al = [float(p[64*k]) for k in (0, 1, 100)]
    r = []
    for k, n in enumerate("BLowPass BHiPass BAllPass BBandPass BBandStop BPeakEQ BLowShelf BHiShelf".split()):
        a, b, c = y[3*k:3*k+3]; r.append(f"{n} {np.abs(a-b)[64:].max():.2g}/{np.abs(a-c)[64:].max():.2g}")
    out("12", f"phase at block starts {al}; max diff when freq changes only late/early in block: " + ", ".join(r))
def d16():
    o, a, x, f = (v[64*1::64].astype(float) for v in rd("d16")); w = 2*np.pi/750
    def sim(late):
        y1 = y2 = 0.; prev = None; s = []
        for i in range(len(x)):
            if i == 0 or f[i] != f[i-1]:
                F = f[i]*w; R = 1-F*.5*.5; new = ((1-R*R)*.5, 2*R*2*R*np.cos(F)/(1+R*R), -R*R)
                use = prev if late and prev else new; prev = new
            else: use = prev
            y0 = x[i]+use[1]*y1+use[2]*y2; s.append(use[0]*(y0-y2)); y2, y1 = y1, y0
        return np.array(s)
    out("16", f"Resonz.kr max err: one-block-late model {np.abs(o-sim(1))[250:-1].max():.2g}, immediate model {np.abs(o-sim(0))[250:-1].max():.2g}; APF.kr - input {np.abs(a-x).max():.2g}")
def d11():
    y, x, d = rd("d11"); n = len(y)//64
    def sim(fix):
        lv = abs(x[0]); st = f4(.99); o = np.empty(n*64, f4)
        for b in range(n):
            tgt = d[64*b]; A = np.abs(x[64*b:64*b+64])
            dec = st if fix else tgt; sl = f4((tgt-st)*f4(1/64)) if fix else f4((tgt-st)*f4(1/64))
            for i in range(64):
                v = A[i]
                if v >= lv: lv = v
                else:
                    lv = f4(v+dec*(lv-v))
                    if not fix: dec = f4(dec+sl)
                if fix: dec = f4(dec+sl)
                o[64*b+i] = lv
            st = tgt if fix else dec
        return o
    r = [(int((s[64:] != y[64:n*64]).sum()), float(np.abs(s-y[:n*64])[64:].max())) for s in (sim(0), sim(1))]
    out("11", f"samples differing (max), of {n*64}: model as written {r[0]}, ramp from the old value {r[1]}")
def d14():
    x = rd("d14")[0]; out("14", f"max {x.max():.7f} at {int(x.argmax())}, samples > 1.00001: {(x>1.00001).sum()}")
def d18():
    x = rd("d18")[0]; v = x[::240]; out("18", "indices " + ", ".join(f"{int(i)}: {(v==i).mean():.2f}" for i in np.unique(v)))
def d07():
    a, b = rd("d07"); out("07", f"block 0 start: {a[0]} {a[63]}; block 1 start: {b[64]} {b[127]} then {b[128]}")
def d23():
    g = lambda n, k: rd(f"d23_{n}{k}")[0]
    out("23", "samples changed by using the inputs elsewhere too: " + ", ".join(f"{n} {(g(n, 0) != g(n, 1)).sum()}" for n in ("BPeakEQ", "BLowShelf", "BHiShelf")))
for f in (d13, d21, d20, d22, d19, d15, d17, d06, d05, d08, d12, d16, d11, d14, d18, d07, d23): t(f)
