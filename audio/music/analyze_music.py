#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_music.py - objective QA for the rendered score (loudness, spectrum, stereo, timeline, charts)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE / "_pydeps"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
SECTIONS = [
    ("intro_00_08", 0.0, 8.0, "Intro / aerial entry"),
    ("campus_a1_08_16", 8.0, 16.0, "Campus A1 (beat drops)"),
    ("campus_a2_16_24", 16.0, 24.0, "Campus A2 (xiao hook)"),
    ("interlude_24_32", 24.0, 32.0, "Classroom interlude"),
    ("climax_32_40", 32.0, 40.0, "Field climax in D"),
    ("lift_40_44", 40.0, 44.0, "Lift in E (bars 21-22)"),
    ("tail_44_48", 44.0, 48.0, "Tail / resolution"),
]
BANDS = [
    ("sub_20_60", 20, 60), ("bass_60_150", 60, 150), ("lowmid_150_400", 150, 400),
    ("mid_400_1k", 400, 1000), ("uppermid_1k_2k5", 1000, 2500), ("presence_2k5_5k", 2500, 5000),
    ("brilliance_5k_10k", 5000, 10000), ("air_10k_20k", 10000, 20000),
]


def load_audio(path):
    x, sr = sf.read(path, always_2d=True, dtype="float64")
    assert sr == SR, f"unexpected sample rate {sr}"
    return x


def integrated_lufs(x):
    import pyloudnorm as pyln
    return float(pyln.Meter(SR).integrated_loudness(np.ascontiguousarray(x)))


def true_peak(x, os_=4):
    y = signal.resample_poly(x, os_, 1, axis=0)
    return float(np.max(np.abs(y)))


