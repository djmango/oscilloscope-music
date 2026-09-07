"""Composition: a full song in A minor, 100 BPM, ~106 seconds.

The signature move (from Jerobeam Fenderson's oscilloscope music): every
scale degree has its own Lissajous glyph, so the melody reads as a sentence
of distinct shapes. Voices are placed in different screen regions via DC
offsets and returned per-voice so the renderer can color them.

Layout on screen (scope Y grows downward, R channel positive = down):
  pads    upper-left   (green)
  bass    lower-right  (blue)
  melody  center       (amber)
  drums   center       (white)
"""
import math

import numpy as np

from .synth import SR, freq, glyph, env, env_ar, kick_sig, snare_sig, hat_sig

BPM = 100.0
BEAT = 60.0 / BPM
NMAX = int(112 * SR) + SR
VOICES = ("pad", "bass", "mel", "drum")

rng = np.random.default_rng(11)

# glyph alphabet: one closed curve per scale degree (ratio r, phase phi)
GLYPH = {
    0: (1, math.pi / 2),   # A  circle
    1: (1, math.pi / 3),   # B  lens
    2: (2, 0.0),           # C  heart / fig-8
    3: (3, math.pi / 2),   # D  3-fold flower
    4: (2, math.pi / 2),   # E  bow-tie
    5: (4, math.pi / 2),   # F  4-petal
    6: (3, 0.0),           # G  3-fold alt
    7: (1, 0.0),           # A' diagonal
}
# semitone offset -> degree index in A natural minor (root = midi 57)
_SEMIS = {0: 0, 2: 1, 3: 2, 5: 3, 7: 4, 8: 5, 10: 6}


def deg(midi, root=57):
    return _SEMIS.get((midi - root) % 12, 7)


def _addv(L, R, voice, x, y, start_s, dur_s, amp=1.0, dx=0.0, dy=0.0):
    i0 = int(start_s * SR)
    i1 = min(i0 + int(dur_s * SR), NMAX)
    if i1 <= i0:
        return
    n = i1 - i0
    L[voice][i0:i1] += x[:n] * amp + dx
    R[voice][i0:i1] += y[:n] * amp + dy


def mel_note(L, R, midi, start, dur, vel=1.0):
    f = freq(midi)
    r, phi = GLYPH[deg(midi)]
    x, y = glyph(f, r, phi, dur + 0.08)
    e = env_ar(dur + 0.08, 0.012, 0.10)
    _addv(L, R, "mel", x * e, y * e, start, dur + 0.08, 0.36 * vel)


def pad_chord(L, R, midis, start, dur, vel=1.0, octave=0):
    for m in midis:
        f = freq(m + 12 * octave)
        x, y = glyph(f, 1, math.pi / 2, dur + 0.15, harm=0.12)
        e = env_ar(dur + 0.15, 0.05, 0.18)
        _addv(L, R, "pad", x * e, y * e, start, dur + 0.15, 0.24 * vel,
              dx=-0.36, dy=-0.28)


def bass_note(L, R, midi, start, dur, vel=1.0):
    f = freq(midi)
    x, y = glyph(f, 2, math.pi / 2, dur + 0.05, harm=0.1)
    e = env_ar(dur + 0.05, 0.008, 0.12)
    _addv(L, R, "bass", x * e, y * e, start, dur + 0.05, 0.30 * vel,
          dx=0.34, dy=0.30)


def kick(L, R, start, vel=1.0):
    kx, ky = kick_sig(rng)
    _addv(L, R, "drum", kx, ky, start, 0.22, 0.42 * vel)


def snare(L, R, start, vel=1.0):
    n1, n2 = snare_sig(rng)
    _addv(L, R, "drum", n1, n2, start, 0.10, 0.30 * vel)


def hat(L, R, start, vel=1.0, open_=False):
    h1, h2 = hat_sig(rng, open_)
    dur = 0.06 if not open_ else 0.16
    _addv(L, R, "drum", h1, h2, start, dur, 0.10 * vel)


