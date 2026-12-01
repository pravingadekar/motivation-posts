"""Small original sound effects + audio decode helper (numpy, 44.1 kHz mono floats)."""
import subprocess

import numpy as np

SR = 44100


def decode(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def pop(dur=0.09, f0=900):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * (f0 + 600 * t / dur) * t) * np.exp(-t * 45) * 0.35


def whoosh(dur=0.5):
    n = int(dur * SR)
    noise = np.convolve(np.random.default_rng(3).standard_normal(n), np.ones(40) / 40, "same")
    return noise * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.5


def ding():
    t = np.arange(int(0.6 * SR)) / SR
    return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 1980 * t)) * np.exp(-t * 7) * 0.18


def buzz(dur=0.32):
    """Phone vibration burst (low buzzy hum with a soft attack)."""
    t = np.arange(int(dur * SR)) / SR
    tone = np.sign(np.sin(2 * np.pi * 160 * t)) * 0.5 + np.sin(2 * np.pi * 320 * t) * 0.3
    env = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.04)
    return np.convolve(tone * env, np.ones(12) / 12, "same") * 0.22


def ting():
    """Soft two-note message chime (rising)."""
    out = []
    for f in (988, 1319):
        t = np.arange(int(0.16 * SR)) / SR
        out.append((np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 18) * 0.2)
    return np.concatenate(out)


def boom(dur=1.4):
    """Low cinematic hit: falling sub sine + a short noise thump."""
    t = np.arange(int(dur * SR)) / SR
    f = 38 + 50 * np.exp(-t * 9)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    n = np.random.default_rng(5).standard_normal(t.size) * np.exp(-t * 30)
    n = np.convolve(n, np.ones(60) / 60, "same")
    return (sub * 0.6 + n * 0.5) * 0.7


def riser(dur=1.0):
    """Rising airy swell that ends right on the hit."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    noise = np.random.default_rng(9).standard_normal(n)
    k = np.convolve(noise, np.ones(25) / 25, "same") - np.convolve(noise, np.ones(160) / 160, "same")
    tone = np.sin(2 * np.pi * np.cumsum(220 + 440 * (t / dur) ** 2) / SR) * 0.15
    return (k * 0.6 + tone) * (t / dur) ** 2.2 * 0.45