def db(v):
    return float(20.0 * np.log10(max(float(v), 1e-12)))


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def band_powers_welch(x, sr=SR, nperseg=16384):
    mono = x.mean(axis=1)
    f, p = signal.welch(mono, fs=sr, nperseg=nperseg, noverlap=nperseg // 2, window="hann", scaling="spectrum")
    p = p * (sr / 2.0)  # approximate to power spectral density integration -> mean square contribution per bin
    total = float(np.sum(p))
    out = {}
    for name, lo, hi in BANDS:
        m = (f >= lo) & (f < hi)
        out[name] = {"pct": 100.0 * float(np.sum(p[m])) / max(total, 1e-20),
                     "db_rel_total": 10.0 * np.log10(max(float(np.sum(p[m])), 1e-20) / max(total, 1e-20))}
    # spectral centroid (power-weighted)
    centroid = float(np.sum(f * p) / max(np.sum(p), 1e-20))
    # spectral tilt via linear regression of log power vs log frequency in 100 Hz .. 10 kHz (1/3-octave smoothed)
    m = (f >= 100) & (f <= 10000)
    coef = np.polyfit(np.log2(f[m]), 10 * np.log10(p[m] + 1e-20), 1)
    return {"bands": out, "centroid_hz": centroid, "tilt_db_per_octave": float(coef[0])}


def correlation(x):
    if len(x) < 100:
        return float("nan")
    l, r = x[:, 0], x[:, 1]
    return float(np.corrcoef(l, r)[0, 1])


def side_stats(x, cutoff=120.0):
    mid = 0.5 * (x[:, 0] + x[:, 1])
    side = 0.5 * (x[:, 0] - x[:, 1])
    sos = signal.butter(4, cutoff, btype="lowpass", fs=SR, output="sos")
    low_mid = signal.sosfilt(sos, mid)
    low_side = signal.sosfilt(sos, side)
    return {"low_mid_rms_db": db(rms(low_mid)), "low_side_rms_db": db(rms(low_side)),
            "low_side_minus_mid_db": db(rms(low_side)) - db(rms(low_mid))}


def analyze(path: Path, out_dir: Path, make_plots=True):
    info = sf.info(str(path))
    x = load_audio(path)
    n = len(x)
    dur = n / SR
    out_dir.mkdir(parents=True, exist_ok=True)
    rep = {
        "file": str(path), "samplerate": info.samplerate, "channels": info.channels, "subtype": info.subtype,
        "tempo_bpm": 120, "bars_4_4": 24, "beats": 96,
        "frames": info.frames, "duration_s": dur, "format": info.format,
        "sample_peak_dbfs": db(np.max(np.abs(x))), "true_peak_dbtp": db(true_peak(x)),
        "integrated_lufs": integrated_lufs(x), "rms_dbfs": db(rms(x)),
        "stereo_correlation": correlation(x), "side_stats_below_120hz": side_stats(x),
        "last_500ms": {"start_s": 47.5, "peak_dbfs": db(np.max(np.abs(x[int(47.5 * SR):]))),
                       "rms_dbfs": db(rms(x[int(47.5 * SR):]))},
        "sections": {}, "spectrum": band_powers_welch(x),
    }
    for name, a, b, desc in SECTIONS:
        seg = x[int(a * SR):int(b * SR)]
        if len(seg) < 4000:
            continue
        rep["sections"][name] = {
            "label": desc, "start_s": a, "end_s": b, "lufs": integrated_lufs(seg), "rms_dbfs": db(rms(seg)),
            "peak_dbfs": db(np.max(np.abs(seg))), "crest_db": db(np.max(np.abs(seg))) - db(rms(seg)),
            "correlation": correlation(seg), "spectrum": band_powers_welch(seg, nperseg=min(16384, 1 << int(np.log2(len(seg) - 1)))),
        }
    # energy around structural boundaries (10 ms windows before/after)
    env = []
    win = int(0.01 * SR)
    for i in range(0, n - win + 1, win):
        env.append(np.sqrt(np.mean(x[i:i + win] ** 2)))
    env = np.array(env)
    rep["boundaries"] = {}
    for name, tb in [("beat_drop_8s", 8.0), ("interlude_24s", 24.0), ("climax_32s", 32.0), ("lift_40s", 40.0), ("final_44s", 44.0)]:
        idx = int(round(tb / 0.01))
        pre = env[max(0, idx - 20):idx]
        post = env[idx:idx + 20]
        rep["boundaries"][name] = {"rms_200ms_before_db": float(20 * np.log10(np.mean(pre) + 1e-12)),
                                   "rms_200ms_after_db": float(20 * np.log10(np.mean(post) + 1e-12)),
                                   "delta_db": float(20 * np.log10((np.mean(post) + 1e-12) / (np.mean(pre) + 1e-12)))}
    # check silence/isolation at the end: RMS in 100ms buckets from 46.0 to 48.0
    end_profile = []
    for t in np.arange(46.0, 48.0, 0.1):
        seg = x[int(t * SR):int((t + 0.1) * SR)]
        end_profile.append({"t": round(float(t), 2), "rms_dbfs": db(rms(seg)), "peak_dbfs": db(np.max(np.abs(seg)))})
    rep["end_100ms_profile"] = end_profile
    # onset detection at 8.0 s using high-resolution broadband energy (2 ms RMS jump)
    fi = int(8.0 * SR)
    pre = x[fi - int(0.15 * SR):fi - int(0.01 * SR)]
    hop = int(0.001 * SR)
    loc = []
    for i in range(fi - int(0.05 * SR), fi + int(0.05 * SR), hop):
        loc.append((i / SR, float(np.sqrt(np.mean(x[i:i + hop] ** 2)))))
    base = np.sqrt(np.mean(pre ** 2))
    t_jump = None
    for tt, v in loc:
        if v > 1.6 * base:
            t_jump = tt
            break
    rep["beat_drop_8s_first_energy_jump_s"] = t_jump
    with open(out_dir / "analysis_report.json", "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)

    if make_plots:
        try:
            make_charts(x, rep, out_dir)
        except ImportError:
            print("matplotlib is not installed in ./_pydeps - keeping the existing PNG charts and skipping re-plotting.")
    return rep


def make_charts(x, rep, out_dir: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    SRl = SR
    # ---- symmetric peak envelope + section map ----
    fig, axes = plt.subplots(2, 1, figsize=(14, 6.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0]})
    ax = axes[0]
    hop = 960  # 20 ms blocks
    nblk = len(x) // hop
    blocks = x[: nblk * hop].reshape(nblk, hop, 2)
    peak_env = np.max(np.abs(blocks), axis=(1, 2))
    rms_env = np.sqrt(np.mean(blocks ** 2, axis=(1, 2)))
    td = (np.arange(nblk) + 0.5) * hop / SRl
    ax.fill_between(td, -peak_env, peak_env, color="#4f8f9d", alpha=0.50, lw=0, label="20 ms peak envelope (max |L|,|R|)")
    ax.plot(td, rms_env, color="#23515c", lw=0.7, alpha=0.9, label="20 ms RMS")
    ax.set_ylim(-1.0, 1.0)
    ax.set_ylabel("Amplitude")
    ax.set_title("Xuefu Morning Light - waveform and section map (48.0 s, 120 BPM, 24 bars)")
    for tb in (8, 24, 32, 40, 44):
        ax.axvline(tb, color="#666666", lw=0.7, ls="--", alpha=0.55)
    sec_colors = ["#dbe9f4", "#f6efd9", "#f3e3c8", "#e0ead9", "#f7d9c4", "#f2c6c0", "#d9d4e8"]
    for (name, a, b, desc), col in zip(SECTIONS, sec_colors):
        axes[1].axvspan(a, b, color=col, alpha=0.9)
        axes[1].text((a + b) / 2, 0.58, desc.replace(" / ", "\n").replace(" (", "\n("), ha="center", va="center",
                     fontsize=7.2, color="#333333")
    axes[1].set_ylim(0, 1)
    axes[1].set_yticks([])
    axes[1].set_xlim(0, 48)
    axes[1].set_xticks(np.arange(0, 49, 4))
    axes[1].set_xlabel("Time (s)")
    # 1-second loudness envelope overlay
    rms_1s = []
    for s in range(48):
        seg = x[s * SRl:(s + 1) * SRl]
        rms_1s.append(db(rms(seg)))
    ax2 = ax.twinx()
    ax2.plot(np.arange(48) + 0.5, rms_1s, color="#c0592f", lw=1.4, marker="o", ms=2.7, alpha=0.85, label="1 s RMS")
    ax2.set_ylabel("1-s RMS (dBFS)")
    ax2.set_ylim(-45, -5)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower left", fontsize=8, frameon=True, framealpha=0.8)
    fig.tight_layout()
    fig.savefig(out_dir / "waveform_sections.png", dpi=150)
    plt.close(fig)

    # ---- spectrogram ----
    fig, ax = plt.subplots(figsize=(14, 5.4))
    mono = x.mean(axis=1)
    f, tt, Sxx = signal.spectrogram(mono, fs=SRl, nperseg=4096, noverlap=3072, window="hann")
    Sdb = 10 * np.log10(Sxx + 1e-14)
    m = (f >= 25) & (f <= 18000)
    im = ax.pcolormesh(tt, f[m], Sdb[m], shading="auto", cmap="magma", vmin=np.percentile(Sdb[m], 25), vmax=np.percentile(Sdb[m], 99.7))
    ax.set_yscale("log")
    ax.set_ylim(25, 18000)
    ax.set_xlim(0, 48)
    ax.set_yticks([50, 100, 200, 400, 800, 1600, 3200, 6400, 12800])
    ax.set_yticklabels(["50", "100", "200", "400", "800", "1.6k", "3.2k", "6.4k", "12.8k"])
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Frequency (Hz)")
    ax.set_title("Spectrogram (mono sum, log frequency)")
    for tb in (8, 24, 32, 40, 44):
        ax.axvline(tb, color="white", lw=0.6, alpha=0.5, ls="--")
    fig.colorbar(im, ax=ax, label="Power (dB)")
    fig.tight_layout()
    fig.savefig(out_dir / "spectrogram.png", dpi=150)
    plt.close(fig)

    # ---- section loudness / dynamics ----
    names = list(rep["sections"].keys())
    lufs = [rep["sections"][n]["lufs"] for n in names]
    peaks = [rep["sections"][n]["peak_dbfs"] for n in names]
    fig, ax = plt.subplots(figsize=(11, 4.2))
    xx = np.arange(len(names))
    ax.bar(xx - 0.18, lufs, width=0.36, color="#276678", label="Integrated LUFS")
    ax.bar(xx + 0.18, peaks, width=0.36, color="#c47a52", label="Sample peak (dBFS)")
    ax.axhline(rep["integrated_lufs"], color="#1a1a1a", lw=1, ls=":", label=f"Whole track {rep['integrated_lufs']:.2f} LUFS")
    ax.set_xticks(xx)
    ax.set_xticklabels([n.replace("_", "\n") for n in names], fontsize=8)
    ax.set_ylim(-40, 0)
    ax.set_ylabel("dB")
    ax.set_title("Section loudness and peak levels")
    ax.legend(fontsize=8, loc="lower right")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_dir / "section_levels.png", dpi=150)
    plt.close(fig)

    # ---- average spectral balance ----
    fig, ax = plt.subplots(figsize=(11, 4.2))
    band_names = [b[0] for b in BANDS]
    vals = [rep["spectrum"]["bands"][b]["db_rel_total"] for b in band_names]
    ax.bar(range(len(vals)), vals, color="#3d7a80")
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels([b.replace("_", "\n") for b in band_names], fontsize=8)
    ax.set_ylabel("Energy relative to total (dB)")
    ax.set_title(f"Average spectral balance (centroid {rep['spectrum']['centroid_hz']:.0f} Hz, tilt {rep['spectrum']['tilt_db_per_octave']:.1f} dB/oct)")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_dir / "spectral_balance.png", dpi=150)
    plt.close(fig)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "music.wav"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "analysis"
    rep = analyze(path.resolve(), out_dir.resolve())
    print(json.dumps({k: v for k, v in rep.items() if k not in ("sections", "spectrum", "end_100ms_profile")}, indent=2, ensure_ascii=False))
    print("\nSections:")
    for k, v in rep["sections"].items():
        print(f"  {k:20s} LUFS {v['lufs']:6.2f}  peak {v['peak_dbfs']:6.2f}  crest {v['crest_db']:5.1f}  corr {v['correlation']:+.2f}  centroid {v['spectrum']['centroid_hz']:.0f} Hz")
    print("\nSpectrum bands (whole track):")
    for k, v in rep["spectrum"]["bands"].items():
        print(f"  {k:20s} {v['pct']:5.1f}%  {v['db_rel_total']:6.1f} dB")


if __name__ == "__main__":
    main()