CH: "dict[str, dict[str, int | list[int]]]" = {
    "Am": dict(bass=45, pad=[57, 60, 64]),
    "F":  dict(bass=41, pad=[53, 57, 60]),
    "C":  dict(bass=36, pad=[48, 52, 55]),
    "G":  dict(bass=43, pad=[55, 59, 62]),
    "Em": dict(bass=40, pad=[52, 55, 59]),
}


def render_bars(L, R, bars, start_bar, drums=(0, (), 0), pad_oct=0,
                pad_vel=1.0, bass_on=True):
    bar_s = start_bar * 4 * BEAT
    kickmask, snare_beats, hats = drums
    for bi, cname in enumerate(bars):
        ch = CH[cname]
        b0 = bar_s + bi * 4 * BEAT
        pad_chord(L, R, ch["pad"], b0, 4 * BEAT, vel=pad_vel, octave=pad_oct)
        if pad_oct == 1:
            pad_chord(L, R, ch["pad"], b0, 4 * BEAT, vel=0.6 * pad_vel, octave=0)
        if bass_on:
            pat = [ch["bass"], ch["bass"], int(ch["bass"]) + 7, ch["bass"]]
            for i, m in enumerate(pat):
                bass_note(L, R, m, b0 + i * BEAT, BEAT * 0.9, vel=1.0)
        for i in range(4):
            if kickmask & (1 << i):
                kick(L, R, b0 + i * BEAT, vel=0.9 if i % 2 == 0 else 0.7)
        for i in snare_beats:
            snare(L, R, b0 + i * BEAT, vel=0.9)
        if hats:
            for i in range(4):
                hat(L, R, b0 + i * BEAT + BEAT / 2, vel=0.8)


MEL_V1 = [
    (0, 69, 1.0, 1.0), (1, 76, 0.5, 0.8), (1.5, 72, 0.5, 0.85), (2, 69, 2.0, 0.9),
    (4, 69, 1.0, 0.9), (5, 77, 0.5, 0.8), (5.5, 72, 0.5, 0.85), (6, 69, 1.5, 0.9),
    (7.5, 67, 0.5, 0.7),
    (8, 76, 1.0, 0.9), (9, 74, 0.5, 0.8), (9.5, 72, 0.5, 0.85), (10, 71, 1.0, 0.85),
    (11, 69, 1.0, 0.8),
    (12, 71, 1.0, 0.85), (13, 74, 0.5, 0.8), (13.5, 67, 0.5, 0.8), (14, 69, 2.0, 0.95),
]
MEL_V2 = [
    (0, 69, 1.5, 0.95), (1.5, 72, 0.5, 0.85), (2, 76, 1.0, 0.9), (3, 74, 1.0, 0.8),
    (4, 69, 1.0, 0.85), (5, 77, 1.0, 0.9), (6, 79, 1.0, 0.65), (7, 77, 1.0, 0.8),
    (8, 76, 1.0, 0.9), (9, 79, 0.5, 0.85), (9.5, 77, 0.5, 0.8), (10, 76, 1.0, 0.9),
    (11, 72, 1.0, 0.8),
    (12, 74, 1.0, 0.8), (13, 76, 0.5, 0.8), (13.5, 79, 0.5, 0.75), (14, 81, 2.0, 0.9),
]
MEL_CH = [
    (0, 72, 1.0, 1.0), (1, 77, 0.5, 0.95), (1.5, 79, 0.5, 0.95), (2, 81, 1.0, 1.0),
    (3, 79, 1.0, 0.85),
    (4, 76, 0.5, 0.95), (4.5, 77, 0.5, 0.9), (5, 79, 1.0, 1.0), (6, 74, 1.0, 0.9),
    (7, 71, 1.0, 0.8),
    (8, 72, 0.5, 0.95), (8.5, 76, 0.5, 0.95), (9, 81, 1.0, 1.0), (10, 79, 0.5, 0.9),
    (10.5, 76, 0.5, 0.9), (11, 72, 1.0, 0.85),
    (12, 74, 0.5, 0.9), (12.5, 76, 0.5, 0.9), (13, 71, 1.0, 0.9), (14, 69, 2.0, 1.0),
]
MEL_BD = [
    (0, 69, 2.0, 0.9), (2, 72, 2.0, 0.85),
    (4, 71, 2.0, 0.9), (6, 74, 2.0, 0.8),
    (8, 72, 1.0, 0.85), (9, 69, 1.0, 0.8), (10, 64, 2.0, 0.85),
    (12, 62, 1.0, 0.8), (13, 67, 1.0, 0.85), (14, 71, 2.0, 0.9),
]


