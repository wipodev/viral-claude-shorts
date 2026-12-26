"""The sound effects of this video, synthesized (no third-party files) -> sfx.wav, which core/mix.ts mixes with the voice and the music.
   usage: .venv/Scripts/python.exe videos/por-favor/sonidos.py      Times are seconds of the video (the words of words.json)."""
import json
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf8'))
SR, DUR = 48000, W['duration']
OUT = np.zeros((int(DUR * SR) + SR, 2))
R = np.random.default_rng(7)
LOG = []
at = lambda i: W['words'][i]['t0']
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, k: np.minimum(1, t / a) * np.exp(-t * k)
sweep = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)


def noise(d, lo, hi):
    n = int(d * SR)
    f = np.fft.rfftfreq(n, 1 / SR)
    s = np.fft.rfft(R.standard_normal(n)) * (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    x = np.fft.irfft(s, n)
    return x / np.abs(x).max()


def put(name, t0, x, vol, pan=0.0):
    x = x / max(1e-9, np.abs(x).max()) * vol
    n = min(200, len(x) // 4)
    x[-n:] *= np.linspace(1, 0, n)
    i = int(t0 * SR)
    a = (pan + 1) * np.pi / 4
    x = x[:len(OUT) - i]
    OUT[i:i + len(x), 0] += x * np.cos(a) * 1.41
    OUT[i:i + len(x), 1] += x * np.sin(a) * 1.41
    LOG.append((name, t0, len(x) / SR))


def ring(freqs, d, k):
    t = T(d)
    return sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t * k * (1 + 0.25 * i)) / (1 + 0.3 * i) for i, f in enumerate(freqs))


def shatter(d=0.75):
    """A plate breaks: a sharp crack, and pieces that ring and scatter."""
    t = T(d)
    x = 1.1 * noise(d, 1800, 11000) * env(t, 0.001, 26)
    for i in range(16):
        s = 0 if i < 5 else R.uniform(0.02, 0.4)
        p = ring(R.uniform(2200, 7800, 3), d - s, R.uniform(16, 40)) * R.uniform(0.15, 0.4) * (1 - s)
        x[len(x) - len(p):] += p
    return x


def whoosh(d=0.35):
    t = T(d)
    return noise(d, 400, 3500) * np.sin(np.pi * t / d) ** 2


def shimmer(d=0.9):
    t = T(d)
    x = np.zeros_like(t)
    for i, m in enumerate((84, 88, 91, 95, 96, 100)):
        s = int(i * 0.05 * SR)
        f = 440 * 2 ** ((m - 69) / 12)
        x[s:] += ring((f, 2 * f, 3.01 * f), d, 6)[:len(x) - s] * 0.6
    return x


def poof(d=0.6):
    t = T(d)
    return noise(d, 90, 1500) * env(t, 0.012, 9) + 0.7 * sweep(170 * np.exp(-t * 7) + 45) * env(t, 0.004, 9)


def pop(f=520):
    t = T(0.12)
    return sweep(f * (1 + 1.3 * t / 0.12)) * env(t, 0.003, 34)


def squeak(f=900, d=0.17):
    """A rubber duck."""
    t = T(d)
    q = f * (1 + 0.4 * np.sin(np.pi * t / d))
    return np.tanh(2.5 * sweep(q) + 0.8 * sweep(2 * q)) * np.sin(np.pi * t / d) ** 0.6 + 0.1 * noise(d, 1500, 6000) * np.sin(np.pi * t / d)


def thud(d=0.5, f=95, crack=0.5):
    t = T(d)
    return sweep(f * (1 + 1.5 * np.exp(-t * 40))) * env(t, 0.002, 10) + crack * noise(d, 300, 4000) * env(t, 0.001, 32)


def fall(d):
    t = T(d)
    return sweep(1900 - 1250 * t / d + 25 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t / 0.05) * (0.4 + 0.6 * t / d)


def boing(d=0.55):
    t = T(d)
    return np.tanh(1.5 * sweep(210 + 200 * t / d + 75 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 4))) * env(t, 0.004, 5)


def snore(d=0.75):
    t = T(d)
    return noise(d, 90, 750) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * t / d) ** 1.5


def fire(d):
    t = T(d)
    x = 0.45 * noise(d, 300, 5500)
    for _ in range(int(d * 26)):
        s = int(R.uniform(0, d - 0.03) * SR)
        c = noise(0.02, 1200, 9000) * env(T(0.02), 0.0005, 180)
        x[s:s + len(c)] += c * R.uniform(0.4, 1)
    return x * np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.35)


def crickets(d):
    t = T(d)
    return np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 26 * t) > 0) * ((t % 0.4) < 0.2)


