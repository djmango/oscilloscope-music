"""Synthesis primitives: signals and envelopes that become scope traces."""
import math

import numpy as np

SR = 44100


def freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def glyph(f, r, phi, dur, harm=0.28):
    """Closed Lissajous glyph: x=sin(wt)+harm*sin(2wt), y=sin(r*wt+phi).

    The integer ratio r makes the curve close in one period, so the trace
    retraces itself instead of smearing. This is the core of oscilloscope
    music: every note's shape IS its waveform.
    """
    tt = np.arange(int(dur * SR)) / SR
    w = 2 * np.pi * f
    x = np.sin(w * tt) + harm * np.sin(2 * w * tt + 0.5)
    y = np.sin(r * w * tt + phi) + harm * np.sin(2 * r * w * tt + 1.2)
    x /= max(1e-9, np.max(np.abs(x)))
    y /= max(1e-9, np.max(np.abs(y)))
    return x, y


def env(dur, decay):
    tt = np.arange(int(dur * SR)) / SR
    return np.exp(-decay * tt)


def env_ar(dur, a=0.012, r=0.10):
    tt = np.arange(int(dur * SR)) / SR
    e = np.ones_like(tt)
    ai = int(a * SR)
    ri = int(r * SR)
    e[:ai] = np.linspace(0, 1, min(ai, len(e)))
    e[-ri:] *= np.linspace(1, 0, min(ri, len(e)))
    return e


def kick_sig(rng):
    """Phase-quadrature shrinking circle: draws a circle collapsing inward."""
    dur = 0.22
    tt = np.arange(int(dur * SR)) / SR
    f = 52 * np.exp(-tt * 16) + 26
    ph = 2 * np.pi * np.cumsum(f) / SR
    kx = np.sin(ph) * np.exp(-tt * 11)
    ky = np.cos(ph) * np.exp(-tt * 11)
    kx /= max(1e-9, np.max(np.abs(kx)))
    ky /= max(1e-9, np.max(np.abs(ky)))
    return kx, ky


def snare_sig(rng):
    """Independent noise on X and Y: a fuzzy blob instead of a line."""
    dur = 0.10
    n = int(dur * SR)
    t_ = np.arange(n) / SR
    n1 = rng.standard_normal(n) * np.exp(-t_ * 42)
    n2 = rng.standard_normal(n) * np.exp(-t_ * 42)
    n1 += np.sin(2 * np.pi * 190 * t_) * np.exp(-t_ * 26) * 0.6
    n2 += np.sin(2 * np.pi * 190 * t_ + 1.3) * np.exp(-t_ * 26) * 0.6
    n1 /= max(1e-9, np.max(np.abs(n1)))
    n2 /= max(1e-9, np.max(np.abs(n2)))
    return n1, n2


def hat_sig(rng, open_=False):
    dur = 0.06 if not open_ else 0.16
    n = int(dur * SR)
    h = rng.standard_normal(n) * np.exp(
        -np.linspace(0, dur, n) * (60 if not open_ else 30)
    )
    h /= max(1e-9, np.max(np.abs(h)))
    return h, h * 0.96


def rotate(x, y, theta):
    c, s = math.cos(theta), math.sin(theta)
    return x * c - y * s, x * s + y * c