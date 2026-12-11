import json, subprocess, numpy as np, sys
B = sys.argv[1]; VO = sys.argv[2]
SR = 48000
meta = json.load(open(B + '/sfx.json')); END = meta['end']
N = int(SR * (END + .2)); T = np.arange(N) / SR
rng = np.random.default_rng(3)

def env_adsr(n, a, r):
    e = np.ones(n); ai = max(1, int(a * SR)); ri = max(1, int(r * SR))
    e[:ai] = np.linspace(0, 1, ai); e[-ri:] *= np.linspace(1, 0, ri); return e
def saw(f, t): return 2 * ((f * t) % 1) - 1
def lp(x, fc):  # one-pole lowpass, fc may be array
    a = np.exp(-2 * np.pi * np.asarray(fc) / SR) * np.ones_like(x)
    y = np.zeros_like(x); s = 0.0
    # vectorised via chunks is complex; use simple loop in blocks with scipy-free approach
    for i in range(len(x)): s = (1 - a[i]) * x[i] + a[i] * s; y[i] = s
    return y
def lp_fast(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); from itertools import accumulate
    y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
def fft_lp(x, fc, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** (2 * order)), len(x))
def fft_bp(x, f1, f2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * ((f > f1) & (f < f2)), len(x))
def reverb(x, dur=2.2, mix=.3, seed=1):
    r = np.random.default_rng(seed); n = int(dur * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 3.2); ir = fft_lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)]
    return x + mix * y
def midi(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- MUSIC ----------------
bpm = 120; beat = 60 / bpm
mus = np.zeros(N); bass = np.zeros(N); drums = np.zeros(N); arp = np.zeros(N)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
roots = [45, 41, 36, 43]
groove_start = 2.95
# pad (whole track)
for i in range(int(END / 4) + 2):
    t0 = i * 4.0 - 0.0; ch = chords[i % 4]
    a, b = int(max(0, t0) * SR), int(min(END + .2, t0 + 4.3) * SR)
    if a >= N: break
    tt = T[a:b] - t0; seg = np.zeros(b - a)
    for m in ch + [ch[0] + 12]:
        for det in (-0.08, 0.08):
            seg += saw(midi(m) * (1 + det / 100 * 12), tt) * .1
    seg *= env_adsr(b - a, .6, .6)
    mus[a:b] += seg
mus = fft_lp(mus, 1400)
# bass (8ths) from groove start
for k in range(int((END - groove_start) / (beat / 2))):
    t0 = groove_start + k * beat / 2; ci = int(t0 // 4) % 4
    if 27.1 < t0 < 31.3 or t0 > 64.6: continue
    a = int(t0 * SR); n = int(beat / 2 * .9 * SR); tt = np.arange(n) / SR
    f = midi(roots[ci] - 12 + (12 if k % 2 else 0))
    s = (np.sin(2 * np.pi * f * tt) * .7 + saw(f, tt) * .25) * np.exp(-tt * 5)
    bass[a:a + n] += s[:max(0, min(n, N - a))]
bass = fft_lp(bass, 600)
# arp 16ths
pat = [0, 1, 2, 3, 2, 1, 3, 2]
for k in range(int((END - groove_start) / (beat / 4))):
    t0 = groove_start + k * beat / 4; ci = int(t0 // 4) % 4
    if t0 > 64.6: continue
    ch = chords[ci] + [chords[ci][0] + 12]; m = ch[pat[k % 8]] + 12
    a = int(t0 * SR); n = int(.2 * SR); tt = np.arange(n) / SR
    s = (saw(midi(m), tt) * .5 + np.sin(2 * np.pi * midi(m) * 2 * tt) * .2) * np.exp(-tt * 22)
    vel = .55 if 27.1 < t0 < 31.3 else 1
    arp[a:a + n] += s[:max(0, min(n, N - a))] * vel
arp = fft_lp(arp, 3200)
# drums
kick_t = []
for k in range(int((END - groove_start) / beat)):
    t0 = groove_start + k * beat
    if 27.1 < t0 < 31.3 or t0 > 64.6: continue
    kick_t.append(t0)
    a = int(t0 * SR); n = int(.35 * SR); tt = np.arange(n) / SR
    f = 50 + 110 * np.exp(-tt * 30); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    drums[a:a + n] += s[:max(0, min(n, N - a))] * .9
    if k % 2 == 1:  # clap/snare
        n2 = int(.25 * SR); nz = fft_bp(rng.standard_normal(n2), 900, 6000) * np.exp(-np.arange(n2) / SR * 18)
        drums[a:a + n2] += nz[:max(0, min(n2, N - a))] * .35
    for h in (0.5,):  # offbeat hat
        ah = int((t0 + h * beat) * SR); n3 = int(.06 * SR); hz = fft_bp(rng.standard_normal(n3), 7000, 16000) * np.exp(-np.arange(n3) / SR * 60)
        if ah + n3 < N: drums[ah:ah + n3] += hz * .25
# sidechain from kicks
sc = np.ones(N)
for t0 in kick_t:
    a = int(t0 * SR); n = int(.3 * SR); tt = np.arange(n) / SR
    seg = 1 - .6 * np.exp(-tt * 14); b = min(N, a + n); sc[a:b] = np.minimum(sc[a:b], seg[:b - a])
music = mus * sc * .9 + bass * sc * .9 + arp * .28 + drums * .8
# build-up filter during example (31.3 -> 33.45): add riser noise
music = reverb(music, 1.6, .18)
# intro & outro envelopes
g = np.where(T < 2.95, .55 * np.clip(T / 0.8, 0, 1), 1.0)
g *= np.clip((END - T) / 1.6, 0, 1)
music *= g

# ---------------- SFX ----------------
fxbus = np.zeros(N)
def put(t, s, v=1.0):
    a = int(t * SR); b = min(N, a + len(s))
    if a < N and a >= 0: fxbus[a:b] += s[:b - a] * v
def noise(d): return rng.standard_normal(int(d * SR))
def sweep_noise(d, f1, f2, up=True):
    n = int(d * SR); x = noise(d); out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        u = i / n; fc = f1 * (f2 / f1) ** u
        out[i:i + seg] = fft_bp(x[i:i + seg] if len(x[i:i + seg]) == seg else np.pad(x[i:i + seg], (0, seg - len(x[i:i + seg]))), fc * .5, fc * 1.6)[:len(out[i:i + seg])]
    return out
def S_whoosh():
    d = .7; n = int(d * SR); tt = np.arange(n) / SR
    s = sweep_noise(d, 300, 4000); e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2; return s * e * .5
def S_swoosh_down():
    d = .6; n = int(d * SR); tt = np.arange(n) / SR
    return sweep_noise(d, 5000, 200) * np.sin(np.pi * tt / d) ** 2 * .5
def S_pop():
    n = int(.14 * SR); tt = np.arange(n) / SR; f = 300 + 700 * np.exp(-tt * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30) * .6
def S_blip():
    n = int(.16 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1320 * tt) * (tt < .07) + np.sin(2 * np.pi * 1980 * tt) * (tt >= .07)) * np.exp(-tt * 14) * .3
def bell(f, d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * 2.01 * f * tt) * np.exp(-tt * 3) + .2 * np.sin(2 * np.pi * 3.02 * f * tt) * np.exp(-tt * 6)) * np.exp(-tt * 4) * np.minimum(1, tt / .003)
def S_ding(): return bell(1568, .9) * .22
def S_tick():
    n = int(.03 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 200) * .35
def S_impact():
    d = 2.5; n = int(d * SR); tt = np.arange(n) / SR
    f = 30 + 70 * np.exp(-tt * 6); sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.6)
    nz = fft_lp(noise(d), 2500) * np.exp(-tt * 7) * .8
    return reverb(sub * .9 + nz, 2.5, .35, 5) * .8
