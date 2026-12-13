"""The mix: the voice first, soft music under it, one sound on the end screen.

Nothing is sampled or downloaded. The bed is a slow pad on four chords with a
few plucked notes, quiet and lowpassed, and it dips wherever the voice speaks.
mux.sh does the final loudness pass, so this only has to be clean and balanced.
"""

import os, sys
import numpy as np

SR = 48000


def _sfx():
    """The toolkit's audio helpers (we run on its .venv, so the library is above it)."""
    lib = os.environ.get('LEMO_LIB') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(sys.executable))))
    path = os.path.join(lib, 'core', 'audio')
    if not os.path.exists(os.path.join(path, 'sfx.py')):
        sys.exit(f'music: cannot find the toolkit audio helpers in {path} (set LEMO_LIB to the library)')
    sys.path.insert(0, path)
    import sfx
    return sfx


sfx = _sfx()

# D major, four bars: D · Bm · G · A — in semitones from A2 (110 Hz)
CHORDS = [(5, 9, 12), (2, 5, 9), (-2, 2, 5), (0, 4, 7)]
BAR = 6.4                      # seconds per chord


def hz(semi): return 110.0 * 2 ** (semi / 12)


def pad(dur, notes, fade):
    """One chord, warm and slow: three notes, two slightly detuned layers, lowpassed."""
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    for n in notes:
        f = hz(n)
        for det, g in ((1.0, 1.0), (1.0015, 0.7), (0.9988, 0.6)):
            x += g * (np.sin(2 * np.pi * f * det * t) + 0.3 * np.sin(4 * np.pi * f * det * t)
                      + 0.12 * np.sin(6 * np.pi * f * det * t))
    x *= 1 + 0.07 * np.sin(2 * np.pi * 0.13 * t)                      # a slow breath
    env = np.clip(np.minimum(t / fade, (dur - t) / fade), 0, 1) ** 1.4
    return sfx.lp(x * env, 820) / 9


def pluck(f, dur=1.9):
    t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1.0), (2, 0.28), (3, 0.1)))
    x *= np.exp(-t / 0.42) * np.minimum(1, t / 0.004)
    return sfx.lp(x, 2600) * 0.25


def chime():
    """The same soft note on every end screen: a low bell, not a ping."""
    d = 2.6
    t = np.arange(int(d * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
            for f, a, tau in ((293.66, 1.0, 1.1), (587.33, 0.5, 0.8), (880.0, 0.22, 0.5), (1174.66, 0.08, 0.3)))
    return sfx.lp(x * np.minimum(1, t / 0.006), 3200) / 1.9


def bed(dur):
    """The music bed, long enough for the whole reel."""
    n = int(dur * SR)
    out = np.zeros(n)
    i = 0
    while i * BAR < dur + BAR:
        ch = CHORDS[i % len(CHORDS)]
        seg = pad(BAR + 2.2, ch, 2.1)                                 # chords overlap, so nothing re-attacks
        at = int(i * BAR * SR)
        end = min(n, at + len(seg))
        if at < n: out[at:end] += seg[:end - at]
        for k, step in ((1.4, 2), (4.1, 0)):                          # two plucked notes a bar, high and sparse
            p = pluck(hz(ch[step] + 12))
            s = int((i * BAR + k) * SR); e = min(n, s + len(p))
            if s < n: out[s:e] += p[:e - s] * (0.9 if step else 0.6)
        i += 1
    return sfx.hp(out, 60) * 0.62


def duck(n, voice, depth=0.68, floor=0.28):
    """A gain curve for the music that dips wherever the voice speaks."""
    env = np.abs(voice)
    env = sfx.lp(env, 8)
    env = env / max(env.max(), 1e-9)
    g = 1 - depth * np.clip(env * 3.2, 0, 1)
    g = np.maximum(g, floor)
    k = int(0.18 * SR)                                                # smooth, so the dip is never heard as a pump
    win = np.hanning(2 * k + 1); win /= win.sum()
    return np.convolve(np.pad(g, k, mode='edge'), win, 'same')[k:k + n]


def mix(voice_wav, dur, end_at, out):
    import soundfile as sf
    v, sr = sf.read(voice_wav, dtype='float32', always_2d=True)
    v = v.mean(1)
    if sr != SR:
        import soxr
        v = soxr.resample(v, sr, SR, quality='HQ')
    n = int(round(dur * SR))
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    v = sfx.hp(v, 85)
    v = sfx.compress(v / max(np.abs(v).max(), 1e-9) * 0.8, thr=0.3, ratio=2.6)
    v *= 0.78 / max(np.abs(v).max(), 1e-9)

    m = bed(dur)[:n] * duck(n, v)
    m *= 0.17 / max(np.abs(m).max(), 1e-9)      # about 19 dB under the voice while it speaks, lifting in the gaps
    c = chime()
    buf = np.zeros((n, 2), dtype=np.float32)
    sfx.add(buf, v, 0.0, 1.0)
    sfx.add(buf, m, 0.0, 1.0, pan=-0.08)
    sfx.add(buf, m, 0.012, 0.9, pan=0.08)                             # a hair of width on the music only
    sfx.add(buf, c, max(0.0, end_at - 0.12), 0.1)
    fade = int(0.9 * SR)                                              # the music lifts in, everything settles out
    buf[:fade] *= np.linspace(0, 1, fade)[:, None] ** 1.5
    buf[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.2
    for ch in range(2): buf[:, ch] = sfx.limit(buf[:, ch], ceil=0.89)
    sf.write(out, buf, SR, subtype='PCM_24')
    print(f'mix: {out} ({dur:.2f}s, voice peak {np.abs(v).max():.2f}, music under it)')
    return out
