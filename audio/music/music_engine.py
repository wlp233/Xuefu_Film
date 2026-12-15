"""music_engine.py - offline instruments, samples, and DSP for "Xuefu Morning" (48 s, 120 BPM).

Everything here is deterministic and runs at 48 kHz stereo.  External samples:
  * Salamander Grand Piano V3 (Alexander Holm, CC BY 3.0) - grand piano
  * VSCO 2 Community Edition (Versilian Studios, CC0 1.0)  - string sections, glock, cymbal
Native Python/NumPy synthesis is used for xiao, Nanyin-style pipa, electronic drums, bass and pads.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEPS = HERE / "_pydeps"
if DEPS.exists() and str(DEPS) not in sys.path:
    sys.path.insert(0, str(DEPS))

import numpy as np
import soundfile as sf
from scipy import signal

# ----------------------------------------------------------------------------
# Globals / timing
# ----------------------------------------------------------------------------
SR = 48000
BPM = 120.0
BEAT = 60.0 / BPM          # 0.5 s
BAR = 4.0 * BEAT           # 2.0 s
DURATION = 48.0
N = int(round(DURATION * SR))
TWO_PI = 2.0 * np.pi

SOURCES = HERE / "_sources"
SALAMANDER = SOURCES / "salamander"
VSCO = SOURCES / "vsco"


# ----------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------
def db(x: float) -> float:
    """Decibels -> linear gain."""
    return float(10.0 ** (x / 20.0))


def to_db(x):
    return 20.0 * np.log10(np.maximum(np.abs(x), 1e-12))


def hz(m: float) -> float:
    """MIDI note number -> frequency (A4 = 440 Hz)."""
    return 440.0 * 2.0 ** ((m - 69.0) / 12.0)


_PC = {"C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4, "F": 5, "F#": 6,
       "GB": 6, "G": 7, "G#": 8, "AB": 8, "A": 9, "A#": 10, "BB": 10, "B": 11}


def note_to_midi(name) -> int:
    """'F#4' / 'Bb3' -> MIDI int. Integers pass through."""
    if isinstance(name, (int, np.integer)):
        return int(name)
    s = name.strip().upper()
    if len(s) >= 2 and s[1] in "#B":
        pc, octv = _PC[s[:2]], int(s[2:])
    else:
        pc, octv = _PC[s[0]], int(s[1:])
    return 12 * (octv + 1) + pc


def beat_to_sec(beat: float) -> float:
    return float(beat) * BEAT


def bar_beat(bar: int, beat: float = 0.0) -> float:
    """Global beat index for bar (1-based) and local beat (0-based)."""
    return ((bar - 1) * 4.0 + beat) * BEAT


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def pan_gains(pan: float):
    """Constant-power pan, pan in [-1, 1]."""
    p = float(np.clip(pan, -1.0, 1.0))
    ang = (p + 1.0) * np.pi / 4.0
    return float(np.cos(ang)), float(np.sin(ang))


def stereo_balance(x: np.ndarray, pan: float) -> np.ndarray:
    """Balance a stereo signal without collapsing the centre."""
    p = float(np.clip(pan, -1.0, 1.0))
    y = x.copy()
    if p > 0:
        y[:, 0] *= (1.0 - p)
    elif p < 0:
        y[:, 1] *= (1.0 + p)
    return y


def env_fade(x, fade_in=0.0, fade_out=0.0, power=1.0):
    """In-place-safe cosine fade at both ends (works for mono or stereo)."""
    y = np.array(x, dtype=np.float64, copy=True)
    n = len(y)
    ni = min(n, max(0, int(round(fade_in * SR))))
    no = min(n, max(0, int(round(fade_out * SR))))
    if ni > 0:
        c = (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, ni))) ** power
        y[:ni] *= c[:, None] if y.ndim == 2 else c
    if no > 0:
        c = (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, no))) ** power
        y[-no:] *= c[:, None] if y.ndim == 2 else c
    return y


def butter_filt(x, kind, cutoff, order=2, sr=SR, axis=0):
    sos = signal.butter(order, cutoff, btype=kind, fs=sr, output="sos")
    return signal.sosfilt(sos, x, axis=axis)


def lowpass(x, cutoff, order=2, sr=SR):
    return butter_filt(x, "lowpass", cutoff, order, sr)


def highpass(x, cutoff, order=2, sr=SR):
    return butter_filt(x, "highpass", cutoff, order, sr)


def bandpass(x, lo, hi, order=2, sr=SR):
    return butter_filt(x, "bandpass", [lo, hi], order, sr)


def peaking_eq(x, freq, gain_db, q=1.0, sr=SR):
    """RBJ peaking biquad, zero-phase-safe (causal filter, applied along axis 0)."""
    A = 10.0 ** (gain_db / 40.0)
    w0 = TWO_PI * freq / sr
    alpha = np.sin(w0) / (2.0 * q)
    b0 = 1.0 + alpha * A
    b1 = -2.0 * np.cos(w0)
    b2 = 1.0 - alpha * A
    a0 = 1.0 + alpha / A
    a1 = -2.0 * np.cos(w0)
    a2 = 1.0 - alpha / A
    b = np.array([b0, b1, b2]) / a0
    a = np.array([1.0, a1 / a0, a2 / a0])
    return signal.lfilter(b, a, x, axis=0)


def shelf_eq(x, freq, gain_db, kind="high", q=0.707, sr=SR):
    """RBJ low/high shelf."""
    A = 10.0 ** (gain_db / 40.0)
    w0 = TWO_PI * freq / sr
    cw, sw = np.cos(w0), np.sin(w0)
    alpha = sw / (2.0 * q)
    if kind == "high":
        b0 = A * ((A + 1) + (A - 1) * cw + 2 * np.sqrt(A) * alpha)
        b1 = -2 * A * ((A - 1) + (A + 1) * cw)
        b2 = A * ((A + 1) + (A - 1) * cw - 2 * np.sqrt(A) * alpha)
        a0 = (A + 1) - (A - 1) * cw + 2 * np.sqrt(A) * alpha
        a1 = 2 * ((A - 1) - (A + 1) * cw)
        a2 = (A + 1) - (A - 1) * cw - 2 * np.sqrt(A) * alpha
    else:
        b0 = A * ((A + 1) - (A - 1) * cw + 2 * np.sqrt(A) * alpha)
        b1 = 2 * A * ((A - 1) - (A + 1) * cw)
        b2 = A * ((A + 1) - (A - 1) * cw - 2 * np.sqrt(A) * alpha)
        a0 = (A + 1) + (A - 1) * cw + 2 * np.sqrt(A) * alpha
        a1 = -2 * ((A - 1) + (A + 1) * cw)
        a2 = (A + 1) + (A - 1) * cw - 2 * np.sqrt(A) * alpha
    b = np.array([b0, b1, b2]) / a0
    a = np.array([1.0, a1 / a0, a2 / a0])
    return signal.lfilter(b, a, x, axis=0)


def add_signal(bus: np.ndarray, sig, t_sec: float, gain: float = 1.0, pan: float = 0.0):
    """Mix mono or stereo sig into stereo bus at t_sec. Caller applies humanization."""
    i0 = int(round(t_sec * SR))
    if sig is None or len(sig) == 0:
        return
    n = len(sig)
    if i0 < 0:
        sig = sig[-i0:]
        n = len(sig)
        i0 = 0
    if i0 >= N or n <= 0:
        return
    take = min(n, N - i0)
    s = sig[:take]
    if s.ndim == 1:
        gl, gr = pan_gains(pan)
        bus[i0:i0 + take, 0] += s * (gain * gl)
        bus[i0:i0 + take, 1] += s * (gain * gr)
    else:
        s = stereo_balance(s[:take], pan)
        if s.shape[1] == 1:
            s = np.repeat(s, 2, axis=1)
        bus[i0:i0 + take, :] += s * gain


def new_bus() -> np.ndarray:
    return np.zeros((N, 2), dtype=np.float64)


# ----------------------------------------------------------------------------
# Audio loading / resampling
# ----------------------------------------------------------------------------
_CACHE = {}


def load_audio(path, target_sr=SR) -> np.ndarray:
    key = (str(path), target_sr)
    if key in _CACHE:
        return _CACHE[key]
    x, sr = sf.read(str(path), always_2d=True, dtype="float64")
    if x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    if sr != target_sr:
        frac = Fraction(target_sr, sr)
        x = signal.resample_poly(x, frac.numerator, frac.denominator, axis=0)
    _CACHE[key] = x
    return x


def pitch_shift(sig: np.ndarray, ratio: float) -> np.ndarray:
    """High-quality band-limited resampling. ratio = target_freq / source_freq."""
    if abs(ratio - 1.0) < 1e-5:
        return sig.copy()
    frac = Fraction(float(ratio)).limit_denominator(512)
    return signal.resample_poly(sig, frac.numerator, frac.denominator, axis=0)


# ----------------------------------------------------------------------------
# Sample instruments
# ----------------------------------------------------------------------------
class PianoSampler:
    """Salamander Grand Piano V3 subset, 4 velocity layers, minor-third roots."""
    ROOTS = {
        "C2": 36, "D#2": 39, "F#2": 42, "A2": 45,
        "C3": 48, "D#3": 51, "F#3": 54, "A3": 57,
        "C4": 60, "D#4": 63, "F#4": 66, "A4": 69,
        "C5": 72, "D#5": 75, "F#5": 78, "A5": 81, "C6": 84,
    }
    LAYERS = (5, 9, 13, 16)

    def __init__(self, source_dir: Path = SALAMANDER):
        self.source_dir = Path(source_dir)
        self._samples = {}

    def _layer_for(self, vel):
        if vel < 44:
            return 5
        if vel < 74:
            return 9
        if vel < 100:
            return 13
        return 16

    def _get(self, rootname: str, layer: int):
        key = (rootname, layer)
        if key not in self._samples:
            x = load_audio(self.source_dir / f"{rootname}v{layer}.flac")
            a = np.abs(x).max(axis=1)
            peak = float(a.max())
            onset = max(0, int(np.argmax(a > 0.003 * peak)) - int(0.004 * SR))
            x = x[onset:]
            # loudness reference: RMS of the first second after the hammer strike
            a0, a1 = int(0.05 * SR), int(1.05 * SR)
            r = float(np.sqrt(np.mean(x[a0:a1] ** 2)))
            x = x * (0.10 / max(r, 1e-9))
            self._samples[key] = x
        return self._samples[key]

    def note(self, midi, vel=64, dur_beats=1.0, release=0.35, gain=1.0, layer=None, damp=True):
        """Return (stereo signal, gain) for a single piano note. vel is MIDI-like 1..127."""
        midi = int(round(midi))
        vel = float(np.clip(vel, 1, 127))
        rootname = min(self.ROOTS, key=lambda r: abs(self.ROOTS[r] - midi))
        root = self.ROOTS[rootname]
        layer = self._layer_for(vel) if layer is None else layer
        x = self._get(rootname, layer)
        ratio = 2.0 ** ((midi - root) / 12.0)
        hold = max(0.05, dur_beats * BEAT)
        total = hold + release + 0.03
        n_in = min(len(x), int(total * ratio * SR) + 96)
        seg = pitch_shift(x[:n_in], ratio)
        n_out = min(len(seg), int(total * SR))
        seg = seg[:n_out].copy()
        env = np.ones(n_out)
        na = min(n_out, int(0.0015 * SR))
        env[:na] = np.linspace(0.0, 1.0, na) ** 1.2
        if damp:
            r0 = min(n_out, int(hold * SR))
            rn = n_out - r0
            if rn > 0:
                u = np.linspace(0.0, 1.0, rn)
                env[r0:] *= (0.5 + 0.5 * np.cos(np.pi * u)) ** 1.35
        seg *= env[:, None]
        amp = (vel / 127.0) ** 1.35
        return seg * (amp * gain)


class SustainSampler:
    """VSCO 2 CE string sections (sustain vibrato) and flute, normalised for mixing."""
    # instrument -> {root_midi: (root_label, {soft/loud filenames})}
    MAP = {
        "violin": {
            50: ("D3", "Strings__Violin Section__susVib__VlnEns_susVib_D3_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_D3_v2.wav"),
            54: ("F#3", "Strings__Violin Section__susVib__VlnEns_susVib_F#3_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_F#3_v2.wav"),
            57: ("A3", "Strings__Violin Section__susVib__VlnEns_susVib_A3_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_A3_v2.wav"),
            67: ("G4", "Strings__Violin Section__susVib__VlnEns_susVib_G4_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_G4_v2.wav"),
            71: ("B4", "Strings__Violin Section__susVib__VlnEns_susVib_B4_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_B4_v2.wav"),
            74: ("D5", "Strings__Violin Section__susVib__VlnEns_susVib_D5_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_D5_v2.wav"),
            64: ("E4", "Strings__Violin Section__susVib__VlnEns_susVib_E4_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_E4_v2.wav"),
            60: ("C4", "Strings__Violin Section__susVib__VlnEns_susVib_C4_v1.wav", "Strings__Violin Section__susVib__VlnEns_susVib_C4_v2.wav"),
        },
        "viola": {
            50: ("D3", "Strings__Viola Section__susvib__ViolaEns_susvib_D3_v1_1.wav", "Strings__Viola Section__susvib__ViolaEns_susvib_D3_v2_1.wav"),
            53: ("F3", "Strings__Viola Section__susvib__ViolaEns_susvib_F3_v1_1.wav", "Strings__Viola Section__susvib__ViolaEns_susvib_F3_v2_1.wav"),
            60: ("C4", "Strings__Viola Section__susvib__ViolaEns_susvib_C4_v1_1.wav", "Strings__Viola Section__susvib__ViolaEns_susvib_C4_v2_1.wav"),
            67: ("G4", "Strings__Viola Section__susvib__ViolaEns_susvib_G4_v1_1.wav", "Strings__Viola Section__susvib__ViolaEns_susvib_G4_v2_1.wav"),
            64: ("E4", "Strings__Viola Section__susvib__ViolaEns_susvib_E4_v1_1.wav", "Strings__Viola Section__susvib__ViolaEns_susvib_E4_v2_1.wav"),
        },
        "cello": {
            38: ("D2", "Strings__Cello Section__susvib__susvib_D2_v1_1.wav", "Strings__Cello Section__susvib__susvib_D2_v3_1.wav"),
            48: ("C3", "Strings__Cello Section__susvib__susvib_C3_v1_1.wav", "Strings__Cello Section__susvib__susvib_C3_v3_1.wav"),
            55: ("G3", "Strings__Cello Section__susvib__susvib_G3_v1_1.wav", "Strings__Cello Section__susvib__susvib_G3_v3_1.wav"),
            59: ("B3", "Strings__Cello Section__susvib__susvib_B3_v1_1.wav", "Strings__Cello Section__susvib__susvib_B3_v3_1.wav"),
            65: ("F4", "Strings__Cello Section__susvib__susvib_F4_v1_1.wav", "Strings__Cello Section__susvib__susvib_F4_v3_1.wav"),
            40: ("F2", "Strings__Cello Section__susvib__susvib_F2_v1_1.wav", "Strings__Cello Section__susvib__susvib_F2_v3_1.wav"),
            52: ("E3", "Strings__Cello Section__susvib__susvib_E3_v1_1.wav", "Strings__Cello Section__susvib__susvib_E3_v3_1.wav"),
            28: ("E1", "Strings__Cello Section__susvib__susvib_E1_v1_1.wav", "Strings__Cello Section__susvib__susvib_E1_v3_1.wav"),
            45: ("A2", "Strings__Cello Section__susvib__susvib_A2_v1_1.wav", "Strings__Cello Section__susvib__susvib_A2_v3_1.wav"),
            35: ("B1", "Strings__Cello Section__susvib__susvib_B1_v1_1.wav", "Strings__Cello Section__susvib__susvib_B1_v3_1.wav"),
            31: ("G1", "Strings__Cello Section__susvib__susvib_G1_v1_1.wav", "Strings__Cello Section__susvib__susvib_G1_v3_1.wav"),
            24: ("C1", "Strings__Cello Section__susvib__susvib_C1_v1_1.wav", "Strings__Cello Section__susvib__susvib_C1_v3_1.wav"),
        },
        "flute": {
            60: ("C4", "Woodwinds__Flute__susNV__LDFlute_susNV_C4_v1_1.wav", "Woodwinds__Flute__susNV__LDFlute_susNV_C4_v3_1.wav"),
            64: ("E4", "Woodwinds__Flute__susNV__LDFlute_susNV_E4_v1_1.wav", "Woodwinds__Flute__susNV__LDFlute_susNV_E4_v3_1.wav"),
            69: ("A4", "Woodwinds__Flute__susNV__LDFlute_susNV_A4_v1_1.wav", "Woodwinds__Flute__susNV__LDFlute_susNV_A4_v3_1.wav"),
            72: ("C5", "Woodwinds__Flute__susNV__LDFlute_susNV_C5_v1_1.wav", "Woodwinds__Flute__susNV__LDFlute_susNV_C5_v2_1.wav"),
        },
    }
    BASE_DB = {"violin": 0.0, "viola": 0.0, "cello": 0.0, "flute": 0.0}

    def __init__(self, source_dir: Path = VSCO):
        self.source_dir = Path(source_dir)
        self._samples = {}

    def _get(self, inst: str, root_midi: int, loud: bool):
        key = (inst, root_midi, loud)
        if key not in self._samples:
            _, f_soft, f_loud = self.MAP[inst][root_midi]
            x = load_audio(self.source_dir / (f_loud if loud else f_soft))
            mono = x.mean(axis=1)
            win = int(0.04 * SR)
            sm = np.sqrt(np.convolve(mono ** 2, np.ones(win) / win, mode="same"))
            steady = float(np.median(sm[int(0.3 * len(sm)):int(0.7 * len(sm))]))
            # onset where the bow settles at ~35% of steady level, minus a 60 ms pre-roll
            above = sm > 0.35 * steady
            idx = int(np.argmax(above)) if above.any() else 0
            idx = max(0, idx - int(0.06 * SR))
            x = x[idx:]
            # trim a bit at the end to avoid sample-end fades
            x = x[:-int(0.4 * SR)] if len(x) > int(1.0 * SR) else x
            body_rms = float(np.sqrt(np.mean(x[int(0.5 * SR):min(len(x), int(2.5 * SR))] ** 2)))
            x = x * (0.10 / max(body_rms, 1e-9))
            self._samples[key] = x
        return self._samples[key]

    def note(self, inst, midi, dur_beats, gain=1.0, dyn=0.6, attack=0.12, release=0.6,
             swell=0.0, loud=None, start_skip=0.0):
        """Sustained note.  dyn in 0..1 selects soft/loud layer; loud can force the layer."""
        midi = int(round(midi))
        roots = self.MAP[inst].keys()
        root = min(roots, key=lambda r: abs(r - midi))
        if loud is None:
            loud = dyn >= 0.52
        x = self._get(inst, root, bool(loud))
        ratio = 2.0 ** ((midi - root) / 12.0)
        hold = max(0.08, dur_beats * BEAT)
        total = hold + release + 0.05
        if start_skip > 0:
            x = x[int(start_skip * SR):]
        n_in = min(len(x), int(total * ratio * SR) + 128)
        seg = pitch_shift(x[:n_in], ratio)
        n_out = min(len(seg), int(total * SR))
        seg = seg[:n_out].copy()
        n = len(seg)
        env = np.ones(n)
        na = min(n, max(1, int(attack * SR)))
        env[:na] = smoothstep(np.linspace(0.0, 1.0, na))
        if swell > 0.0:
            # gentle musical swell: quieter at start, peak around 60%, relax at the end
            xpos = np.clip(np.arange(n) / max(1, int(hold * SR)), 0, 1)
            shape = np.sin(np.pi * np.clip(xpos / 0.95, 0, 1)) ** 0.8
            env *= (1.0 - swell) + swell * shape
        r0 = min(n, int(hold * SR))
        rn = n - r0
        if rn > 0:
            env[r0:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, rn))) ** 1.2
        seg *= env[:, None]
        return seg * gain * (0.30 + 0.70 * float(np.clip(dyn, 0.05, 1.0)))


def load_percussion(name: str) -> np.ndarray:
    """Load and prepare VSCO glock/cymbal samples.  name in G5, C6, crash_ff, crash_mp."""
    files = {
        "G5": "Percussion__Glock__glock_medium_G5.wav",
        "C6": "Percussion__Glock__glock_medium_C6.wav",
        "crash_ff": "Percussion__cymbal-crash1_ff_rr1.wav",
        "crash_mp": "Percussion__cymbal-crash1_mp_rr1.wav",
    }
    x = load_audio(VSCO / files[name])
    if name in ("G5", "C6"):
        # bright bell: normalise attack peak, band-limit top end
        peak = float(np.abs(x).max())
        x = x * (0.8 / max(peak, 1e-9))
        x = highpass(x, 500, 2)
        x = lowpass(x, 9000, 2)
    else:
        x = highpass(x, 280, 2)
        x = lowpass(x, 11000, 2)
    return x


# ----------------------------------------------------------------------------
# Reverb: synthesised stereo convolution impulse responses
# ----------------------------------------------------------------------------
def make_reverb_ir(t60_low=3.4, t60_mid=3.0, t60_high=1.7, length=4.6, predelay=0.028,
                   low_cut=160.0, high_cut=10500.0, seed=2026):
    """Return stereo IR (n, 2) normalised to unit energy per channel."""
    rng = np.random.default_rng(seed)
    n_pre = int(predelay * SR)
    n = max(1, int(length * SR) - n_pre)
    t = np.arange(n) / SR
    ir = np.zeros((n + n_pre, 2))
    # three bands with different decay times
    bands = [
        (low_cut, 500.0, t60_low, 0.9),
        (500.0, 2600.0, t60_mid, 1.0),
        (2600.0, high_cut, t60_high, 0.65),
    ]
    for ch in range(2):
        noise = rng.standard_normal(n)
        acc = np.zeros(n)
        for lo, hi, t60, w in bands:
            sos = signal.butter(2, [lo, hi], btype="bandpass", fs=SR, output="sos")
            b = signal.sosfilt(sos, noise)
            env = np.exp(-6.9078 * t / t60)
            # diffuse build-up over first 30 ms to avoid a gate-like onset
            build = 1.0 - np.exp(-t / 0.018)
            acc += w * b * env * build
        acc = signal.sosfilt(signal.butter(2, low_cut, btype="highpass", fs=SR, output="sos"), acc)
        acc = signal.sosfilt(signal.butter(2, high_cut, btype="lowpass", fs=SR, output="sos"), acc)
        # smooth fade-out over the final 350 ms so the IR never ends on a discontinuity
        fo = np.clip((length - t) / 0.35, 0.0, 1.0)
        acc *= smoothstep(fo)
        full = np.zeros(n + n_pre)
        full[n_pre:] = acc
        ir[:, ch] = full
    # unit energy normalisation
    e = np.sqrt(np.sum(ir ** 2, axis=0))
    ir = ir / e[None, :]
    return ir


def convolve_reverb(send: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """Stereo convolution of send with stereo IR, truncated to N samples."""
    out = np.zeros_like(send)
    for ch in range(2):
        y = signal.fftconvolve(send[:, ch], ir[:, ch], mode="full")[:N]
        out[:, ch] = y
    return out


def pingpong_delay(send_mono: np.ndarray, delay_sec=0.375, feedback=0.28, taps=5, lowpass_hz=3800.0):
    """Simple filtered ping-pong delay returning stereo wet signal."""
    out = np.zeros((N, 2))
    src = lowpass(send_mono, lowpass_hz, 2)
    d = int(round(delay_sec * SR))
    g = 1.0
    for k in range(1, taps + 1):
        g *= (1.0 if k == 1 else feedback)
        if g < 0.005:
            break
        tap = np.zeros(N)
        off = k * d
        if off >= N:
            break
        tap[off:] = src[: N - off]
        ch = (k + 1) % 2  # first tap left, second right...
        out[:, ch] += tap * g
    return out


# ----------------------------------------------------------------------------
# Synthesised drums
# ----------------------------------------------------------------------------
def _remove_dc(x):
    return x - np.mean(x, axis=0, keepdims=True)


def make_kick(variant="A", f_end=48.0, seed=0, dur=0.65):
    """Punchy, warm electronic-acoustic hybrid kick. Returns mono."""
    rng = np.random.default_rng(seed + 11)
    n = int(dur * SR)
    t = np.arange(n) / SR
    if variant == "A":
        f_start, p_tau, decay, drive, click_lvl = f_end * 3.4, 0.030, 0.155, 1.6, 0.22
    elif variant == "B":
        f_start, p_tau, decay, drive, click_lvl = f_end * 4.0, 0.026, 0.125, 1.9, 0.28
    else:  # soft / heartbeat
        f_start, p_tau, decay, drive, click_lvl = f_end * 2.8, 0.040, 0.20, 1.2, 0.05
    f = f_end + (f_start - f_end) * np.exp(-t / p_tau)
    phase = TWO_PI * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t / decay)
    body = np.tanh(body * drive) / np.tanh(drive)
    # beater click (band-limited noise + high tick)
    click = rng.standard_normal(n) * np.exp(-t / 0.0035)
    click = highpass(click, 1400, 2)
    click = lowpass(click, 6500, 2)
    tick = np.sin(TWO_PI * 2300.0 * t) * np.exp(-t / 0.003)
    sub_tail = np.sin(TWO_PI * f_end * t) * np.exp(-t / (decay * 0.9)) * 0.28
    knock = np.sin(TWO_PI * f_end * 2.25 * t) * np.exp(-t / 0.035) * 0.22
    y = body * 1.0 + sub_tail + knock + click_lvl * (click * 0.9 + tick * 0.35)
    # 2 ms fade-in, clean tail fade
    fi = int(0.0015 * SR)
    y[:fi] *= np.linspace(0, 1, fi)
    y = env_fade(y, 0, 0.08)
    y = highpass(y, 28, 2)
    target_peak = 0.70 if variant == "S" else 0.92
    return y * (target_peak / max(1e-9, float(np.max(np.abs(y)))))


def make_snare(variant="A", seed=0, dur=0.45):
    """Layered modern pop snare (mono core + wide noise). Returns stereo."""
    rng = np.random.default_rng(seed + 101)
    n = int(dur * SR)
    t = np.arange(n) / SR
    if variant == "A":
        f1, f2, d_tone, d_noise, n_lvl, tone_lvl = 186.0, 331.0, 0.085, 0.125, 1.0, 0.52
    else:
        f1, f2, d_tone, d_noise, n_lvl, tone_lvl = 172.0, 305.0, 0.10, 0.155, 1.08, 0.47
    f1t = f1 * (1.0 + 0.25 * np.exp(-t / 0.018))
    ph1 = TWO_PI * np.cumsum(f1t) / SR
    tone = np.sin(ph1) * np.exp(-t / d_tone) + 0.45 * np.sin(TWO_PI * f2 * t + 0.4) * np.exp(-t / (d_tone * 0.65))
    tone = np.tanh(tone * 1.3) / 1.3
    noise_c = rng.standard_normal(n)
    # tight crack (centre) + wide body noise
    crack = noise_c * np.exp(-t / 0.045)
    crack = bandpass(crack, 1500, 7800, 2)
    l = rng.standard_normal(n) * np.exp(-t / d_noise)
    r = rng.standard_normal(n) * np.exp(-t / d_noise)
    side = np.stack([bandpass(l, 1000, 6800, 2), bandpass(r, 1000, 6800, 2)], axis=1)
    center = np.stack([crack, crack], axis=1)
    body = np.stack([tone, tone], axis=1)
    click = rng.standard_normal(n) * np.exp(-t / 0.0025)
    click = np.stack([highpass(click, 1800, 2)] * 2, axis=1) * 0.40
    y = tone_lvl * body + n_lvl * (0.60 * center + 0.50 * side) + click
    y = np.tanh(y * 1.35) / 1.35
    y = env_fade(y, 0.0005, 0.03)
    y = lowpass(y, 11000, 2)
    return y * (0.78 / max(1e-9, float(np.max(np.abs(y)))))


def make_clap(seed=0, dur=0.4):
    rng = np.random.default_rng(seed + 303)
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.zeros(n)
    for k, (off, tau, amp) in enumerate([(0.0, 0.012, 0.8), (0.010, 0.012, 0.7), (0.021, 0.014, 0.85), (0.033, 0.13, 0.6)]):
        i = int((off + rng.normal(0, 0.0012)) * SR)
        i = max(0, i)
        tt = t[: n - i]
        env[i:] += amp * np.exp(-tt / tau) * (1.0 - np.exp(-tt / 0.0008))
    out = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        nz = bandpass(nz, 850, 4200, 2)
        nz = peaking_eq(nz, 1500, 4.0, 0.9)
        out.append(nz * env)
    y = np.stack(out, axis=1)
    y = env_fade(y, 0.0005, 0.03)
    return y * (0.80 / max(1e-9, float(np.max(np.abs(y)))))


def make_rim(seed=0):
    rng = np.random.default_rng(seed + 404)
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    y = (np.sin(TWO_PI * 1680 * t) * np.exp(-t / 0.006) + 0.6 * np.sin(TWO_PI * 890 * t) * np.exp(-t / 0.009))
    nz = highpass(rng.standard_normal(n), 2800, 2) * np.exp(-t / 0.004) * 0.3
    y = y + nz
    y = env_fade(y, 0.0004, 0.01)
    return y * (0.55 / max(1e-9, float(np.max(np.abs(y)))))


def make_hat(seed=0, open_=False):
    rng = np.random.default_rng(seed + 505)
    dur = 0.42 if open_ else 0.10
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        # metallic cluster: six inharmonic partials with fast noise-like modulation
        metal = np.zeros(n)
        for ratio in (2.0, 3.0, 4.16, 5.43, 6.79, 8.21):
            f = 310.0 * ratio
            # square-ish wave partials
            metal += np.sign(np.sin(TWO_PI * f * t + rng.uniform(0, TWO_PI))) * 0.12
        metal = highpass(metal, 5200, 2)
        hpn = highpass(nz, 5600 if not open_ else 5000, 2)
        hpn = bandpass(hpn, 5600, 12500, 2)
        tau = 0.10 if open_ else 0.024
        env = np.exp(-t / tau) * (1.0 - np.exp(-t / 0.0008))
        y = (hpn * 0.85 + metal * 0.6) * env
        out.append(y)
    y = np.stack(out, axis=1)
    y = lowpass(y, 13500, 2)
    y = env_fade(y, 0.0004, 0.03)
    return y * (0.42 if open_ else 0.5)


def make_shaker(seed=0, accent=False):
    rng = np.random.default_rng(seed + 606)
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    nz = bandpass(nz, 3800, 10000, 2)
    nz = peaking_eq(nz, 6500, 2.0, 0.8)
    tau = 0.040 if accent else 0.030
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / tau)
    y = nz * env
    y = lowpass(y, 11000, 2)
    return env_fade(y, 0.0005, 0.02) * (0.34 if accent else 0.24)


def make_tambourine_hit(seed=0):
    rng = np.random.default_rng(seed + 707)
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    out = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        jingle = bandpass(nz, 4200, 11500, 2)
        env = (1.0 - np.exp(-t / 0.002)) * np.exp(-t / 0.055)
        out.append(jingle * env)
    y = np.stack(out, axis=1)
    y = env_fade(y, 0.0004, 0.03)
    return y * 0.38


def make_tom(midi=48, seed=0, dur=0.55, pan=0.0):
    rng = np.random.default_rng(seed + 808 + int(midi))
    f0 = hz(midi)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1.0 + 0.55 * np.exp(-t / 0.045))
    ph = TWO_PI * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.20) + 0.3 * np.sin(2 * ph) * np.exp(-t / 0.09)
    body = np.tanh(body * 1.3) / 1.3
    nz = rng.standard_normal(n) * np.exp(-t / 0.012)
    nz = bandpass(nz, 300, 3500, 2) * 0.35
    y = env_fade(body + nz, 0.001, 0.08)
    return y * (0.80 / max(1e-9, float(np.max(np.abs(y)))))


# ----------------------------------------------------------------------------
# Synthesised bass and pad
# ----------------------------------------------------------------------------
def make_bass(freq, dur, amp=1.0, bright=0.5, sub=1.0, mid=1.0, style="pluck", seed=0):
    """Modern rounded synth bass: clean sine sub + filtered saw mid. Returns mono."""
    release = 0.05
    hold = max(0.06, dur)
    n = int((hold + release + 0.02) * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed + 909)
    # sub layer
    subw = np.sin(TWO_PI * freq * t) + 0.10 * np.sin(TWO_PI * 2 * freq * t + 0.3)
    # mid layer: two detuned saws (band-limited enough after filtering)
    saw_a = signal.sawtooth(TWO_PI * freq * 1.003 * t + rng.uniform(0, 0.3))
    saw_b = signal.sawtooth(TWO_PI * freq * 0.997 * t + rng.uniform(0.6, 1.0))
    raw = 0.55 * saw_a + 0.45 * saw_b
    cut_hi = 420.0 + 1000.0 * float(np.clip(bright, 0, 1))
    lo = lowpass(raw, 230.0, 2)
    hi = lowpass(raw, cut_hi, 4)
    # filter envelope (bright attack -> mellow sustain)
    bl = 0.40 + 0.60 * np.exp(-t / (0.11 if style == "pluck" else 0.2))
    midw = lo * (1.0 - bl) + hi * bl
    # audible low-mid growl so the bass line translates on laptop / phone speakers
    midw = peaking_eq(midw, 320.0, 2.0, 0.8)
    env = np.ones(n)
    na = min(n, int(0.004 * SR))
    env[:na] = np.linspace(0, 1, na) ** 0.8
    r0 = int(hold * SR)
    rn = n - r0
    if rn > 0:
        env[r0:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, rn))) ** 1.1
    # gentle amplitude decay for pluck feel
    env *= (0.82 + 0.18 * np.exp(-t / 0.35))
    y = (sub * 0.70 * subw + mid * 0.95 * midw) * env * amp
    y = highpass(y, 30.0, 2)
    y = np.tanh(y * 1.25) / 1.25
    y = env_fade(y, 0.001, 0.02)
    # nominal RMS about -13 dBFS at amp = 1.0, peak-safe
    r = float(np.sqrt(np.mean(y ** 2)))
    y = y / max(r, 1e-9) * 0.22
    return y


def make_pad_note(freq, dur, amp=0.3, bright=0.4, attack=0.8, release=1.5, detune=0.006, seed=0, lfo_rate=0.21):
    """Warm, wide additive pad for one note. Returns stereo."""
    n = int((dur + release + 0.05) * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed + 1001 + int(freq * 10))
    y = np.zeros((n, 2))
    K = int(min(14, 6500.0 // freq))
    tilt = 1.15 + 1.2 * (1.0 - bright)  # steeper rolloff when dark
    for ch, det in enumerate([-detune, +detune]):
        f = freq * (1.0 + det)
        sig = np.zeros(n)
        for k in range(1, K + 1):
            a = 1.0 / (k ** tilt)
            if k % 2 == 0:
                a *= 0.8
            ph = rng.uniform(0, TWO_PI)
            lfo = 1.0 + 0.008 * k * np.sin(TWO_PI * (lfo_rate + 0.03 * k) * t + ph)
            sig += a * lfo * np.sin(TWO_PI * k * f * t + ph)
        y[:, ch] = sig
    # gentle slow movement
    lfo = 1.0 + 0.06 * np.sin(TWO_PI * lfo_rate * t + 0.4) + 0.03 * np.sin(TWO_PI * (lfo_rate * 1.63) * t + 1.7)
    y *= lfo[:, None]
    # envelope
    env = np.ones(n)
    na = min(n, int(attack * SR))
    env[:na] = smoothstep(np.linspace(0, 1, na))
    r0 = min(n, int(dur * SR))
    rn = n - r0
    if rn > 0:
        env[r0:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, rn))) ** 1.2
    y *= env[:, None]
    # lowpass around 1.6-3 kHz for softness
    cut = 1100.0 + 2200.0 * float(np.clip(bright, 0, 1))
    y = lowpass(y, cut, 2)
    # normalise the sustained body to a predictable level, then apply amp
    c0, c1 = int(0.25 * n), int(0.80 * n)
    r = float(np.sqrt(np.mean(y[c0:c1] ** 2)))
    y = y / max(r, 1e-9) * 0.10 * amp
    return y


# ----------------------------------------------------------------------------
# Native Nanyin-style pipa (plucked lute)
# ----------------------------------------------------------------------------
def make_pipa(freq, ring=1.4, amp=1.0, bright=0.72, seed=0, buzz=0.35):
    """Plucked-lute tone inspired by Nanyin pipa: fast bright attack, nasal body, quick upper-partial decay."""
    rng = np.random.default_rng(seed + 2002)
    n = int(max(ring, 0.08) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    K = int(min(30, (0.44 * SR) // freq))
    B = 0.00022
    # body formant curve (Hz -> linear gain)
    fx = [120, 300, 520, 780, 1100, 1500, 1950, 2500, 3200, 4000, 5200, 7000, 9000, 14000]
    fy = [0.45, 0.75, 1.10, 1.32, 1.38, 1.48, 1.18, 1.32, 1.10, 0.98, 0.80, 0.62, 0.46, 0.26]
    t60_1 = float(np.clip(1.55 * (220.0 / freq) ** 0.36, 0.55, 1.9))
    # plectrum pluck position comb
    p = 0.17 + rng.uniform(-0.015, 0.015)
    for k in range(1, K + 1):
        fk = k * freq * np.sqrt(1.0 + B * k * k)
        if fk > 0.44 * SR:
            break
        comb = abs(np.sin(np.pi * k * p))
        if comb < 0.03:
            comb = 0.03
        a = (1.0 / (k ** 1.04)) * comb
        a *= np.interp(fk, fx, fy)
        # brightness tilt: higher partials quieter at low brightness, and always roll off by ~6 kHz
        a *= (bright ** ((k - 1) * 0.16))
        a *= np.exp(-(fk / (5200.0 + 3800.0 * bright)) ** 1.6)
        t60 = t60_1 / (1.0 + 0.115 * (k - 1) ** 1.25)
        tau = t60 / 6.9078
        decay = np.exp(-t / tau)
        # small phase dispersion: keep lower partials nearly aligned for a crisp pluck
        phi = rng.uniform(-0.35, 0.35) * min(1.0, k / 4.0)
        out += a * decay * np.sin(TWO_PI * fk * t + phi)
    # second string / course with slight inharmonic detune for shimmer
    det = 2.0 ** (4.0 / 1200.0)
    K2 = min(K, 14)
    for k in range(1, K2 + 1):
        fk = k * freq * det * np.sqrt(1.0 + B * 1.3 * k * k)
        if fk > 0.44 * SR:
            break
        a = (0.36 / (k ** 1.15)) * abs(np.sin(np.pi * k * (p + 0.06)) + 0.05)
        a *= np.interp(fk, fx, fy) * (bright ** ((k - 1) * 0.2)) * np.exp(-(fk / (4600.0 + 3200.0 * bright)) ** 1.6)
        t60 = 0.8 * t60_1 / (1.0 + 0.14 * (k - 1) ** 1.2)
        out += a * np.exp(-t / (t60 / 6.9078)) * np.sin(TWO_PI * fk * t + rng.uniform(0, TWO_PI))
    # pluck transient: short band-limited noise + low thump
    nz = rng.standard_normal(n)
    chiff = bandpass(nz, 1700, 5200, 2) * np.exp(-t / 0.006) * (0.45 + 0.4 * bright)
    chiff += bandpass(nz, 500, 1400, 2) * np.exp(-t / 0.016) * 0.25
    thump = np.sin(TWO_PI * (freq * 0.5) * t) * np.exp(-t / 0.025) * 0.18
    out = out * 1.25 + chiff + thump
    # nasal emphasis / upper-mid colour, then de-harsh gentle cut above 8 kHz
    out = peaking_eq(out, 1800, 2.2 + 1.5 * buzz, 1.1)
    out = peaking_eq(out, 3200, 1.5, 1.6)
    out = lowpass(out, 9500, 2)
    out = highpass(out, 110, 2)
    # gentle drive for lute-body energy
    rms = float(np.sqrt(np.mean(out ** 2)))
    out = out / max(rms, 1e-9) * 0.070
    out = np.tanh(out * 2.0) / 2.0 * 1.95
    out *= amp
    # short anti-click fades; let ring naturally otherwise
    out = env_fade(out, 0.0008, min(0.25, max(0.02, ring * 0.25)))
    return out


# ----------------------------------------------------------------------------
# Native xiao (bamboo end-blown flute, Nanyin dongxiao flavour)
# ----------------------------------------------------------------------------
def make_xiao(freq, dur, amp=0.7, breath=0.55, bright=0.5, vib_rate=5.1, vib_depth=13.0,
              attack=0.055, release=0.22, slide_from=None, slide_time=0.075, scoop=0.0,
              fall=0.0, swell=0.18, legato=False, seed=0, vibrato_delay=0.18, vibrato_ramp=0.35,
              tail_noise=0.0, flutter=0.012):
    """Synthesised dongxiao/xiao tone. freq in Hz, dur/release in seconds. Returns mono."""
    rng = np.random.default_rng(seed + 3003)
    total = dur + release + 0.04
    n = int(total * SR)
    t = np.arange(n) / SR
    # pitch curve in cents
    cents = np.zeros(n)
    if scoop != 0.0:
        cents += scoop * np.exp(-t / 0.045)
    if slide_from is not None and slide_from > 0:
        delta_semi = 12.0 * np.log2(float(slide_from) / float(freq))
        cents += delta_semi * 100.0 * np.exp(-t / max(0.015, slide_time))
    # delayed vibrato with slight rate drift (human-like, never mechanical)
    ramp = np.clip((t - vibrato_delay) / max(0.05, vibrato_ramp), 0.0, 1.0)
    rate = vib_rate * (1.0 + 0.035 * np.sin(TWO_PI * 0.31 * t + 0.7))
    vib_phase = TWO_PI * np.cumsum(rate) / SR
    vdepth = vib_depth * (0.72 + 0.28 * min(1.0, dur / 1.4))
    cents += vdepth * ramp * np.sin(vib_phase)
    # subtle drift and an expressive fall at the end of phrase-final notes
    cents += 2.5 * np.sin(TWO_PI * 0.23 * t + 1.1) * np.clip(t / 0.4, 0, 1)
    if fall != 0.0:
        u = np.clip((t - max(0.0, dur - 0.22)) / 0.22, 0.0, 1.0)
        cents += fall * (u * u)
    f_inst = freq * 2.0 ** (cents / 1200.0)
    phase = TWO_PI * np.cumsum(f_inst) / SR
    # envelope (breath-driven)
    env = np.ones(n)
    na = min(n, max(1, int(attack * SR)))
    if legato:
        env[:na] = smoothstep(np.linspace(0, 1, na)) * 0.85 + 0.15 * np.linspace(0, 1, na)
    else:
        env[:na] = smoothstep(np.linspace(0, 1, na))
    # note body swell: gentle rise then relax; stays musical on long held notes
    pos = np.clip(t / max(0.1, dur), 0.0, 1.0)
    env *= (1.0 - swell) + swell * (0.55 + 0.45 * np.sin(np.pi * np.clip(pos / 0.86, 0, 1)) ** 0.75)
    # breath flutter (tiny, irregular amplitude variation)
    env *= 1.0 + flutter * (np.sin(TWO_PI * 0.73 * t + 0.4) + 0.6 * np.sin(TWO_PI * 1.31 * t + 2.1))
    r0 = min(n, int(dur * SR))
    rn = n - r0
    if rn > 0:
        env[r0:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, rn))) ** 1.25
    # harmonic tone, brightness opens up with amplitude and phrase position
    dyn = 0.78 + 0.22 * np.sin(np.pi * np.clip(pos / 0.85, 0, 1)) ** 0.6
    br = float(np.clip(bright, 0.0, 1.0))
    # base partial amplitudes (xiao has a warm, slightly hollow spectrum)
    base = np.array([1.0, 0.38, 0.23, 0.105, 0.062, 0.032, 0.018, 0.010, 0.006])
    harm = np.zeros(n)
    for idx, a in enumerate(base):
        k = idx + 1
        if k * freq > 0.42 * SR:
            break
        # upper harmonic amplitude tracks breath pressure (dyn) and brightness
        ak = a * ((0.55 + 0.75 * br) ** (idx * 0.65)) * (dyn ** (0.35 * idx))
        phi = rng.uniform(-0.25, 0.25) if k > 1 else 0.0
        harm += ak * np.sin(k * phase + phi)
    # tiny sub-harmonic / reed buzz at very low level for the dongxiao's woody edge
    harm += 0.022 * (0.5 + 0.5 * br) * np.sin(0.5 * phase + 0.2)
    tone = harm * 0.60
    # breath noise (tube-coloured): broad airy band plus a bit of low breath
    wn = rng.standard_normal(n)
    air = bandpass(wn, 900, 5200, 2)
    air = peaking_eq(air, 2300, 3.0, 0.8)
    air_hp = highpass(wn, 3500, 2)
    # noise envelope: sustained air + pronounced onset chiff, fades under releases
    nenv = 0.60 + 0.40 * env
    if not legato:
        nenv = nenv + 1.45 * np.exp(-t / 0.045)
    nenv = nenv + tail_noise * np.clip(1.0 - t / max(0.1, dur), 0, 1)
    noise = (air * 0.075 + air_hp * 0.022) * nenv * (0.55 + 0.65 * breath) * (dyn ** 0.5)
    # noise follows the release envelope
    noise *= env / np.maximum(1.0, 1e-6)
    y = (tone + noise) * env
    # gentle tube resonance and de-harsh
    y = peaking_eq(y, 1300, 1.5, 0.9)
    y = peaking_eq(y, 3400, -1.5, 1.0)
    y = lowpass(y, 6500, 2)
    y = highpass(y, 120, 2)
    # normalise by RMS of the central portion, then gain
    c0, c1 = int(0.2 * len(y)), int(0.8 * len(y))
    r = float(np.sqrt(np.mean(y[c0:c1] ** 2))) if c1 > c0 else float(np.sqrt(np.mean(y ** 2)))
    y = y / max(r, 1e-9) * 0.105
    return y * amp


# ----------------------------------------------------------------------------
# Simple metering helpers
# ----------------------------------------------------------------------------
def peak_db(x):
    return float(20.0 * np.log10(np.maximum(np.max(np.abs(x)), 1e-12)))


def rms_db(x):
    return float(20.0 * np.log10(np.maximum(np.sqrt(np.mean(np.square(x))), 1e-12)))