def S_rise(d):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d
    s = sweep_noise(d, 200, 6000) * u ** 2 * .5
    f = 200 * (8 ** u); s += np.sin(2 * np.pi * np.cumsum(f) / SR) * u ** 3 * .12
    return s
def S_success():
    out = np.zeros(int(1.6 * SR))
    for i, m in enumerate([72, 76, 79, 84]):
        b = bell(midi(m), 1.2) * .2; a = int(i * .07 * SR); out[a:a + len(b)] += b[:len(out) - a]
    return reverb(out, 1.5, .3, 9)
def S_power_off():
    n = int(.6 * SR); tt = np.arange(n) / SR; f = 700 * np.exp(-tt * 7) + 40
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * .35
lib = {'whoosh': S_whoosh(), 'swoosh_down': S_swoosh_down(), 'pop': S_pop(), 'blip': S_blip(), 'ding': S_ding(), 'tick': S_tick(),
       'impact': S_impact(), 'rise_long': S_rise(2.9), 'riser_short': S_rise(.8), 'success': S_success(), 'power_off': S_power_off()}
last = {}
for e in sorted(meta['sfx'], key=lambda e: e['t']):
    ty = e['type']; t = e['t']
    if ty in last and t - last[ty] < .12: continue
    last[ty] = t
    off = -2.9 + .02 if ty == 'rise_long' else (-.8 if ty == 'riser_short' else 0)
    if ty == 'rise_long': t = 2.9
    put(t + off, lib[ty], e.get('v', 1))
# build-up riser in example + finale riser
put(33.45 - 2.0, S_rise(2.0), .9)
put(60.55 - 1.4, S_rise(1.4), .7)
fxbus = reverb(fxbus, 1.2, .15, 11)

# ---------------- VOICE + DUCK ----------------
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VO, '-af', 'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-16:TP=-1.5', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, dtype=np.float32).astype(np.float64)
voice = np.zeros(N); voice[:min(N, len(v))] = v[:N]
ve = np.abs(voice); k = int(.08 * SR); ve = np.convolve(ve, np.ones(k) / k, 'same')
duck = 1 - .55 * np.clip(ve / .05, 0, 1)
# smooth duck
k2 = int(.25 * SR); duck = np.convolve(duck, np.ones(k2) / k2, 'same')
mix = voice * 1.0 + music * .32 * duck + fxbus * .55 * (1 - .3 * (1 - duck))
mix /= max(1e-9, np.abs(mix).max()) / .95
st = np.stack([mix, mix], 1).astype(np.float32)
st.tofile(B + '/mix.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', B + '/mix.f32', '-af', 'loudnorm=I=-14:TP=-1:LRA=9', '-ar', '48000', B + '/mix.wav'])
print('ok', END)
