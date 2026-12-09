#!/usr/bin/env python3
"""Makes the game's soft sounds (bells, marimba, chimes: additive synthesis, the standard way to make bell tones) into
art/sounds/, then brings them to -16 LUFS with tools/normalize-sounds.php. The button click is the shared Architects click.
Run: python3 tools/make-sounds.py"""
import pathlib, shutil, subprocess, tempfile, numpy as np
from scipy.io import wavfile

RATE = 44100
here = pathlib.Path(__file__).resolve().parent.parent
root = here.parent.parent
out = here / 'art' / 'sounds'

def t(sec): return np.arange(int(RATE * sec)) / RATE
def note(n): return 440 * 2 ** ((n - 69) / 12)   # MIDI note number to Hz

def bell(freq, sec, decay=3.0, partials=((1, 1), (2.0, 0.35), (3.0, 0.12), (4.2, 0.06))):
    x = t(sec); y = sum(a * np.sin(2 * np.pi * freq * m * x) * np.exp(-decay * m * x) for m, a in partials)
    return y * np.minimum(1, x / 0.004)   # a soft start, no click

def marimba(freq, sec=0.35): return bell(freq, sec, decay=9, partials=((1, 1), (4.0, 0.25), (10, 0.04)))

def mix(*parts):   # (start s, signal)
    n = max(int(s * RATE) + len(p) for s, p in parts); y = np.zeros(n)
    for s, p in parts: i = int(s * RATE); y[i:i + len(p)] += p
    return y

def whoosh(sec, f0, f1):   # soft noise swept through a band, fading in and out
    x = t(sec); noise = np.random.default_rng(3).standard_normal(len(x))
    spec = np.fft.rfft(noise); freqs = np.fft.rfftfreq(len(x), 1 / RATE)
    centre = (f0 + f1) / 2; spec *= np.exp(-((freqs - centre) / (abs(f1 - f0) / 2 + 200)) ** 2)
    return np.fft.irfft(spec, len(x)) * np.sin(np.pi * x / sec) ** 2

def blip(f0, f1, sec):   # one bubble pop: a quick upward sine chirp (the classic made bubble sound)
    x = t(sec); f = f0 * (f1 / f0) ** (x / sec)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-x * 30) * np.minimum(1, x / 0.002)

def fizz():   # a cheerful pop, then soda fizz: little bubble pops of random pitch over a soft sparkle
    rng = np.random.default_rng(7)
    pops = [(rng.uniform(0.05, 0.5), blip(rng.uniform(900, 1600), rng.uniform(2200, 3600), 0.06) * rng.uniform(0.15, 0.35)) for _ in range(14)]
    return mix((0, blip(500, 1400, 0.09)), (0.02, bell(note(91), 0.5, 7) * 0.25), *pops)

SOUNDS = {
    'tick':  marimba(note(72)),                                                         # a tile joins the line (pitch rises in the game)
    'melt':  fizz(),                                                                     # tiles pop and fizz away
    'gold':  mix(*[(i * 0.07, bell(note(n), 0.9, 3) * 0.6) for i, n in enumerate((79, 83, 86, 91, 95))]),   # a whole row turns golden
    'gem':   mix((0, bell(note(100), 0.8, 4, ((1, 1), (2.76, 0.4), (5.4, 0.15)))), (0.05, bell(note(103), 0.8, 4) * 0.5)),        # gems appear
    'reset': mix((0, whoosh(0.6, 800, 4000) * 0.6), (0.35, bell(note(88), 0.7, 4) * 0.5), (0.45, bell(note(93), 0.7, 4) * 0.4)),  # a new board falls in
    'light': bell(note(76), 0.4, 6, ((1, 1), (2, 0.2))),                                # a start light
    'go':    mix((0, bell(note(83), 0.8, 3)), (0, bell(note(88), 0.8, 3) * 0.6)),      # the race starts
    'pay':   mix((0, marimba(note(79))), (0.1, marimba(note(84))), (0.2, bell(note(91), 0.6, 5) * 0.6)),   # an obstacle is given what it wants
    'thud':  mix((0, blip(160, 70, 0.25) * 0.9), (0, marimba(note(48), 0.3) * 0.5)),       # the hoe drops onto the path (a soft knock)
    'win':   mix(*[(i * 0.13, bell(note(n), 1.2, 2.5) * 0.7) for i, n in enumerate((72, 76, 79, 84, 88))], (0.65, bell(note(91), 1.4, 2) * 0.5)),
    'lose':  mix((0, marimba(note(67), 0.6)), (0.22, marimba(note(64), 0.8))),
}

def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for name, y in SOUNDS.items():
            y = y / np.max(np.abs(y)) * 0.8
            wavfile.write(tmp / (name + '.wav'), RATE, (y * 32767).astype(np.int16))
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp / (name + '.wav')), '-b:a', '128k', str(tmp / (name + '.mp3'))], check=True)
            (tmp / (name + '.wav')).unlink()
        shutil.copy(root / 'games' / 'arxitektones-tou-arxaiou-kosmou' / 'src' / 'sounds' / 'button-click.mp3', tmp / 'click.mp3')
        subprocess.run(['php', str(root / 'tools' / 'normalize-sounds.php'), str(tmp), str(tmp / 'normalized')], check=True, stdout=subprocess.DEVNULL)
        if out.exists(): shutil.rmtree(out)
        shutil.copytree(tmp / 'normalized', out)
    print('made', len(list(out.glob('*.mp3'))), 'sounds')

if __name__ == '__main__': main()