def play_melody(L, R, mel, section_bar, beat_off=0.0):
    b0 = section_bar * 4 * BEAT + beat_off
    for (bt, m, d, v) in mel:
        mel_note(L, R, m, b0 + bt * BEAT, d * BEAT, vel=v)


def build_song():
    """Compose the song into per-voice stereo buffers. Returns (L, R, dur_s)."""
    L = {v: np.zeros(NMAX) for v in VOICES}
    R = {v: np.zeros(NMAX) for v in VOICES}

    # Intro: pads only (bars 0-3)
    render_bars(L, R, ["Am", "F", "C", "G"], 0, drums=(0, (), 0),
                pad_oct=1, pad_vel=0.72, bass_on=False)
    # Verse 1 (bars 4-11)
    render_bars(L, R, ["Am", "F", "C", "G"] * 2, 4, drums=(0b0101, (), 1))
    play_melody(L, R, MEL_V1, 4)
    # Chorus 1 (bars 12-19)
    render_bars(L, R, ["F", "G", "Am", "Em"] * 2, 12,
                drums=(0b1111, (1, 3), 1), pad_oct=1)
    play_melody(L, R, MEL_CH, 12)
    # Verse 2 (bars 20-27)
    render_bars(L, R, ["Am", "F", "C", "G"] * 2, 20, drums=(0b0101, (), 1))
    play_melody(L, R, MEL_V2, 20)
    # Bridge (bars 28-31)
    render_bars(L, R, ["Am", "Em", "F", "G"], 28, drums=(0, (), 0),
                pad_oct=1, pad_vel=0.8)
    play_melody(L, R, MEL_BD, 28)
    # Chorus 2 (bars 32-39) + octave sparkles
    render_bars(L, R, ["F", "G", "Am", "Em"] * 2, 32,
                drums=(0b1111, (1, 3), 1), pad_oct=1, pad_vel=1.0)
    play_melody(L, R, MEL_CH, 32)
    for bar in range(8):
        ch = CH[["F", "G", "Am", "Em"][bar % 4]]
        b0 = (32 + bar) * 4 * BEAT
        for i in range(4):
            m = ch["pad"][i % 3] + 24
            if bar % 2 == 0:
                mel_note(L, R, m, b0 + i * BEAT + BEAT / 2, BEAT * 0.45, vel=0.35)
    # Outro (bars 40-43): Am swelling, then one long final circle
    for bar in range(4):
        b0 = (40 + bar) * 4 * BEAT
        pad_chord(L, R, CH["Am"]["pad"], b0, 4 * BEAT, vel=0.5 - bar * 0.1, octave=1)
    x, y = glyph(freq(45), 1, math.pi / 2, 8.0, harm=0.08)
    e = env(8.0, 0.55)
    _addv(L, R, "pad", x * e, y * e, 40 * 4 * BEAT, 8.0, 0.22, dx=-0.36, dy=-0.28)

    dur_s = 44 * 4 * BEAT
    n = int(dur_s * SR)
    for v in VOICES:
        L[v] = L[v][:n]
        R[v] = R[v][:n]
    return L, R, dur_s