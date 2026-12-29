# Makes the sounds of the test version that no recording was at hand for, into the folder given: python3 make-sounds.py <folder>
# Each is noise and tones shaped in time and pitch (subtractive and additive synthesis). Then normalize them with tools/normalize-sounds.php.
import sys, wave
import numpy as np
from pathlib import Path
RATE = 44100; dice = np.random.default_rng(4)
def time(s): return np.arange(int(s * RATE)) / RATE
def env(t, attack, fall): return np.minimum(1, t / attack) * np.exp(-np.maximum(0, t - attack) / fall)
def noise(t, lo, hi):   # noise whose band slides from lo[0]..hi[0] to lo[1]..hi[1] Hz over the sound
    out, n, hop = np.zeros(len(t) + 2048), 2048, 512; f = np.fft.rfftfreq(n, 1 / RATE); w = np.hanning(n)
    for i in range(0, len(t), hop):
        k = i / len(t); a, b = lo[0] * (lo[1] / lo[0]) ** k, hi[0] * (hi[1] / hi[0]) ** k
        out[i:i + n] += np.fft.irfft(np.fft.rfft(dice.standard_normal(n) * w) * np.exp(-np.maximum(0, np.log2(np.maximum(f, 1) / b)) * 3 - np.maximum(0, np.log2(a / np.maximum(f, 1))) * 3)) * w
    return out[:len(t)] / np.abs(out).max()
def tone(t, a, b=None, fall=None): return np.sin(2 * np.pi * np.cumsum(a * ((b or a) / a) ** (np.minimum(1, t / (fall or t[-1])))) / RATE)
def chime(t, notes, step, fall, parts=((1, 1), (2, .35), (3, .12))): return sum(np.where(t >= i * step, env(np.maximum(0, t - i * step), .004, fall) * sum(g * np.sin(2 * np.pi * f * p * (t - i * step)) for p, g in parts), 0) for i, f in enumerate(notes))
def boom(): t = time(.8); return np.tanh(2 * (tone(t, 150, 38, .25) * env(t, .003, .22) + noise(t, (200, 60), (5000, 300)) * env(t, .002, .13)))
def fire(): t = time(.7); return noise(t, (300, 150), (900, 3000)) * np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - .25) / .13) * (1 + .4 * noise(t, (10, 10), (40, 40)))
def bolt(): t = time(.45); gate = np.repeat(dice.random(len(t) // 400 + 1) > .35, 400)[:len(t)]; return (noise(t, (1500, 800), (9000, 5000)) + .5 * np.sign(tone(t, 180, 70))) * gate * env(t, .002, .13)
def knife(): t = time(.24); return noise(t, (1500, 4500), (4000, 9000)) * np.sin(np.pi * t / t[-1]) ** 2
def swap(): t = time(.3); return noise(t, (250, 700), (700, 1800)) * np.sin(np.pi * t / t[-1]) ** 2
def magic(): t = time(.6); return .6 * tone(t, 420, 1500) * (1 + .5 * np.sin(2 * np.pi * 18 * t)) * np.sin(np.pi * t / t[-1]) + chime(t, [1568, 2093, 2637], .11, .12) * .4
def poison(): t = time(.55); return sum(np.where((t >= s) & (t < s + .09), tone(np.maximum(1e-6, t - s), f, f * 2.2, .08) * np.sin(np.pi * np.clip((t - s) / .09, 0, 1)), 0) for s, f in ((0, 230), (.11, 300), (.19, 190), (.31, 340), (.42, 260)))
def heal(): t = time(.55); return chime(t, [659, 880, 1319], .08, .13)
def grow(): t = time(.35); return tone(t, 130, 300) * env(t, .05, .12) + .3 * tone(t, 260, 600) * env(t, .05, .1)
def boss(): t = time(1.5); return np.tanh(sum(tone(t, f, f * .94) / k for k, f in ((1, 73.4), (1.5, 110), (2, 146.8), (3, 220), (4, 293.7)))) * np.minimum(1, t / .08) * np.exp(-np.maximum(0, t - .7) / .25)
for f in (boom, fire, bolt, knife, swap, magic, poison, heal, grow, boss):
    x = f(); x = np.concatenate([x[:-400], x[-400:] * np.linspace(1, 0, 400)]); x = (x / np.abs(x).max() * .8 * 32767).astype('<i2')
    with wave.open(str(Path(sys.argv[1]) / (f.__name__ + '.wav')), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(x.tobytes())