def stone(d=0.85):
    """It turns to stone: a low grind that ends in a crack."""
    t = T(d)
    return noise(d, 60, 900) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 19 * t))) * np.minimum(1, t / 0.03) * np.exp(-t * 3) + 0.9 * thud(d, 70, 0.9)


def horn(f0, f1, d):
    t = T(d)
    q = np.linspace(f0, f1, len(t)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t))
    return np.tanh(2 * sweep(q)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06)


# ---- the score: the same action always sounds the same
put('golpe del aviso', at(4), thud(0.4, 120, 0.3), 0.32)
put('campanita de la puerta', at(25) + 0.05, ring((2093, 2637, 4186), 0.9, 5), 0.2, -0.2)
put('globo', at(41), pop(), 0.35, -0.2)
put('platos al aire', at(45) - 0.05, whoosh(0.4), 0.3, 0.2)
crash = np.zeros(int(1.0 * SR))
for dt, v in ((0, 0.8), (0.07, 1.0), (0.14, 0.8), (0.2, 0.6)):       # as each plate lands in the picture
    x, k = shatter(), int(dt * SR)
    crash[k:k + len(x)] += x / np.abs(x).max() * v
crash[:int(0.3 * SR)] += 0.5 * thud(0.3, 160, 0.6)
put('platos rotos', at(45) + 0.6, np.tanh(3.2 * crash), 0.62, 0.15)
put('arroz quemado', at(49), fire(1.45), 0.32, 0.2)
put('grillos', at(60) + 0.25, crickets(0.6), 0.1)
put('nube', at(66), poof(0.5), 0.35)
put('magia', at(74), shimmer(), 0.26, 0.3)
put('pato gigante', at(74) + 0.08, squeak(480, 0.32), 0.38, 0.3)
put('magia', at(76), shimmer(), 0.26)
for i in range(7):
    put('patos', at(77) + 0.1 + 0.12 * i, squeak(850 + 90 * ((i * 3) % 5), 0.12), 0.24, (-0.6, 0.1, -0.5, 0.2, 0.7, -0.2, 0.5)[i])
put('silbido del hielo', at(92) - 0.72, fall(0.7), 0.2)
put('hielo', at(92), thud(0.6, 85, 0.8), 0.8)
put('hielo', at(92) + 0.01, shatter(0.5), 0.3)
put('sale el genio', at(107), poof(0.7), 0.55, 0.3)
put('magia', at(107) + 0.04, shimmer(), 0.28, 0.3)
put('trompetilla', at(111), horn(330, 300, 0.22), 0.15, 0.3)
put('ronquido', at(116) - 0.15, snore(), 0.34, 0.2)
put('ronquido', at(121) - 0.05, snore(0.6), 0.28, 0.2)
put('globo', at(119), pop(), 0.35, -0.2)
put('despierta', at(125), boing(), 0.42, 0.2)
put('magia', at(127), shimmer(), 0.28, 0.2)
put('magia', at(142), shimmer(0.6), 0.24, -0.2)
put('piedra', at(142) + 0.07, stone(), 0.62, -0.2)
put('cae el aviso', at(149) - 0.38, whoosh(0.38), 0.26)
put('cae el aviso', at(149), thud(0.5, 80, 0.8), 0.72)
for i in range(7):
    put('pasos', at(154) + 0.12 + 0.1 * i, thud(0.12, 130, 0.8), 0.24, -0.5 if i % 2 else 0.5)
put('giro del genio', at(170) + 0.1, whoosh(0.5), 0.28, 0.3)
put('cambia', at(174), poof(0.7), 0.55, 0.3)
put('magia', at(174) + 0.04, shimmer(), 0.26, 0.3)
put('genio tonto', at(177), boing(0.5), 0.36, 0.2)
for i in range(5):
    put('patos', at(178) + 0.05 + 0.08 * i, squeak(850 + 90 * ((i * 3) % 5), 0.11), 0.22, (-0.6, 0.0, 0.3, -0.5, 0.6)[i])
put('palmada en la cara', at(179) + 0.2, thud(0.14, 210, 1.2), 0.42, -0.2)

OUT = OUT[:int(DUR * SR)]
OUT[-2400:] *= np.linspace(1, 0, 2400)[:, None]
with wave.open(os.path.join(HERE, 'sfx.wav'), 'wb') as f:
    f.setnchannels(2), f.setsampwidth(2), f.setframerate(SR)
    f.writeframes((np.clip(OUT, -1, 1) * 32767).astype('<i2').tobytes())
print('sfx.wav: %d sounds, peak %.2f' % (len(LOG), np.abs(OUT).max()))
for n, t, d in LOG:
    print('  %6.2f  %.2f s  %s' % (t, d, n))
