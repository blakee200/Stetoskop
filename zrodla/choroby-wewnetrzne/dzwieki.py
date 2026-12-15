#!/usr/bin/env python3
"""Generuje SYNTETYCZNE dźwięki do poradnika badania fizykalnego (tony serca, szmery, dźwięki płucne, perystaltyka)
oraz wykresy fal (svg/fala-*.svg). To modele edukacyjne – nie nagrania pacjentów. Wymaga numpy i ffmpeg.
Uruchom:  python3 dzwieki.py   (zapisuje mp3 do ../../choroby-wewnetrzne/badanie-fizykalne/audio/ i svg do ./svg/)"""
import os, subprocess, wave, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'choroby-wewnetrzne', 'badanie-fizykalne', 'audio')
SVG = os.path.join(HERE, 'svg'); os.makedirs(OUT, exist_ok=True); os.makedirs(SVG, exist_ok=True)
SR = 16000
rng = np.random.default_rng(7)

def noise(n): return rng.standard_normal(n)
def band(x, lo, hi):
    """filtr pasmowy FFT (lo/hi w Hz; hi=None -> górnoprzepustowy; lo=0 -> dolnoprzepustowy)"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = (f >= lo) & ((f <= hi) if hi else True)
    return np.fft.irfft(X * m, len(x))
def env_t(n, pts):
    """obwiednia kawałkami liniowa: pts = [(t_sek, amp), ...]"""
    t = np.arange(n) / SR; ts, a = zip(*pts); return np.interp(t, ts, a, left=0, right=0)
def add(buf, t0, sig):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig)); 
    if j > i: buf[i:j] += sig[:j - i]
def thump(f, dur, amp, tau=None, sweep=0.0):
    n = int(dur * SR); t = np.arange(n) / SR; tau = tau or dur / 3
    ph = 2 * np.pi * (f * t + sweep * t * t / 2)
    s = np.sin(ph) + 0.5 * np.sin(1.7 * ph) + 0.25 * np.sin(2.6 * ph)
    return amp * s * np.exp(-t / tau) * np.minimum(1, t / 0.006)
def click(dur=0.012, amp=1.0, lo=500, hi=2500):
    n = int(dur * SR); s = band(noise(n * 4)[:n * 4], lo, hi)[:n]; t = np.arange(n) / SR
    return amp * s / (np.abs(s).max() + 1e-9) * np.exp(-t / (dur / 3))

# ---------- serce ----------
HR = 0.86  # długość cyklu (s) ≈ 70/min
SYS = 0.30 # S1 -> S2
def serce(cykle=5, s3=False, s4=False, split=0.0, s2gain=1.0, s1gain=1.0, murmur=None, mclick=False, snap=False, name=''):
    n = int((cykle * HR + 0.4) * SR); b = np.zeros(n); marks = []
    for c in range(cykle):
        t1 = 0.25 + c * HR; t2 = t1 + SYS
        add(b, t1 - 0.01, thump(55, 0.11, 0.9 * s1gain, 0.035, 30)); add(b, t1 - 0.01, 0.3 * thump(95, 0.09, 1, 0.03))
        add(b, t2, thump(95, 0.09, 0.8 * s2gain, 0.028, 20)); add(b, t2, 0.4 * thump(150, 0.06, 1, 0.02))
        if split: add(b, t2 + split, 0.8 * thump(85, 0.08, 0.7 * s2gain, 0.025, 15))
        marks += [(t1, 'S1'), (t2, 'S2')]
        if s3: add(b, t2 + 0.15, thump(32, 0.12, 0.55, 0.04)); marks.append((t2 + 0.15, 'S3'))
        if s4: add(b, t1 - 0.11, thump(30, 0.1, 0.5, 0.04)); marks.append((t1 - 0.11, 'S4'))
        if mclick: add(b, t1 + 0.14, click(0.01, 0.9, 700, 3000)); marks.append((t1 + 0.14, 'kl.'))
        if snap: add(b, t2 + 0.075, click(0.012, 0.8, 600, 2500)); marks.append((t2 + 0.075, 'OS'))
        if murmur:
            kind = murmur
            dur = int(0.5 * SR)
            if kind == 'AS':   # skurczowy wyrzutowy: narasta-opada, głośny
                m = band(noise(n), 120, 450) * env_t(n, [(t1 + 0.04, 0), (t1 + 0.15, 1), (t2 - 0.04, 0)]) * 1.4
            elif kind == 'MR': # holosystoliczny: plateau
                m = band(noise(n), 150, 500) * env_t(n, [(t1 + 0.03, 0), (t1 + 0.06, 0.9), (t2 - 0.02, 0.9), (t2, 0)])
            elif kind == 'VSD':
                m = band(noise(n), 200, 700) * env_t(n, [(t1 + 0.03, 0), (t1 + 0.06, 1), (t2 - 0.02, 1), (t2, 0)])
            elif kind == 'AR': # wczesnorozkurczowy, decrescendo, dmący
                m = band(noise(n), 250, 900) * env_t(n, [(t2 + 0.04, 0), (t2 + 0.06, 0.8), (t2 + 0.45, 0)])
            elif kind == 'MS': # turkot rozkurczowy + wzmocnienie przedsionkowe
                m = band(noise(n), 40, 130) * 2.2 * env_t(n, [(t2 + 0.1, 0), (t2 + 0.14, 0.8), (t2 + 0.38, 0.4), (t1 + HR - 0.18, 0.4), (t1 + HR - 0.02, 1), (t1 + HR, 0)])
            elif kind == 'TARCIE':
                m = band(noise(n), 100, 900) * env_t(n, [(t1, 0), (t1 + 0.03, .7), (t2, .6), (t2 + .05, 0), (t2 + .2, 0), (t2 + .24, .8), (t2 + .38, 0), (t1 + HR - .1, 0), (t1 + HR - .06, .6), (t1 + HR, 0)]) * (0.6 + 0.4 * np.sin(2 * np.pi * 45 * np.arange(n) / SR))
            elif kind == 'LATE': # późnoskurczowy (wypadanie płatka mitralnego)
                m = band(noise(n), 150, 600) * env_t(n, [(t1 + 0.15, 0), (t2 - 0.03, 0.9), (t2, 0)])
            else: raise ValueError(kind)
            b += 0.55 * m / (np.abs(m).max() + 1e-9) * (0.85 if kind in ('AS', 'VSD') else 0.55)
            if kind == 'AS': pass
    return b, sorted(set(marks))

# ---------- płuca ----------
def oddech(cykle=3, insp=1.5, pauza=0.2, exp=1.9, tl=0.0):
    """zwraca (długość_próbek, lista okien (t_start, t_end, 'wdech'/'wydech'))"""
    L = cykle * (insp + pauza + exp + 0.3) + 0.4; ok = []; t = 0.2
    for c in range(cykle):
        ok.append((t, t + insp, 'wdech')); t += insp + pauza; ok.append((t, t + exp, 'wydech')); t += exp + 0.3
    return int(L * SR), ok
def faza_env(n, ok, a_in, a_ex):
    e = np.zeros(n); t = np.arange(n) / SR
    for s, en, k in ok:
        a = a_in if k == 'wdech' else a_ex; d = en - s
        e += a * np.clip(np.minimum((t - s) / (0.25 * d), (en - t) / (0.35 * d)), 0, 1) * ((t >= s) & (t < en))
    return e
def plucne(rodzaj):
    n, ok = oddech(3); b = np.zeros(n); t = np.arange(n) / SR
    if rodzaj == 'pecherzykowy':
        x = band(noise(n), 80, 800) * faza_env(n, ok, 1.0, 0.35)
    elif rodzaj == 'oskrzelowy':
        n, ok = oddech(3, 1.3, 0.25, 1.4); t = np.arange(n) / SR
        x = band(noise(n), 250, 2200) * faza_env(n, ok, 1.0, 0.95)
    elif rodzaj == 'swisty':
        x = band(noise(n), 100, 900) * faza_env(n, ok, .25, .35)
        for s, en, k in ok:
            if k != 'wydech': continue
            m = (t >= s) & (t < en); tt = t[m] - s; d = en - s
            f1 = 520 + 60 * np.sin(2 * np.pi * 3 * tt) - 90 * tt / d; f2 = 760 - 120 * tt / d
            e = np.clip(np.minimum(tt / 0.15, (d - tt) / 0.4), 0, 1)
            x[m] += 0.55 * e * (np.sin(2 * np.pi * np.cumsum(f1) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f2) / SR) + 0.2 * np.sin(2 * np.pi * np.cumsum(2 * f1) / SR))
    elif rodzaj == 'furczenia':
        x = band(noise(n), 80, 800) * faza_env(n, ok, .5, .6)
        am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 26 * t + 0.6 * np.sin(2 * np.pi * 1.1 * t)))
        saw = sum(np.sin(2 * np.pi * 135 * k * t) / k for k in range(1, 8))
        x += 0.45 * saw * am * faza_env(n, ok, .8, .9) * (0.7 + 0.3 * noise(n) * 0.2)
    elif rodzaj == 'rzezenia-drobne':
        x = band(noise(n), 80, 700) * faza_env(n, ok, .6, .15); 
        for s, en, k in ok:
            if k != 'wdech': continue
            for _ in range(26):
                tc = s + (en - s) * (0.45 + 0.55 * rng.random() ** 0.7)
                add(x, tc, click(0.004, 0.9 * (0.5 + rng.random()), 900, 3500) * 2.2)
    elif rodzaj == 'rzezenia-grube':
        x = band(noise(n), 80, 700) * faza_env(n, ok, .6, .45)
        for s, en, k in ok:
            for _ in range(9 if k == 'wdech' else 5):
                tc = s + (en - s) * (0.05 + 0.8 * rng.random())
                add(x, tc, click(0.018, 1.0 * (0.5 + rng.random()), 120, 900) * 1.6)
    elif rodzaj == 'stridor':
        n, ok = oddech(3, 1.1, 0.3, 1.6); t = np.arange(n) / SR
        x = band(noise(n), 300, 2500) * faza_env(n, ok, .5, .08)
        for s, en, k in ok:
            if k != 'wdech': continue
            m = (t >= s) & (t < en); tt = t[m] - s
            f = 900 + 160 * np.sin(2 * np.pi * 5 * tt)
            x[m] += 0.9 * np.clip(np.minimum(tt / 0.1, (en - s - tt) / 0.2), 0, 1) * (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * np.sin(2 * np.pi * np.cumsum(2 * f) / SR))
    elif rodzaj == 'tarcie-oplucnej':
        x = band(noise(n), 80, 700) * faza_env(n, ok, .3, .25)
        for s, en, k in ok:
            m = (t >= s + 0.15) & (t < en - 0.1)
            x[m] += 1.1 * band(noise(n), 150, 1100)[m] * np.abs(np.sin(2 * np.pi * 14 * t[m] + 4 * rng.random()))**1.5 * 0.9
    else: raise ValueError(rodzaj)
    return x, [(s, k) for s, en, k in ok]

# ---------- jelita ----------
def jelita(rodzaj):
    L = 12; n = L * SR; x = np.zeros(n); marks = []
    if rodzaj == 'norma': times = [0.8, 2.6, 3.4, 5.9, 7.3, 9.4, 10.6]; metal = False
    elif rodzaj == 'nasilona': times = list(np.arange(0.3, 11.5, 0.45) + rng.random(25) * 0.2); metal = True
    else: return x * 0, []
    for tc in times:
        d = 0.08 + rng.random() * 0.12; m = int(d * SR); tt = np.arange(m) / SR
        f = (700 + 600 * rng.random()) if metal else (150 + 250 * rng.random())
        g = np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * tt / d) * np.ones(m)) / SR) * np.exp(-tt / (d / 2)) * (1.1 if metal else 0.9)
        g += 0.6 * band(noise(m * 3), 100, 1500)[:m] * np.exp(-tt / (d / 2.5))
        add(x, tc, g); marks.append((tc, 'ruch'))
    return x, marks[:0]

def zapisz(id_, sygnal, marks, dur=None, tryb='serce'):
    x = sygnal / (np.abs(sygnal).max() + 1e-9) * 0.85
    pcm = (x * 32767).astype('<i2'); w = os.path.join(HERE, '_t.wav')
    with wave.open(w, 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    mp3 = os.path.join(OUT, id_ + '.mp3')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-ac', '1', '-b:a', '40k', mp3], check=True); os.remove(w)
    svg_fala(id_, x, marks, len(x) / SR)
    return os.path.getsize(mp3)

def svg_fala(id_, x, marks, dur):
    W, H = 640, 96; B = 320; mid = H / 2; hi = []
    seg = len(x) // B
    top = [np.abs(x[i * seg:(i + 1) * seg]).max() for i in range(B)]
    pts_u = ' '.join(f'{i * W / B:.1f},{mid - 40 * v:.1f}' for i, v in enumerate(top))
    pts_d = ' '.join(f'{i * W / B:.1f},{mid + 40 * v:.1f}' for i, v in reversed(list(enumerate(top))))
    lab = ''
    for t, l in marks:
        xx = t / dur * W
        lab += f'<text x="{xx:.1f}" y="10" text-anchor="middle" class="wl">{l}</text>'
    s = (f'<svg class="fala" viewBox="0 0 {W} {H}" role="img" aria-label="Wykres fali dźwiękowej" preserveAspectRatio="none">'
         f'<line x1="0" x2="{W}" y1="{mid}" y2="{mid}" class="w0"/><polygon points="{pts_u} {pts_d}" class="wf"/>{lab}'
         f'<line class="ph" x1="0" x2="0" y1="0" y2="{H}"/></svg>')
    open(os.path.join(SVG, f'fala-{id_}.svg'), 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    K = {
     'serce-norma': dict(), 'serce-s3': dict(s3=True), 'serce-s4': dict(s4=True),
     'serce-rozdwojenie-s2': dict(split=0.055), 'serce-stenoza-aortalna': dict(murmur='AS', s2gain=0.45),
     'serce-niedomykalnosc-mitralna': dict(murmur='MR', s1gain=0.6), 'serce-vsd': dict(murmur='VSD'),
     'serce-niedomykalnosc-aortalna': dict(murmur='AR'), 'serce-stenoza-mitralna': dict(murmur='MS', snap=True, s1gain=1.5),
     'serce-wypadanie-platka': dict(mclick=True, murmur='LATE'), 'serce-tarcie-osierdzia': dict(murmur='TARCIE', s1gain=0.5, s2gain=0.5),
    }
    tot = 0
    for k, kw in K.items():
        b, m = serce(**kw); tot += zapisz(k, b, m); print(k)
    for r in ['pecherzykowy', 'oskrzelowy', 'swisty', 'furczenia', 'rzezenia-drobne', 'rzezenia-grube', 'stridor', 'tarcie-oplucnej']:
        x, m = plucne(r); tot += zapisz('pluca-' + r, x, m); print(r)
    for r in ['norma', 'nasilona', 'cisza']:
        x, m = jelita(r)
        if r == 'cisza': x = noise(12 * SR) * 0.004
        tot += zapisz('brzuch-' + r, x, m); print(r)
    print('razem KB', tot // 1024)
