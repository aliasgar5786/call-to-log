"""Make clean speech sound like a two-way bus radio: narrow band, 8 kHz, hard compression, static, squelch, dropouts."""
import numpy as np
from scipy import signal


def degrade(x: np.ndarray, sr: int, rng: np.random.Generator, snr_db: float | None = None) -> tuple[np.ndarray, int]:
    x = x.astype(np.float32)
    x = x / (np.abs(x).max() + 1e-9)
    # telephone/radio band 300 to 3000 Hz
    sos = signal.butter(6, [300, 3000], btype="band", fs=sr, output="sos")
    x = signal.sosfilt(sos, x)
    # resample to 8 kHz
    x = signal.resample_poly(x, 8000, sr).astype(np.float32); sr = 8000
    # clip the first 80 to 250 ms (operator keys up late)
    x = x[int(rng.uniform(0.08, 0.25) * sr):]
    # hard compression / overdrive
    x = np.tanh(3.0 * x / (np.abs(x).max() + 1e-9)) * 0.8
    # static at a random SNR
    snr = snr_db if snr_db is not None else rng.uniform(4, 14)
    p = np.mean(x ** 2); noise = rng.normal(0, 1, len(x)).astype(np.float32)
    noise = signal.sosfilt(signal.butter(2, [400, 3400], btype="band", fs=sr, output="sos"), noise)
    noise *= np.sqrt(p / (10 ** (snr / 10)) / (np.mean(noise ** 2) + 1e-12))
    x = x + noise
    # one or two short dropouts (fading)
    for _ in range(rng.integers(0, 3)):
        start = rng.integers(0, max(1, len(x) - sr // 4)); length = int(rng.uniform(0.05, 0.18) * sr)
        x[start:start + length] *= 0.05
    # squelch tail burst
    tail = rng.normal(0, 0.35, int(0.25 * sr)).astype(np.float32)
    x = np.concatenate([x, tail])
    x = x / (np.abs(x).max() + 1e-9) * 0.9
    return x.astype(np.float32), sr
