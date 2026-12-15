#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render_music.py - original score for the Xuefu Campus (Quanzhou No.1 Middle School) film.

Track: "刺桐晨光 · 学府" (Zayton Morning Light at Xuefu)
48.0 s | 120 BPM | 4/4 | 24 bars | 48 kHz stereo WAV

Run (from this directory):
    python render_music.py
Dependencies are kept locally in ./_pydeps (numpy, scipy, soundfile, pyloudnorm, pedalboard).
External audio assets and their licences are listed in README.md and LICENSES/.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
DEPS = HERE / "_pydeps"
if DEPS.exists() and str(DEPS) not in sys.path:
    sys.path.insert(0, str(DEPS))

import numpy as np
import soundfile as sf
from scipy import signal

import music_engine as me
from music_engine import SR, BEAT, BAR, N, DURATION

PIANO = me.PianoSampler()
ORCH = me.SustainSampler()


# ============================================================================
# Musical material
# ============================================================================
# 24 bars, each 2.0 s.  Chords are (name, local_start_beat, length_beats).
CHORDS = {
    1: [("Dadd9", 0, 4)],
    2: [("Bm7", 0, 4)],
    3: [("Gmaj7", 0, 4)],
    4: [("Asus4", 0, 2), ("A", 2, 2)],
    5: [("D", 0, 4)],
    6: [("A/C#", 0, 4)],
    7: [("Bm7", 0, 4)],
    8: [("Gmaj7", 0, 4)],
    9: [("D/F#", 0, 4)],
    10: [("Gmaj7", 0, 4)],
    11: [("Asus4", 0, 2), ("A", 2, 2)],
    12: [("D", 0, 4)],
    13: [("Bm7", 0, 4)],
    14: [("Gmaj7", 0, 4)],
    15: [("Em7", 0, 4)],
    16: [("Asus4", 0, 2), ("A", 2, 2)],
    17: [("D/F#", 0, 4)],
    18: [("Gmaj7", 0, 4)],
    19: [("A", 0, 4)],
    20: [("B", 0, 4)],
    21: [("E", 0, 4)],
    22: [("A", 0, 2), ("B", 2, 2)],
    23: [("Eadd9", 0, 4)],
    24: [("Eadd9", 0, 4)],
}

# Piano comping voicings (low -> high)
PV = {
    "Dadd9": ["D3", "A3", "E4", "F#4"],
    "D": ["D3", "A3", "D4", "F#4"],
    "A/C#": ["C#3", "A3", "C#4", "E4"],
    "Bm7": ["B2", "F#3", "A3", "D4"],
    "Gmaj7": ["G2", "D3", "B3", "F#4"],
    "D/F#": ["F#2", "D3", "A3", "D4"],
    "Asus4": ["A2", "E3", "A3", "D4"],
    "A": ["A2", "E3", "A3", "C#4"],
    "Em7": ["E2", "B2", "G3", "D4"],
    "B": ["B2", "F#3", "B3", "D#4"],
    "E": ["E2", "B2", "G#3", "B3"],
    "Eadd9": ["E2", "B2", "G#3", "F#4"],
}

# Pad voicings (warm, mid-register)
PADV = {
    "Dadd9": ["D3", "A3", "E4", "F#4"],
    "D": ["D3", "A3", "F#4", "A4"],
    "A/C#": ["C#3", "A3", "C#4", "E4"],
    "Bm7": ["B2", "F#3", "A3", "D4"],
    "Gmaj7": ["G2", "D3", "B3", "F#4"],
    "D/F#": ["F#2", "D3", "A3", "F#4"],
    "Asus4": ["A2", "E3", "A3", "D4"],
    "A": ["A2", "E3", "A3", "C#4"],
    "Em7": ["E3", "B3", "D4", "G4"],
    "B": ["B2", "F#3", "B3", "D#4"],
    "E": ["E3", "B3", "E4", "G#4"],
    "Eadd9": ["E3", "B3", "E4", "F#4"],
}

# String section voicings (cello / viola / violins).  Kept deliberately open and smooth.
STR_V = {
    "Dadd9": {"cello": ["D2", "A2"], "viola": ["F#3", "A3"], "violin": ["E4", "A4"]},
    "D": {"cello": ["D2", "A2"], "viola": ["F#3", "A3"], "violin": ["D4", "F#4", "A4"]},
    "A/C#": {"cello": ["C#2", "A2"], "viola": ["E3", "A3"], "violin": ["C#4", "E4", "A4"]},
    "Bm7": {"cello": ["B1", "F#2"], "viola": ["F#3", "A3"], "violin": ["B3", "D4", "F#4"]},
    "Gmaj7": {"cello": ["G1", "D2"], "viola": ["D3", "B3"], "violin": ["D4", "F#4", "B4"]},
    "D/F#": {"cello": ["F#2", "D3"], "viola": ["A3", "D4"], "violin": ["F#4", "A4", "D5"]},
    "Asus4": {"cello": ["A1", "E2"], "viola": ["E3", "A3"], "violin": ["D4", "E4", "A4"]},
    "A": {"cello": ["A1", "E2"], "viola": ["E3", "A3"], "violin": ["C#4", "E4", "A4"]},
    "Em7": {"cello": ["E2", "B2"], "viola": ["B3", "D4"], "violin": ["E4", "G4", "B4"]},
    "B": {"cello": ["B1", "F#2"], "viola": ["B3", "D#4"], "violin": ["F#4", "B4", "D#5"]},
    "E": {"cello": ["E2", "B2"], "viola": ["B3", "E4"], "violin": ["G#4", "B4", "E5"]},
    "Eadd9": {"cello": ["E2", "B2"], "viola": ["B3", "E4"], "violin": ["G#4", "B4", "E5"]},
}

# Nanyin pipa arpeggio tones (5 per chord), pitched for a bright plucked-lute register
PIPA_TONES = {
    "D": ["D4", "A4", "D5", "F#5", "A5"],
    "Dadd9": ["D4", "A4", "D5", "F#5", "A5"],
    "A/C#": ["C#4", "A4", "C#5", "E5", "A5"],
    "Bm7": ["B3", "F#4", "B4", "D5", "F#5"],
    "Gmaj7": ["G3", "D4", "G4", "B4", "D5"],
    "D/F#": ["F#4", "A4", "D5", "F#5", "A5"],
    "Asus4": ["A3", "E4", "A4", "D5", "E5"],
    "A": ["A3", "E4", "A4", "C#5", "E5"],
    "Em7": ["E3", "B3", "E4", "G4", "D5"],
    "B": ["B3", "F#4", "B4", "D#5", "F#5"],
    "E": ["E4", "B4", "E5", "G#5", "B5"],
}

# Six-note strum for the final Eadd9 chord
PIPA_FINAL_STRUM = ["E4", "B4", "E5", "F#5", "G#5", "B5"]

# Bass root notes per chord (MIDI): written as names for readability
BASS_ROOT = {
    "D": "D2", "Dadd9": "D2", "A/C#": "C#2", "Bm7": "B1", "Gmaj7": "G1",
    "D/F#": "F#1", "Asus4": "A1", "A": "A1", "Em7": "E1", "B": "B1", "E": "E1",
    "Eadd9": "E1",
}

# ---- The "morning hook" (4 bars).  Written in D major; transposed up a whole step for bars 21-22.
HOOK = [
    [("F#4", 0.00, 0.75), ("A4", 0.75, 0.25), ("B4", 1.00, 0.50), ("A4", 1.50, 0.50),
     ("F#4", 2.00, 0.50), ("E4", 2.50, 0.50), ("D4", 3.00, 0.50), ("E4", 3.50, 0.50)],
    [("F#4", 0.00, 0.50), ("A4", 0.50, 0.50), ("B4", 1.00, 0.50), ("D5", 1.50, 0.50),
     ("E5", 2.00, 0.75), ("D5", 2.75, 0.25), ("B4", 3.00, 0.50), ("A4", 3.50, 0.50)],
    [("A4", 0.00, 0.50), ("B4", 0.50, 0.50), ("D5", 1.00, 0.50), ("E5", 1.50, 0.50),
     ("C#5", 2.00, 0.50), ("B4", 2.50, 0.50), ("A4", 3.00, 0.50), ("E4", 3.50, 0.50)],
    [("D5", 0.00, 1.00), ("F#5", 1.00, 0.50), ("E5", 1.50, 0.50), ("D5", 2.00, 1.50)],
]
# Bar 20: dominant-of-the-new-key bridge (B major) carrying the lift into E major.
BRIDGE = [("D#5", 0.00, 1.00), ("F#5", 1.00, 0.50), ("E5", 1.50, 0.50),
          ("D#5", 2.00, 1.00), ("B4", 3.00, 0.50), ("F#4", 3.50, 0.50)]
# Bar 22: A -> B cadential figure
FINAL_LINE = [("A4", 0.00, 0.50), ("C#5", 0.50, 0.50), ("E5", 1.00, 0.50), ("C#5", 1.50, 0.50),
              ("D#5", 2.00, 0.50), ("F#5", 2.50, 0.50), ("B4", 3.00, 0.50), ("D#5", 3.50, 0.50)]


def nm(x) -> int:
    return me.note_to_midi(x) if isinstance(x, str) else int(round(x))


def tp(pitch, semitones: int) -> int:
    return nm(pitch) + semitones


def gb(bar: int, local_beat: float = 0.0) -> float:
    """Global beat index (0-based) for a bar (1-based)."""
    return (bar - 1) * 4.0 + local_beat


def gt(bar: int, local_beat: float = 0.0) -> float:
    """Time in seconds for a bar/beat position."""
    return gb(bar, local_beat) * BEAT


def step_t(bar: int, step: float) -> float:
    """Time in seconds for a 16th-note grid position (step 0..16)."""
    return gb(bar, step * 0.25) * BEAT


def ms(x: float) -> float:
    return x / 1000.0


# ============================================================================
# Reverb impulse responses
# ============================================================================
HALL_IR = me.make_reverb_ir(t60_low=3.2, t60_mid=2.9, t60_high=1.65, length=4.6, predelay=0.030,
                            low_cut=170.0, high_cut=10200.0, seed=2026)
PLATE_IR = me.make_reverb_ir(t60_low=1.05, t60_mid=0.95, t60_high=0.55, length=1.8, predelay=0.012,
                             low_cut=220.0, high_cut=9000.0, seed=77)


# ============================================================================
# Piano
# ============================================================================
def pn_hit(bus, t_sec, pitches, vel, dur_beats, roll=0.005, release=0.35, rng=None, gain=1.0,
           top_boost=0, layer=None):
    """Play a piano chord with a small roll, natural velocity scatter."""
    for i, p in enumerate(pitches):
        v = int(round(vel + (top_boost if i == len(pitches) - 1 else 0) + (rng.uniform(-2.2, 2.2) if rng is not None else 0)))
        v = int(np.clip(v, 1, 127))
        sig = PIANO.note(nm(p), v, dur_beats, release=release, gain=gain, layer=layer)
        tt = t_sec + i * roll + (rng.uniform(-0.0012, 0.0012) if rng is not None else 0.0)
        me.add_signal(bus, sig, max(0.0, tt), 1.0, 0.0)


def comp_bar(bus, bar, rng, on_vel=80, off_vel=58, off_gain=1.0, on_dur=0.36, off_dur=0.20,
             off_release=0.25, top_boost=2, off_roll=0.004):
    """Modern syncopated comping: downbeat chord + off-beat (eighth) stabs."""
    for chord, st, ln in CHORDS[bar]:
        voic = PV[chord]
        t0 = gt(bar, st) + rng.uniform(-0.002, 0.002)
        pn_hit(bus, t0, voic, on_vel, on_dur, roll=0.005, release=0.35, rng=rng, top_boost=top_boost)
        # short low root an octave-ish below the voicing for weight on the downbeat
        low_root = nm(voic[0]) - 12 if nm(voic[0]) > 36 else nm(voic[0])
        pn_hit(bus, t0 + 0.004, [low_root], int(on_vel * 0.86), 0.55, roll=0.0, release=0.4, rng=rng)
        for k, b in enumerate((0.5, 1.5, 2.5, 3.5)):
            if st + b < st + ln - 0.02:
                acc = (0, 4, -3, 2)[k]
                vo = voic[1:] if len(voic) > 3 else voic
                pn_hit(bus, gt(bar, st + b) + rng.uniform(-0.0025, 0.0025), vo, off_vel + acc, off_dur,
                       roll=off_roll, release=off_release, rng=rng, gain=off_gain, top_boost=1)


def render_piano():
    bus = me.new_bus()
    rng = np.random.default_rng(101)

    # ---- Intro (bars 1-4): spacious broken-chord piano, long pedalled ring ----
    intro = [
        # bar 1 - Dadd9
        (1, 0.00, "D2", 62, 4.0, 0.9), (1, 0.03, "A2", 48, 3.9, 0.9), (1, 0.00, "A3", 46, 3.9, 0.9),
        (1, 0.50, "E4", 40, 3.4, 0.9), (1, 1.00, "F#4", 45, 2.9, 0.9), (1, 1.50, "A4", 42, 2.4, 0.9),
        (1, 2.00, "D5", 46, 1.9, 0.9), (1, 2.50, "A4", 36, 1.4, 0.9), (1, 3.00, "F#4", 40, 0.95, 0.9),
        (1, 3.50, "E4", 36, 0.45, 0.9),
        # bar 2 - Bm7
        (2, 0.00, "B2", 58, 4.0, 0.9), (2, 0.02, "F#3", 46, 3.9, 0.9), (2, 0.50, "B3", 43, 3.4, 0.9),
        (2, 1.00, "D4", 47, 2.9, 0.9), (2, 1.50, "F#4", 44, 2.4, 0.9), (2, 2.00, "A4", 50, 1.9, 0.9),
        (2, 2.50, "F#4", 38, 1.4, 0.9), (2, 3.00, "D4", 42, 0.95, 0.9), (2, 3.50, "B3", 36, 0.45, 0.9),
        # bar 3 - Gmaj7
        (3, 0.00, "G2", 60, 4.0, 0.9), (3, 0.02, "D3", 48, 3.9, 0.9), (3, 0.50, "B3", 44, 3.4, 0.9),
        (3, 1.00, "D4", 48, 2.9, 0.9), (3, 1.50, "F#4", 46, 2.4, 0.9), (3, 2.00, "A4", 52, 1.9, 0.9),
        (3, 2.50, "B4", 50, 1.4, 0.9), (3, 3.00, "F#4", 40, 0.95, 0.9), (3, 3.50, "D4", 42, 0.45, 0.9),
        # bar 4 - Asus4 -> A, picking up into the groove
        (4, 0.00, "A2", 62, 2.1, 0.55), (4, 0.50, "E3", 45, 1.6, 0.7), (4, 1.00, "A3", 48, 1.1, 0.7),
        (4, 1.50, "D4", 46, 0.6, 0.7),
        (4, 2.00, "A2", 65, 2.0, 0.5), (4, 2.02, "E3", 52, 1.9, 0.5), (4, 2.50, "C#4", 51, 1.4, 0.5),
        (4, 3.00, "E4", 58, 0.95, 0.45), (4, 3.25, "A4", 54, 0.7, 0.4),
        (4, 3.50, "B4", 53, 0.46, 0.3), (4, 3.75, "C#5", 56, 0.25, 0.25),
    ]
    for bar, b, p, v, d, r in intro:
        sig = PIANO.note(nm(p), v, d, release=r)
        me.add_signal(bus, sig, gt(bar, b) + rng.uniform(-0.003, 0.003), 1.0, 0.0)

    # ---- Campus A1 (bars 5-8): syncopated comping ----
    for bar in range(5, 9):
        comp_bar(bus, bar, rng, on_vel=83, off_vel=59, off_gain=0.94, off_dur=0.19, off_release=0.24)

    # ---- Campus A2 (bars 9-12): comping continues under the xiao hook; add light hook reinforcement ----
    for bar in range(9, 13):
        comp_bar(bus, bar, rng, on_vel=82, off_vel=60, off_gain=0.95, off_dur=0.19, off_release=0.24)
    # Very light piano echo of the hook's first bar (bars 9, 11 accent) - keeps the tune in the ear without masking the xiao
    for bar, notes, semis in [(9, HOOK[0], 0), (11, HOOK[2], 0)]:
        for p, b, d in notes:
            sig = PIANO.note(tp(p, semis), 54, max(0.2, d * 0.95), release=0.3)
            me.add_signal(bus, sig, gt(bar, b) + rng.uniform(-0.003, 0.003), 0.9, 0.0)

    # small polished arpeggio lift at the end of bar 12 into the quiet section
    for b, p, v in [(2.75, "D5", 50), (3.0, "F#5", 54), (3.25, "A5", 58), (3.5, "E5", 48)]:
        sig = PIANO.note(nm(p), v, 0.5, release=0.8)
        me.add_signal(bus, sig, gt(12, b) + rng.uniform(-0.002, 0.002), 1.0, 0.0)

    # ---- Classroom interlude (bars 13-16): felt-like broken chords, lots of ring ----
    interlude = [
        (13, 0.00, "B2", 52, 4.0, 0.95), (13, 0.02, "F#3", 42, 3.8, 0.95), (13, 0.50, "B3", 44, 3.3, 0.95),
        (13, 1.00, "D4", 42, 2.8, 0.95), (13, 1.50, "F#4", 46, 2.3, 0.95), (13, 2.00, "A4", 47, 1.8, 0.95),
        (13, 2.50, "D4", 37, 1.3, 0.95), (13, 3.00, "A4", 42, 0.9, 0.95), (13, 3.50, "F#4", 38, 0.45, 0.95),
        (14, 0.00, "G2", 50, 4.0, 0.95), (14, 0.02, "D3", 40, 3.8, 0.95), (14, 0.50, "B3", 42, 3.3, 0.95),
        (14, 1.00, "D4", 40, 2.8, 0.95), (14, 1.50, "F#4", 44, 2.3, 0.95), (14, 2.00, "B4", 46, 1.8, 0.95),
        (14, 2.50, "D4", 36, 1.3, 0.95), (14, 3.00, "B4", 42, 0.9, 0.95), (14, 3.50, "F#4", 36, 0.45, 0.95),
        (15, 0.00, "E2", 50, 4.0, 0.95), (15, 0.02, "B2", 40, 3.8, 0.95), (15, 0.50, "G3", 42, 3.3, 0.95),
        (15, 1.00, "B3", 40, 2.8, 0.95), (15, 1.50, "D4", 44, 2.3, 0.95), (15, 2.00, "G4", 46, 1.8, 0.95),
        (15, 2.50, "B3", 36, 1.3, 0.95), (15, 3.00, "G4", 42, 0.9, 0.95), (15, 3.50, "D4", 37, 0.45, 0.95),
        (16, 0.00, "A2", 53, 4.0, 0.95), (16, 0.02, "E3", 42, 3.8, 0.95), (16, 0.50, "A3", 43, 3.3, 0.95),
        (16, 1.00, "D4", 44, 2.8, 0.95), (16, 1.50, "E4", 44, 2.3, 0.95),
        (16, 2.00, "A2", 54, 2.0, 0.85), (16, 2.25, "E3", 44, 1.7, 0.9), (16, 2.50, "C#4", 44, 1.45, 0.9),
        (16, 2.75, "E4", 48, 1.2, 0.85), (16, 3.00, "A4", 52, 0.95, 0.85), (16, 3.25, "E4", 46, 0.7, 0.8),
        (16, 3.50, "B4", 52, 0.46, 0.5), (16, 3.75, "C#5", 56, 0.25, 0.35),
    ]
    for bar, b, p, v, d, r in interlude:
        # The classroom interlude piano is the main harmonic voice here, so it is played with
        # a little more body while staying on the soft velocity layer (<= 72).
        v_int = int(min(72, round(v * 1.22 + 0.5)))
        sig = PIANO.note(nm(p), v_int, d, release=r)
        me.add_signal(bus, sig, gt(bar, b) + rng.uniform(-0.0035, 0.0035), 1.0, 0.0)

    # ---- Field climax (bars 17-22): comping + octave-doubled piano hook ----
    for bar in range(17, 23):
        comp_bar(bus, bar, rng, on_vel=87, off_vel=62, off_gain=0.93, on_dur=0.40, off_dur=0.20,
                 off_release=0.25, top_boost=3)

    climax_melody = {
        17: (HOOK[0], 0), 18: (HOOK[1], 0), 19: (HOOK[2], 0), 20: (BRIDGE, 0),
        21: (HOOK[0], 2), 22: (FINAL_LINE, 0),
    }
    for bar, (notes, semis) in climax_melody.items():
        for p, b, d in notes:
            midi = tp(p, semis)
            t = gt(bar, b) + rng.uniform(-0.002, 0.002)
            # main voice
            v_main = 97 + (4 if b == 0.0 else 0) + (2 if d >= 0.75 else 0)
            sig = PIANO.note(midi, int(np.clip(v_main + rng.uniform(-2, 2), 1, 127)), max(0.15, d * 0.94),
                             release=0.24)
            me.add_signal(bus, sig, t, 1.0, 0.0)
            # lower octave for weight and a singing body
            sig = PIANO.note(midi - 12, int(np.clip(75 + rng.uniform(-2, 2), 1, 127)), max(0.15, d * 0.94),
                             release=0.24)
            me.add_signal(bus, sig, t + 0.003, 0.74, 0.0)
            # upper octave: sparkle on selected bars (kept below F#6 to stay sweet)
            add_upper = False
            upper_gain = 0.0
            if bar in (21, 22):
                add_upper = True
                upper_gain = 0.36
            elif bar in (17, 18, 19) and d >= 0.5 and midi <= 76:
                add_upper = True
                upper_gain = 0.28
            if add_upper and midi + 12 <= 91:
                sig = PIANO.note(midi + 12, int(np.clip(75 + rng.uniform(-2, 2), 1, 127)), max(0.15, d * 0.94),
                                 release=0.22)
                me.add_signal(bus, sig, t - 0.002, upper_gain, 0.0)

    # ---- Final chord (bar 23, 44.0 s) and the soft closing motif (bar 24, 46.0 s) ----
    final_chord = [("E2", 107), ("B2", 99), ("E3", 99), ("G#3", 93), ("B3", 93),
                   ("E4", 97), ("G#4", 91), ("B4", 93), ("E5", 89), ("F#5", 81), ("B5", 77)]
    for i, (p, v) in enumerate(final_chord):
        sig = PIANO.note(nm(p), v, 3.2, release=1.7)
        me.add_signal(bus, sig, gt(23, 0.0) + i * 0.007 + rng.uniform(-0.001, 0.001), 1.0, 0.0)
    # closing motif: echo of the hook's rising fourth, now in E major, very soft and far away
    close = [(0.0, "G#4", 58, 0.7, 0.9), (0.25, "B4", 52, 0.7, 0.9), (0.5, "C#5", 56, 0.7, 0.9),
             (0.75, "B4", 50, 0.7, 0.9), (1.0, "G#4", 52, 0.7, 0.9), (1.25, "F#4", 48, 0.7, 0.9),
             (1.5, "E4", 54, 1.9, 1.3)]
    for b, p, v, d, r in close:
        sig = PIANO.note(nm(p), v, d, release=r)
        me.add_signal(bus, sig, gt(24, b) + rng.uniform(-0.004, 0.004), 0.92, 0.0)
    sig = PIANO.note(nm("E3"), 42, 2.1, release=1.4)
    me.add_signal(bus, sig, gt(24, 0.0) + 0.006, 0.95, 0.0)
    return bus


# ============================================================================
# Strings (VSCO 2 CE section samples)
# ============================================================================
def str_section(bus, inst, notes, t_beat, dur_beats, dyn, attack, release, swell, gain, rng, loud=None):
    n = len(notes)
    if n == 0:
        return
    pans = {
        "cello": np.linspace(-0.28, -0.12, n),
        "viola": np.linspace(0.13, 0.27, n),
        "violin": np.linspace(-0.34, 0.34, n),
    }[inst]
    base = {"cello": 0.86, "viola": 0.98, "violin": 0.96}[inst]
    for j, p in enumerate(notes):
        tt = t_beat * BEAT + rng.uniform(-0.006, 0.006) + (0.003 if inst == "cello" else 0.0)
        sig = ORCH.note(inst, nm(p), dur_beats, gain=gain * base, dyn=dyn, attack=attack, release=release,
                        swell=swell, loud=loud)
        me.add_signal(bus, sig, max(0.0, tt), 1.0, float(pans[j]))


def add_string_chord(bus, chord, gbeat, dur_beats, dyn, attack=0.2, release=0.6, swell=0.10,
                     gains=(1.0, 1.0, 1.0), rng=None, loud=None, voice_override=None, high_octave=False):
    voic = STR_V[chord] if voice_override is None else voice_override
    str_section(bus, "cello", voic["cello"], gbeat, dur_beats, dyn, attack, release, swell, gains[0], rng, loud)
    str_section(bus, "viola", voic["viola"], gbeat, dur_beats, dyn, attack, release, swell, gains[1], rng, loud)
    str_section(bus, "violin", voic["violin"], gbeat, dur_beats, dyn, attack, release, swell, gains[2], rng, loud)
    if high_octave:
        top = nm(voic["violin"][-1]) + 12
        if top <= 84:
            sig = ORCH.note("violin", top, dur_beats, gain=gains[2] * 0.48, dyn=max(0.55, dyn - 0.08),
                            attack=attack, release=release, swell=swell, loud=loud)
            me.add_signal(bus, sig, gbeat * BEAT + rng.uniform(-0.004, 0.004), 1.0, 0.05)


def render_strings():
    bus = me.new_bus()
    rng = np.random.default_rng(202)

    # ---- Intro: slow bloom into a wide, luminous pad ----
    dv = STR_V["Dadd9"]
    str_section(bus, "cello", dv["cello"], gb(1, 0.25), 3.75, 0.40, 0.9, 0.9, 0.22, 0.85, rng, loud=False)
    str_section(bus, "viola", dv["viola"], gb(1, 0.75), 3.25, 0.36, 0.8, 0.9, 0.22, 0.90, rng, loud=False)
    str_section(bus, "violin", dv["violin"], gb(1, 1.50), 2.50, 0.33, 0.7, 0.9, 0.22, 0.88, rng, loud=False)
    add_string_chord(bus, "Bm7", gb(2, 0), 4.05, 0.44, attack=0.35, release=0.75, swell=0.22,
                     gains=(0.86, 0.92, 0.90), rng=rng, loud=False)
    add_string_chord(bus, "Gmaj7", gb(3, 0), 4.05, 0.50, attack=0.30, release=0.70, swell=0.18,
                     gains=(0.86, 0.92, 0.92), rng=rng, loud=False)
    add_string_chord(bus, "Asus4", gb(4, 0), 2.04, 0.53, attack=0.22, release=0.26, swell=0.14,
                     gains=(0.90, 0.96, 0.95), rng=rng, loud=True)
    add_string_chord(bus, "A", gb(4, 2), 2.06, 0.61, attack=0.18, release=0.26, swell=0.10,
                     gains=(0.94, 1.0, 1.0), rng=rng, loud=True, high_octave=False)

    # ---- Campus groove (bars 5-12): sustained string bed ----
    dyn_by_bar = {5: 0.60, 6: 0.62, 7: 0.65, 8: 0.68, 9: 0.69, 10: 0.71, 11: 0.73, 12: 0.71}
    for bar in range(5, 13):
        dyn = dyn_by_bar[bar]
        for chord, st, ln in CHORDS[bar]:
            add_string_chord(bus, chord, gb(bar, st), ln + 0.02, dyn, attack=0.13, release=0.30 if bar < 11 else 0.42,
                             swell=0.10, gains=(0.80, 0.95, 1.0), rng=rng, loud=True)

    # ---- Classroom interlude (bars 13-16): soft warm strings ----
    for chord, st, ln, dyn, att, rel, sw in [
        ("Bm7", 0, 4.0, 0.42, 0.38, 0.85, 0.22), ("Gmaj7", 0, 4.0, 0.44, 0.36, 0.85, 0.22),
        ("Em7", 0, 4.0, 0.47, 0.34, 0.85, 0.22), ("Asus4", 0, 2.0, 0.50, 0.28, 0.3, 0.16),
        ("A", 2, 2.06, 0.58, 0.22, 0.26, 0.14),
    ]:
        bar = 13 + (0 if chord in ("Bm7",) else 1 if chord == "Gmaj7" else 2 if chord == "Em7" else 3)
        add_string_chord(bus, chord, gb(bar, st), ln, dyn, attack=att, release=rel, swell=sw,
                         gains=(0.88, 0.96, 0.88), rng=rng, loud=dyn >= 0.52)

    # ---- Field climax (bars 17-22) ----
    for bar, dyn, att, rel, sw, hi in [
        (17, 0.80, 0.09, 0.34, 0.06, False), (18, 0.83, 0.09, 0.34, 0.06, False),
        (19, 0.86, 0.08, 0.34, 0.06, True), (20, 0.92, 0.08, 0.15, 0.10, False),
        (21, 0.97, 0.06, 0.50, 0.06, False),
    ]:
        for chord, st, ln in CHORDS[bar]:
            add_string_chord(bus, chord, gb(bar, st), ln + 0.02, dyn, attack=att,
                             release=rel if (st + ln) >= 4 else 0.2, swell=sw, gains=(0.95, 1.0, 1.0),
                             rng=rng, loud=True, high_octave=hi and st == 0)
    for chord, st, ln, dyn in [("A", 0, 2.02, 0.92), ("B", 2, 2.02, 0.95)]:
        add_string_chord(bus, chord, gb(22, st), ln, dyn, attack=0.07, release=0.34 if st == 0 else 0.22,
                         swell=0.07, gains=(0.95, 1.0, 1.0), rng=rng, loud=True, high_octave=(st == 0))

    # ---- Tail (bars 23-24): final Eadd9 string bloom dissolving in reverb ----
    add_string_chord(bus, "Eadd9", gb(23, 0), 4.0, 0.84, attack=0.06, release=2.1, swell=0.18,
                     gains=(0.95, 1.0, 1.0), rng=rng, loud=True, high_octave=False)
    return bus


# ============================================================================
# Xiao (synthesised dongxiao/bamboo flute lead, with optional sampled flute body)
# ============================================================================
XIAO_FLUTE_BLEND = 0.24   # gain of the real flute doubling (set 0 to disable)


def render_xiao(flute_blend=None):
    if flute_blend is None:
        flute_blend = XIAO_FLUTE_BLEND
    bus = me.new_bus()
    rng = np.random.default_rng(303)

    # Event tuple: (bar, local_beat, pitch, dur_beats, dyn, opts)
    # opts: tongued=True forces re-articulation; vib / fall / scoop / rel / swell override expression.
    events = []

    # --- Intro xiao solo (bars 3-4) ---
    events += [
        (3, 0.00, "A4", 1.00, 0.55, {}), (3, 1.00, "B4", 0.50, 0.56, {}), (3, 1.50, "D5", 1.00, 0.64, {}),
        (3, 2.50, "B4", 0.50, 0.57, {}), (3, 3.00, "A4", 0.50, 0.54, {}), (3, 3.50, "F#4", 0.50, 0.52, {}),
        (4, 0.00, "E4", 0.75, 0.52, {"tongued": True, "scoop": -18}), (4, 0.75, "F#4", 0.25, 0.54, {}),
        (4, 1.00, "A4", 0.75, 0.57, {}), (4, 1.75, "B4", 0.25, 0.60, {}), (4, 2.00, "C#5", 0.50, 0.63, {}),
        (4, 2.50, "E5", 1.00, 0.74, {"vib": 17.0, "swell": 0.20}),
        (4, 3.50, "D5", 0.50, 0.64, {"rel": 0.16, "tongued": True}),
    ]

    # --- Campus A2: the hook (bars 9-12) ---
    hook_dyn = [
        [0.76, 0.78, 0.80, 0.78, 0.76, 0.74, 0.72, 0.74],
        [0.78, 0.80, 0.82, 0.84, 0.88, 0.84, 0.80, 0.78],
        [0.80, 0.82, 0.84, 0.86, 0.84, 0.82, 0.78, 0.76],
        [0.84, 0.88, 0.84, 0.81],
    ]
    for bi, bar in enumerate((9, 10, 11, 12)):
        for ni, (p, b, d) in enumerate(HOOK[bi]):
            opts = {"tongued": (ni == 0)}
            if bar == 12 and ni == len(HOOK[bi]) - 1:
                opts.update({"rel": 0.24, "vib": 15.0})
            events.append((bar, b, p, d, hook_dyn[bi][ni], opts))

    # --- Classroom interlude (bars 13-16) ---
    events += [
        (13, 0.00, "F#4", 1.00, 0.60, {}), (13, 1.00, "E4", 0.50, 0.58, {}), (13, 1.50, "D4", 0.50, 0.56, {}),
        (13, 2.00, "E4", 1.00, 0.60, {}), (13, 3.00, "F#4", 0.50, 0.62, {}), (13, 3.50, "A4", 0.50, 0.64, {}),
        (14, 0.00, "B4", 1.50, 0.68, {"vib": 15.0}), (14, 1.50, "A4", 0.50, 0.62, {}),
        (14, 2.00, "F#4", 0.50, 0.60, {}), (14, 2.50, "E4", 0.50, 0.58, {}),
        (14, 3.00, "D4", 1.00, 0.60, {"fall": -18.0, "rel": 0.2}),
        (15, 0.00, "E4", 1.00, 0.61, {"tongued": True}), (15, 1.00, "F#4", 0.50, 0.62, {}),
        (15, 1.50, "G4", 0.50, 0.62, {}), (15, 2.00, "B4", 1.00, 0.68, {}),
        (15, 3.00, "A4", 0.50, 0.64, {}), (15, 3.50, "F#4", 0.50, 0.61, {}),
        (16, 0.00, "E4", 0.75, 0.62, {"tongued": True}), (16, 0.75, "F#4", 0.25, 0.62, {}),
        (16, 1.00, "A4", 1.00, 0.66, {}), (16, 2.00, "B4", 0.50, 0.70, {}),
        (16, 2.50, "C#5", 0.50, 0.74, {}),
        (16, 3.00, "E5", 1.00, 0.82, {"vib": 16.0, "rel": 0.17, "swell": 0.15}),
    ]

    # --- Field climax (bars 17-22) ---
    climax_dyn = {
        17: [0.86, 0.88, 0.90, 0.88, 0.86, 0.85, 0.84, 0.86],
        18: [0.86, 0.88, 0.90, 0.90, 0.94, 0.90, 0.88, 0.86],
        19: [0.90, 0.90, 0.92, 0.94, 0.92, 0.90, 0.86, 0.88],
    }
    for bar, notes in ((17, HOOK[0]), (18, HOOK[1]), (19, HOOK[2])):
        for ni, (p, b, d) in enumerate(notes):
            events.append((bar, b, p, d, climax_dyn[bar][ni], {"tongued": (ni == 0)}))
    for ni, (p, b, d) in enumerate(BRIDGE):
        events.append((20, b, p, d, [0.92, 0.94, 0.90, 0.88, 0.84, 0.82][ni], {"tongued": (ni == 0)}))
    for ni, (p, b, d) in enumerate(HOOK[0]):
        events.append((21, b, tp(p, 2), d, [0.94, 0.94, 0.96, 0.94, 0.92, 0.90, 0.88, 0.90][ni],
                       {"tongued": (ni == 0)}))
    for ni, (p, b, d) in enumerate(FINAL_LINE):
        events.append((22, b, p, d, [0.90, 0.92, 0.95, 0.92, 0.94, 0.95, 0.90, 0.92][ni],
                       {"tongued": (ni == 0)}))

    # Pre-compute slur decisions
    prepared = []
    for e in events:
        bar, b, p, d, dyn, opts = e
        gbeat = gb(bar, b)
        prepared.append({"bar": bar, "b": b, "pitch": p, "midi": nm(p), "dur": d, "dyn": dyn, "opts": dict(opts),
                         "start": gbeat, "end": gbeat + d})

    prev = None
    for i, ev in enumerate(prepared):
        nxt = prepared[i + 1] if i + 1 < len(prepared) else None
        slur = False
        if prev is not None and not ev["opts"].get("tongued", False):
            gap = ev["start"] - prev["end"]
            interval = abs(ev["midi"] - prev["midi"])
            if -0.01 <= gap <= 0.06 and interval <= 5:
                slur = True
        if nxt is not None and not nxt["opts"].get("tongued", False):
            n_gap = nxt["start"] - ev["end"]
            n_interval = abs(nxt["midi"] - ev["midi"])
            has_next_slur = (-0.01 <= n_gap <= 0.06 and n_interval <= 5)
        else:
            has_next_slur = False
        opts = ev["opts"]
        dyn = float(opts.get("dyn", ev["dyn"]))
        midi = ev["midi"]
        dur_sec = ev["dur"] * BEAT
        if slur:
            dur_s = dur_sec + 0.028
            rel = 0.11
            attack = 0.030
            legato = True
            slide_from = me.hz(prev["midi"])
            interval = midi - prev["midi"]
            slide_time = opts.get("slide_time", 0.038 if abs(interval) <= 2 else (0.055 if abs(interval) <= 4 else 0.075))
            scoop = opts.get("scoop", 0.0)
        else:
            dur_s = dur_sec - 0.012 if dur_sec > 0.2 else dur_sec
            rel = opts.get("rel", 0.20 if ev["dur"] >= 1.0 else 0.15)
            attack = 0.055
            legato = False
            slide_from = None
            slide_time = 0.07
            scoop = opts.get("scoop", -22.0 if ev["dur"] >= 0.5 else -9.0)
        # let phrase-final long notes release gracefully
        if not has_next_slur:
            rel = max(rel, opts.get("rel", 0.22 if ev["dur"] >= 1.0 else 0.16))
        amp = 0.66 + 0.55 * dyn
        breath = 0.45 + 0.30 * dyn
        bright = 0.42 + 0.36 * dyn
        vdepth = opts.get("vib", (9.0 + 9.0 * dyn) * (0.88 if ev["dur"] < 0.5 else 1.0))
        vrate = 4.88 + rng.uniform(-0.16, 0.20)
        swell = opts.get("swell", 0.14 if ev["dur"] >= 0.75 else 0.07)
        fall = opts.get("fall", 0.0)
        # gentle rubato-like micro timing (lead plays a hair on top of the beat)
        t_play = ev["start"] * BEAT + rng.uniform(-0.003, 0.002)
        sig = me.make_xiao(me.hz(midi), dur=dur_s, amp=amp, breath=breath, bright=bright,
                           vib_rate=vrate, vib_depth=vdepth, attack=attack, release=rel,
                           slide_from=slide_from, slide_time=slide_time, scoop=scoop, fall=fall,
                           swell=swell, legato=legato, seed=5100 + i, vibrato_delay=0.17 if legato else 0.21,
                           vibrato_ramp=0.33)
        me.add_signal(bus, sig, t_play, 1.0, -0.045)
        if flute_blend > 0.0:
            fl = ORCH.note("flute", midi, max(0.12, dur_s / BEAT), gain=flute_blend, dyn=min(1.0, dyn + 0.02),
                           attack=0.035 if legato else 0.06, release=rel + 0.02, swell=0.0, loud=(dyn >= 0.62))
            fl = me.highpass(me.lowpass(fl, 3800, 2), 260, 2)
            me.add_signal(bus, fl, t_play + 0.004, 1.0, -0.045)
        prev = ev

    # --- Tail: final E5 resolves the D#5 of bar 22, held then gently dissolving ---
    e5 = nm("E5")
    durs = 1.75
    sig = me.make_xiao(me.hz(e5), dur=durs, amp=0.66 + 0.55 * 0.76, breath=0.45 + 0.30 * 0.76,
                       bright=0.42 + 0.36 * 0.76, vib_rate=4.95, vib_depth=15.5, attack=0.032, release=1.35,
                       slide_from=me.hz(nm("D#5")), slide_time=0.08, scoop=0.0, fall=-10.0, swell=0.10,
                       legato=True, seed=5999, vibrato_delay=0.17, vibrato_ramp=0.35)
    # shape the tail: sustain, then an exponential-ish dissolve from 1.2 s onward
    t_arr = np.arange(len(sig)) / SR
    tail_shape = np.ones(len(sig))
    fade_start = 0.9
    u = np.clip((t_arr - fade_start) / 2.05, 0.0, 1.0)
    tail_shape *= (0.5 + 0.5 * np.cos(np.pi * u)) ** 1.15
    sig *= tail_shape
    me.add_signal(bus, sig, gt(23, 0.0) + 0.004, 1.0, -0.045)
    if flute_blend > 0.0:
        fl = ORCH.note("flute", e5, 2.2, gain=flute_blend, dyn=0.78, attack=0.03, release=0.9, swell=0.0, loud=True)
        fl = me.highpass(me.lowpass(fl, 3800, 2), 260, 2)
        ft = np.arange(len(fl)) / SR
        fl *= (np.clip((1.0 - ft / 3.0), 0.0, 1.0) ** 1.3)[:, None]
        me.add_signal(bus, fl, gt(23, 0.0) + 0.006, 1.0, -0.045)
    return bus


# ============================================================================
# Nanyin-style pipa
# ============================================================================
ARP_A = [(0, 0), (2, 1), (4, 2), (6, 3), (7, 4), (8, 3), (10, 2), (12, 3), (14, 4), (15, 3)]
ARP_A_VAR = [(0, 0), (2, 1), (4, 2), (6, 3), (8, 3), (10, 2), (12, 3), (14, 4), (15, 2)]
ARP_B = [(0, 0), (2, 1), (3, 2), (4, 3), (6, 4), (7, 3), (8, 2), (10, 3), (11, 4), (12, 3), (14, 4), (15, 2)]


def pipa_step_weight(step: float) -> float:
    if step <= 0.01:
        return 1.0
    if abs(step - 8) < 0.01:
        return 0.88
    if abs(step - round(step / 4.0) * 4.0) < 0.01:
        return 0.78
    if abs(step - round(step / 2.0) * 2.0) < 0.01:
        return 0.68
    return 0.56


def pipa_pluck(bus, t_sec, pitch, ring, amp, bright, pan, rng, jitter=0.0035):
    sig = me.make_pipa(me.hz(nm(pitch)), ring=ring, amp=amp, bright=bright,
                       seed=int(rng.integers(1, 1_000_000)))
    me.add_signal(bus, sig, max(0.0, t_sec + rng.uniform(-jitter, jitter)), 1.0, pan)


def pipa_arp(bus, bar, chord, pattern, amp_scale, bright, ring, rng, tones=None, step_lo=0.0, step_hi=16.0,
             pan=0.14):
    tones = PIPA_TONES[chord] if tones is None else tones
    for step, idx in pattern:
        if step < step_lo or step >= step_hi:
            continue
        w = pipa_step_weight(step)
        # bars with 12 notes: keep the extra inner 16ths a bit lighter
        density = 0.86 if len(pattern) > 10 and w < 0.7 else 1.0
        amp = amp_scale * w * density * rng.uniform(0.92, 1.06)
        t = step_t(bar, step)
        pipa_pluck(bus, t, tones[idx], ring, amp, bright, pan + rng.uniform(-0.035, 0.035), rng,
                   jitter=0.003)


def render_pipa():
    bus = me.new_bus()
    rng = np.random.default_rng(505)

    # ---- A1 bars 5-6: 16th arpeggio ostinato; 7-8: Nanyin-style melodic call & answer ----
    pipa_arp(bus, 5, "D", ARP_A, amp_scale=0.46, bright=0.80, ring=0.62, rng=rng, pan=0.15)
    pipa_arp(bus, 6, "A/C#", ARP_A_VAR, amp_scale=0.46, bright=0.80, ring=0.62, rng=rng, pan=0.15)

    def pipa_melody_bar(bar, notes, amp_scale, bright, ring, pan=0.16):
        for p, b, d, dyn in notes:
            amp = amp_scale * dyn * rng.uniform(0.95, 1.04)
            rr = max(0.65, min(ring, d * BEAT + 0.35))
            pipa_pluck(bus, gt(bar, b), p, rr, amp, bright, pan + rng.uniform(-0.03, 0.03), rng, jitter=0.003)

    call = [("F#5", 0.0, 0.75, 1.0), ("A5", 0.75, 0.25, 0.74), ("B5", 1.0, 0.5, 0.94), ("A5", 1.5, 0.5, 0.80),
            ("F#5", 2.0, 0.5, 0.86), ("E5", 2.5, 0.5, 0.78), ("D5", 3.0, 0.5, 0.86), ("E5", 3.5, 0.5, 0.80)]
    answer = [("B4", 0.0, 0.5, 0.86), ("D5", 0.5, 0.5, 0.78), ("F#5", 1.0, 0.5, 0.88), ("A5", 1.5, 0.5, 0.80),
              ("B5", 2.0, 0.5, 0.95), ("A5", 2.5, 0.5, 0.82), ("F#5", 3.0, 0.5, 0.88), ("D5", 3.5, 0.5, 0.82)]
    pipa_melody_bar(7, call, amp_scale=0.52, bright=0.85, ring=0.95)
    pipa_melody_bar(8, answer, amp_scale=0.52, bright=0.85, ring=0.95)

    # ---- A2 bars 9-12: sparkling ostinato supporting the xiao hook ----
    pipa_arp(bus, 9, "D/F#", ARP_A, amp_scale=0.43, bright=0.80, ring=0.58, rng=rng, pan=0.15)
    pipa_arp(bus, 10, "Gmaj7", ARP_A_VAR, amp_scale=0.43, bright=0.80, ring=0.58, rng=rng, pan=0.15)
    # bar 11: Asus4 (first half) -> A (second half)
    pipa_arp(bus, 11, "Asus4", ARP_B, amp_scale=0.43, bright=0.81, ring=0.56, rng=rng, step_hi=8.0, pan=0.15)
    pipa_arp(bus, 11, "A", ARP_B, amp_scale=0.43, bright=0.81, ring=0.56, rng=rng, step_lo=8.0, pan=0.15)
    pipa_arp(bus, 12, "D", ARP_B, amp_scale=0.44, bright=0.81, ring=0.56, rng=rng, step_hi=15.0, pan=0.15)

    # ---- Classroom interlude: sparse, soft plucked harmonics ----
    inter = {
        13: [(2, "B4", 0.34), (6, "F#5", 0.34), (10, "D5", 0.35), (14, "A4", 0.32)],
        14: [(2, "D5", 0.33), (6, "B4", 0.34), (10, "F#5", 0.35), (14, "D5", 0.32)],
        15: [(2, "B4", 0.34), (6, "G4", 0.32), (10, "D5", 0.35), (14, "B4", 0.33)],
        16: [(2, "A4", 0.34), (6, "E5", 0.36), (10, "C#5", 0.36), (14, "E5", 0.40), (15, "A5", 0.42)],
    }
    for bar, items in inter.items():
        for step, p, amp in items:
            pipa_pluck(bus, step_t(bar, step), p, ring=1.9, amp=amp, bright=0.60, pan=0.20, rng=rng, jitter=0.004)

    # ---- Field climax bars 17-22 ----
    pipa_arp(bus, 17, "D/F#", ARP_B, amp_scale=0.59, bright=0.88, ring=0.58, rng=rng, pan=0.15)
    pipa_arp(bus, 18, "Gmaj7", ARP_A_VAR, amp_scale=0.58, bright=0.88, ring=0.58, rng=rng, pan=0.15)
    pipa_arp(bus, 19, "A", ARP_B, amp_scale=0.59, bright=0.88, ring=0.58, rng=rng, pan=0.15)
    # bar 20: first half ostinato, second half 32nd-note lunzhi (tremolo) on F#5, crescendo into the lift
    pipa_arp(bus, 20, "B", ARP_A, amp_scale=0.56, bright=0.86, ring=0.56, rng=rng, step_hi=8.0, pan=0.15)
    for k in range(16):
        b = 2.0 + k * 0.125
        amp = 0.24 + 0.26 * (k / 15.0) ** 1.15
        pipa_pluck(bus, gt(20, b), "F#5", ring=0.33, amp=amp, bright=0.86,
                   pan=0.15 + 0.004 * np.sin(k * 0.9), rng=rng, jitter=0.0025)
    # bar 21: full arpeggio in E
    pipa_arp(bus, 21, "E", ARP_B, amp_scale=0.59, bright=0.88, ring=0.58, rng=rng, pan=0.15)
    # bar 22: A first half arpeggio, then B-major tremolo climbing F#5 -> B5
    pipa_arp(bus, 22, "A", ARP_B, amp_scale=0.57, bright=0.88, ring=0.56, rng=rng, step_hi=8.0, pan=0.15)
    for k in range(16):
        b = 2.0 + k * 0.125
        p = "F#5" if k < 8 else "B5"
        amp = 0.26 + 0.26 * (k / 15.0) ** 1.1
        pipa_pluck(bus, gt(22, b), p, ring=0.33, amp=amp, bright=0.88,
                   pan=0.15 + 0.004 * np.sin(k * 0.9), rng=rng, jitter=0.0025)
    # bar 23: one resonant final strum on Eadd9
    for i, p in enumerate(PIPA_FINAL_STRUM):
        pipa_pluck(bus, gt(23, 0.0) + i * 0.012, p, ring=2.6, amp=0.47, bright=0.86, pan=0.13, rng=rng,
                   jitter=0.0015)
    return bus


# ============================================================================
# Warm synth pad
# ============================================================================
def pad_chord(bus, chord, gbeat, dur_beats, amp, bright, attack, release, rng, voices=None, gain=1.0):
    notes = PADV[chord] if voices is None else voices
    pan_list = [-0.30, 0.30, -0.12, 0.18, 0.0, -0.2]
    dur_sec = dur_beats * BEAT
    for j, p in enumerate(notes):
        f = me.hz(nm(p))
        sig = me.make_pad_note(f, dur_sec, amp=amp, bright=bright, attack=attack, release=release, detune=0.006,
                               seed=7100 + int(rng.integers(0, 9999)), lfo_rate=0.17 + 0.03 * j)
        me.add_signal(bus, sig, gbeat * BEAT + rng.uniform(-0.004, 0.004), gain, pan_list[j % len(pan_list)])


def render_pad():
    bus = me.new_bus()
    rng = np.random.default_rng(606)

    # Intro
    pad_chord(bus, "Dadd9", gb(1, 0), 4.05, 0.55, 0.32, 1.10, 1.4, rng)
    pad_chord(bus, "Bm7", gb(2, 0), 4.05, 0.55, 0.35, 0.6, 1.0, rng)
    pad_chord(bus, "Gmaj7", gb(3, 0), 4.05, 0.56, 0.38, 0.5, 0.9, rng)
    pad_chord(bus, "Asus4", gb(4, 0), 2.03, 0.54, 0.40, 0.45, 0.5, rng)
    pad_chord(bus, "A", gb(4, 2), 2.05, 0.56, 0.43, 0.35, 0.45, rng)

    # Groove
    for bar in range(5, 13):
        for chord, st, ln in CHORDS[bar]:
            pad_chord(bus, chord, gb(bar, st), ln + 0.03, 0.50, 0.44 if bar < 9 else 0.47,
                      attack=0.16, release=0.42, rng=rng)

    # Interlude
    for bar, dyn, att, rel in [(13, 0.58, 0.5, 1.1), (14, 0.58, 0.5, 1.1), (15, 0.60, 0.5, 1.1)]:
        for chord, st, ln in CHORDS[bar]:
            pad_chord(bus, chord, gb(bar, st), ln + 0.03, dyn, 0.32, att, rel, rng=rng)
    pad_chord(bus, "Asus4", gb(16, 0), 2.03, 0.60, 0.35, 0.4, 0.5, rng)
    pad_chord(bus, "A", gb(16, 2), 2.05, 0.62, 0.38, 0.3, 0.4, rng)

    # Climax
    for bar in range(17, 23):
        for chord, st, ln in CHORDS[bar]:
            pad_chord(bus, chord, gb(bar, st), ln + 0.03, 0.58, 0.55, attack=0.10, release=0.35, rng=rng)

    # Tail
    pad_chord(bus, "Eadd9", gb(23, 0), 4.4, 0.64, 0.50, attack=0.08, release=2.6, rng=rng)
    return bus


# ============================================================================
# Electronic / pop bass
# ============================================================================
# pattern entries: (step in 16ths, length in 16ths, semitone offset from chord root, velocity, brightness delta)
BASS_PATTERNS = {
    "A1": [(0, 1.7, 0, 0.84, 0.00), (2, 1.6, 0, 0.55, 0.00), (4, 1.6, 0, 0.70, 0.00), (6, 1.6, 12, 0.65, 0.10),
           (8, 1.7, 0, 0.84, 0.00), (10, 1.6, 0, 0.55, 0.00), (12, 1.6, 7, 0.65, -0.04), (14, 1.6, 12, 0.66, 0.10)],
    "A2": [(0, 1.7, 0, 0.90, 0.02), (2, 1.45, 0, 0.56, 0.00), (3, 1.2, 0, 0.52, 0.00), (4, 1.55, 0, 0.74, 0.02),
           (6, 1.5, 12, 0.68, 0.12), (8, 1.7, 0, 0.90, 0.02), (10, 1.45, 0, 0.56, 0.00), (11, 1.2, 7, 0.54, -0.05),
           (12, 1.55, 0, 0.74, 0.02), (14, 1.5, 12, 0.68, 0.12)],
    "C1": [(0, 1.65, 0, 1.00, 0.10), (2, 1.35, 0, 0.65, 0.03), (3, 1.15, 0, 0.62, 0.04), (4, 1.5, 0, 0.84, 0.05),
           (6, 1.5, 12, 0.77, 0.14), (8, 1.65, 0, 0.95, 0.08), (10, 1.4, 0, 0.63, 0.03), (11, 1.2, 7, 0.62, -0.04),
           (12, 1.5, 0, 0.84, 0.05), (14, 1.5, 12, 0.75, 0.14), (15, 1.15, 7, 0.60, -0.04)],
    "Cbuild": [(0, 1.72, 0, 0.82, 0.02), (2, 1.7, 0, 0.86, 0.03), (4, 1.7, 0, 0.90, 0.05), (6, 1.65, 12, 0.84, 0.12),
               (8, 1.7, 0, 0.94, 0.08), (10, 1.7, 0, 0.96, 0.09), (12, 1.7, 0, 0.98, 0.10), (14, 1.6, 12, 0.92, 0.14),
               (15, 1.1, 12, 0.86, 0.15)],
    "C2": [(0, 1.7, 0, 1.00, 0.10), (2, 1.45, 0, 0.66, 0.02), (4, 1.7, 0, 0.90, 0.06), (6, 1.5, 12, 0.78, 0.14),
           (8, 1.7, 0, 0.96, 0.08), (10, 1.45, 0, 0.66, 0.02), (12, 1.7, 0, 0.90, 0.06), (14, 1.5, 12, 0.78, 0.14),
           (15, 1.1, 0, 0.60, 0.02)],
}


def chord_at_step(bar, step) -> str:
    """Chord active at a 16th-note step (0..16) of a bar."""
    beat = step * 0.25
    for chord, st, ln in CHORDS[bar]:
        if st - 1e-6 <= beat < st + ln - 1e-6:
            return chord
    return CHORDS[bar][-1][0]


def render_bass():
    bus = me.new_bus()
    rng = np.random.default_rng(707)

    def bass_bar(bar, pattern_name, amp_scale=0.62, bright=0.46, sub=1.0, mid=0.86):
        pattern = BASS_PATTERNS[pattern_name]
        for step, length, offset, vel, bdelta in pattern:
            chord = chord_at_step(bar, step)
            # find the end of the chord segment in steps to avoid notes crossing a chord boundary
            boundary = 16.0
            beat = step * 0.25
            for c, st, ln in CHORDS[bar]:
                if c == chord and st - 1e-6 <= beat < st + ln - 1e-6:
                    boundary = (st + ln) * 4.0
                    break
            ln_steps = min(length, boundary - step)
            root = nm(BASS_ROOT[chord]) + offset
            f = me.hz(root)
            dur_s = max(0.075, ln_steps * 0.125 - 0.012)
            sig = me.make_bass(f, dur_s, amp=amp_scale * vel, bright=float(np.clip(bright + bdelta, 0.05, 0.95)),
                               sub=sub, mid=mid, style="pluck", seed=int(rng.integers(1, 1_000_000)))
            me.add_signal(bus, sig, step_t(bar, step) + rng.uniform(-0.0015, 0.0015), 1.0, 0.0)

    # Groove A1 / A2
    for bar in range(5, 9):
        bass_bar(bar, "A1", amp_scale=0.57, bright=0.44, sub=0.90, mid=0.86)
    for bar in range(9, 12):
        bass_bar(bar, "A2", amp_scale=0.62, bright=0.46, mid=0.86)
    bass_bar(12, "A2", amp_scale=0.63, bright=0.48, mid=0.86)

    # Climax 17-22
    for bar in range(17, 20):
        bass_bar(bar, "C1", amp_scale=0.65, bright=0.50, mid=0.92)
    bass_bar(20, "Cbuild", amp_scale=0.66, bright=0.52, mid=0.95)
    for bar in (21, 22):
        bass_bar(bar, "C2", amp_scale=0.67, bright=0.55, mid=0.95)

    # Tail: a long, warm E1 under the final chord that dissolves with the picture
    sig = me.make_bass(me.hz(nm("E1")), 2.1, amp=0.64, bright=0.25, sub=1.0, mid=0.65, style="pluck", seed=7777)
    ft = np.arange(len(sig)) / SR
    fade = np.clip((3.1 - ft) / 2.6, 0.0, 1.0)
    sig *= (0.5 + 0.5 * np.cos(np.pi * (1.0 - fade))) ** 1.2
    me.add_signal(bus, sig, gt(23, 0.0) + 0.002, 1.0, 0.0)
    return bus


# ============================================================================
# Electronic / hybrid drum kit (all drums synthesised natively, plus VSCO crash cymbal)
# ============================================================================
def render_drums():
    rng = np.random.default_rng(808)
    kick_bus = me.new_bus()
    snare_bus = me.new_bus()
    hat_bus = me.new_bus()
    kick_times = []

    kickA = me.make_kick("A", seed=1)
    kickB = me.make_kick("B", seed=2)
    snA = me.make_snare("A", seed=3)
    snB = me.make_snare("B", seed=4)
    claps = [me.make_clap(5), me.make_clap(6), me.make_clap(7)]
    closed = [me.make_hat(seed=10 + i) for i in range(8)]
    openh = [me.make_hat(seed=20 + i, open_=True) for i in range(4)]
    shakers = [me.make_shaker(seed=30 + i, accent=False) for i in range(4)]
    shakers_acc = [me.make_shaker(seed=40 + i, accent=True) for i in range(4)]
    tambs = [me.make_tambourine_hit(50 + i) for i in range(3)]
    rims = [me.make_rim(60 + i) for i in range(2)]
    toms = {50: me.make_tom(50, seed=70), 45: me.make_tom(45, seed=71), 40: me.make_tom(40, seed=72)}

    KG, SNG, CLG, HATG, OHG, SHG, TBG, RIMG, TOMG = 0.70, 0.40, 0.26, 0.24, 0.27, 0.56, 0.26, 0.27, 0.44

    def k_hit(bar, step, vel, variant="A"):
        t = step_t(bar, step) + rng.uniform(-0.0015, 0.0015)
        me.add_signal(kick_bus, kickA if variant == "A" else kickB, t, KG * vel, 0.0)
        kick_times.append(t)

    def s_hit(bar, step, vel, variant="A", clap=0.0, jitter=0.003):
        t = step_t(bar, step) + rng.uniform(-jitter, jitter)
        me.add_signal(snare_bus, snA if variant == "A" else snB, t, SNG * vel, rng.uniform(-0.02, 0.02))
        if clap > 0.0:
            cl = claps[int(rng.integers(0, len(claps)))]
            me.add_signal(snare_bus, cl, t + 0.001, CLG * clap, rng.uniform(-0.04, 0.04))

    def h_hit(bar, step, vel, kind="closed"):
        t = step_t(bar, step) + rng.uniform(-0.0022, 0.0022)
        if kind == "open":
            sig = openh[int(rng.integers(0, len(openh)))]
            me.add_signal(hat_bus, sig, t, OHG * vel, 0.26 + rng.uniform(-0.025, 0.025))
        else:
            sig = closed[int(rng.integers(0, len(closed)))]
            me.add_signal(hat_bus, sig, t, HATG * vel, 0.26 + rng.uniform(-0.025, 0.025))

    def sh_hit(bar, step, vel, accent=False):
        t = step_t(bar, step) + rng.uniform(-0.003, 0.003)
        sig = (shakers_acc if accent else shakers)[int(rng.integers(0, 4))]
        me.add_signal(hat_bus, sig, t, SHG * vel, -0.28 + rng.uniform(-0.03, 0.03))

    def tb_hit(bar, step, vel):
        t = step_t(bar, step) + rng.uniform(-0.003, 0.003)
        me.add_signal(hat_bus, tambs[int(rng.integers(0, len(tambs)))], t, TBG * vel, 0.22 + rng.uniform(-0.03, 0.03))

    def tom_hit(bar, step, tom_midi, vel, step_shift=0.0):
        t = step_t(bar, step + step_shift) + rng.uniform(-0.002, 0.002)
        pan = {50: 0.24, 45: 0.0, 40: -0.24}[tom_midi]
        me.add_signal(snare_bus, toms[tom_midi], t, TOMG * vel, pan)

    def rim_hit(bar, step, vel):
        t = step_t(bar, step) + rng.uniform(-0.003, 0.003)
        me.add_signal(snare_bus, rims[int(rng.integers(0, len(rims)))], t, RIMG * vel, -0.18 + rng.uniform(-0.02, 0.02))

    # ---- Kicks ----
    basic = [(0, 1.0), (6, 0.82), (8, 0.93), (11, 0.72)]
    for bar in (5, 6):
        for step, vel in basic:
            k_hit(bar, step, vel, "A")
    for bar in (7, 8):
        for step, vel in basic:
            k_hit(bar, step, vel, "B")
    for bar in (9, 10, 11):
        for step, vel in [(0, 1.0), (3, 0.50), (6, 0.82), (8, 0.93), (11, 0.72), (14, 0.64)]:
            k_hit(bar, step, vel, "B")
    for step, vel in [(0, 1.0), (3, 0.50), (6, 0.82), (8, 0.93), (11, 0.72)]:
        k_hit(12, step, vel, "B")
    # Interlude: no kit.  A soft pickup snare appears at the very end of bar 16.
    for bar in (17, 18, 19):
        for step, vel in [(0, 1.0), (3, 0.55), (6, 0.84), (8, 0.94), (11, 0.76), (14, 0.68)]:
            k_hit(bar, step, vel, "B")
    for step, vel in [(0, 1.0), (4, 0.90), (6, 0.65), (8, 1.0), (12, 0.92), (14, 0.72)]:
        k_hit(20, step, vel, "B")
    for bar in (21, 22):
        for step, vel in [(0, 1.0), (4, 0.96), (8, 1.0), (12, 0.97)]:
            k_hit(bar, step, vel, "B")
    k_hit(23, 0, 0.90, "A")

    # ---- Snares / claps ----
    for bar in (5, 6, 7, 8):
        cl = 0.25 if bar == 8 else 0.0
        s_hit(bar, 4, 0.80, "A" if bar % 2 else "B", clap=cl)
        s_hit(bar, 12, 0.85, "A" if bar % 2 else "B", clap=cl)
    for bar in (9, 10, 11, 12):
        s_hit(bar, 4, 0.88, "A", clap=0.46)
        s_hit(bar, 12, 0.90, "B", clap=0.50)
    s_hit(9, 15, 0.18, "B")
    s_hit(10, 7, 0.15, "A")
    s_hit(11, 15, 0.20, "B")
    # bar 12 fill (tom run below) plus light snare ghost at the very end
    s_hit(12, 15, 0.28, "A")
    # bar 16 pickup: a quiet 16th-note snare roll growing into the climax
    for step, vel in [(12, 0.16), (13, 0.22), (14, 0.30), (15, 0.40)]:
        s_hit(16, step, vel, "A")
    # Climax 17-19
    for bar in (17, 18, 19):
        s_hit(bar, 4, 0.95, "A", clap=0.64)
        s_hit(bar, 12, 0.96, "B", clap=0.67)
        s_hit(bar, 15, 0.25, "B")
    s_hit(18, 7, 0.20, "A")
    s_hit(19, 7, 0.20, "A")
    # Bar 20: backbeat + 16th snare roll crescendo on beats 3-4
    s_hit(20, 4, 0.94, "B", clap=0.60)
    s_hit(20, 12, 0.96, "A", clap=0.65)
    for step, vel in [(8, 0.28), (9, 0.34), (10, 0.40), (11, 0.48), (12, 0.56), (13, 0.66), (14, 0.77), (15, 0.90)]:
        s_hit(20, step, vel, "B", jitter=0.002)
    # Bar 21
    s_hit(21, 4, 0.97, "A", clap=0.70)
    s_hit(21, 12, 0.98, "B", clap=0.72)
    s_hit(21, 15, 0.25, "B")
    # Bar 22
    s_hit(22, 4, 0.96, "A", clap=0.68)
    s_hit(22, 12, 0.98, "B", clap=0.70)
    s_hit(22, 11, 0.25, "A")

    # ---- Toms ----
    tom_hit(8, 14, 50, 0.68)
    tom_hit(8, 15, 45, 0.74)
    tom_hit(12, 13, 50, 0.74)
    tom_hit(12, 14, 45, 0.80)
    tom_hit(12, 15, 40, 0.86)
    tom_hit(19, 14, 50, 0.50)
    tom_hit(19, 15, 45, 0.55)
    tom_hit(22, 13, 50, 0.78)
    tom_hit(22, 14, 45, 0.84)
    tom_hit(22, 15, 40, 0.90)

    # ---- Rim clicks (A1 off-beat detail) ----
    for bar in (5, 6, 7, 8):
        rim_hit(bar, 10, 0.55)

    # ---- Closed / open hats ----
    # A1 bars 5-7: eighth-note hats with quiet 16th ghosts
    for bar in (5, 6, 7):
        for step in range(0, 16, 2):
            h_hit(bar, step, 0.48 if step % 4 == 0 else 0.66, "closed")
        for step in (3, 7, 11, 15):
            h_hit(bar, step, 0.28, "closed")
    # bar 8: same but open hat at 14
    for step in range(0, 16, 2):
        if step == 14:
            h_hit(8, 14, 0.55, "open")
        else:
            h_hit(8, step, 0.48 if step % 4 == 0 else 0.66, "closed")
    for step in (3, 7, 11):
        h_hit(8, step, 0.28, "closed")
    # A2 bars 9-12: driving 16ths, open hat on the last off-beat
    for bar in (9, 10, 11):
        for step in range(16):
            if step == 14:
                h_hit(bar, step, 0.62, "open")
            elif step % 4 == 0:
                h_hit(bar, step, 0.44, "closed")
            elif step % 4 == 2:
                h_hit(bar, step, 0.62, "closed")
            else:
                h_hit(bar, step, 0.28, "closed")
    for step in range(12):
        if step % 4 == 0:
            h_hit(12, step, 0.44, "closed")
        elif step % 4 == 2:
            h_hit(12, step, 0.62, "closed")
        else:
            h_hit(12, step, 0.28, "closed")
    # Climax 17-19
    for bar in (17, 18, 19):
        for step in range(16):
            if step == 14:
                h_hit(bar, step, 0.64, "open")
            elif step % 4 == 0:
                h_hit(bar, step, 0.46, "closed")
            elif step % 4 == 2:
                h_hit(bar, step, 0.64, "closed")
            else:
                h_hit(bar, step, 0.30, "closed")
    # Bar 20: 16ths with a crescendo ramp
    for step in range(16):
        f = 0.80 + 0.30 * (step / 15.0)
        if step == 14:
            h_hit(20, step, 0.62 * f, "open")
        elif step % 4 == 0:
            h_hit(20, step, 0.46 * f, "closed")
        elif step % 4 == 2:
            h_hit(20, step, 0.64 * f, "closed")
        else:
            h_hit(20, step, 0.30 * f, "closed")
    # Bars 21-22: four-on-the-floor lift with open hats on every off-beat eighth
    for bar in (21, 22):
        for step in (2, 6, 10, 14):
            if bar == 22 and step > 12:
                continue
            h_hit(bar, step, 0.64, "open")
        for step in (0, 1, 3, 4, 5, 7, 8, 9, 11, 12, 13, 15):
            if bar == 22 and step > 12:
                continue
            h_hit(bar, step, 0.46 if step % 4 == 0 else 0.30, "closed")

    # ---- Shaker ----
    for bar in (7, 8):
        for step in range(0, 16, 2):
            acc = step % 4 == 2
            sh_hit(bar, step, (0.86 if acc else 0.60) * (1.0 if bar == 7 else 1.08), accent=acc)
    for bar in (9, 10, 11, 12):
        for step in range(16):
            if bar == 12 and step >= 12:
                continue
            if step % 4 == 2:
                sh_hit(bar, step, 0.94, accent=True)
            elif step % 4 == 0:
                sh_hit(bar, step, 0.64, accent=False)
            else:
                sh_hit(bar, step, 0.46, accent=False)
    for bar in (17, 18, 19, 20, 21, 22):
        for step in range(16):
            if bar == 22 and step >= 12:
                continue
            f = (0.84 + 0.26 * (step / 15.0)) if bar == 20 else 1.0
            if step % 4 == 2:
                sh_hit(bar, step, 0.95 * f, accent=True)
            elif step % 4 == 0:
                sh_hit(bar, step, 0.67 * f, accent=False)
            else:
                sh_hit(bar, step, 0.48 * f, accent=False)

    # ---- Tambourine on backbeats (A2 + climax) ----
    for bar in (9, 10, 11, 12):
        tb_hit(bar, 4, 0.45)
        tb_hit(bar, 12, 0.47)
    for bar in (17, 18, 19, 20, 21, 22):
        tb_hit(bar, 4, 0.60)
        tb_hit(bar, 12, 0.62)

    return {"kick": kick_bus, "snare": snare_bus, "hats": hat_bus, "kick_times": kick_times}


# ============================================================================
# Crash cymbals (VSCO sampled) and glockenspiel sparkles
# ============================================================================
def render_cymbals():
    bus = me.new_bus()
    ff = me.load_percussion("crash_ff")
    mp = me.load_percussion("crash_mp")
    events = [(8.0, ff, 0.30), (16.0, mp, 0.22), (32.0, ff, 0.46), (40.0, ff, 0.54), (44.0, ff, 0.58)]
    for t, sample, gain in events:
        me.add_signal(bus, sample, t, gain, 0.0)
    return bus


def render_glock():
    bus = me.new_bus()
    samples = {79: me.load_percussion("G5"), 84: me.load_percussion("C6")}
    rng = np.random.default_rng(909)

    def g_hit(t_sec, pitch, gain, pan=0.0):
        midi = nm(pitch)
        root = 79 if abs(midi - 79) <= abs(midi - 84) else 84
        # VSCO's glockenspiel files are named at written pitch and sound one octave higher (G5 -> G6,
        # C6 -> C7; verified by FFT).  Compensate by -12 semitones so note names here are sounding pitch.
        ratio = 2.0 ** ((midi - 12 - root) / 12.0)
        x = samples[root]
        n_in = min(len(x), int(5.0 * ratio * SR) + 96)
        seg = me.pitch_shift(x[:n_in], ratio)
        seg = me.env_fade(seg, 0.002, 0.35)
        me.add_signal(bus, seg, t_sec + rng.uniform(-0.003, 0.003), gain, pan)

    events = [
        # intro
        (1, 2.0, "D6", 0.15), (2, 2.0, "A5", 0.11), (3, 3.0, "B5", 0.10), (4, 3.0, "A5", 0.12),
        (4, 3.5, "C#6", 0.14),
        # A1/A2
        (8, 2.0, "A5", 0.08), (9, 3.5, "D6", 0.10), (11, 3.5, "E6", 0.09), (12, 0.0, "D6", 0.11),
        (12, 3.0, "A5", 0.08),
        # interlude
        (13, 2.0, "F#5", 0.10), (15, 2.0, "B5", 0.11), (16, 1.0, "E6", 0.10), (16, 2.0, "A5", 0.10),
        (16, 3.0, "C#6", 0.11),
        # climax
        (17, 0.0, "D6", 0.11), (18, 2.0, "E6", 0.085), (19, 0.0, "A5", 0.09), (19, 2.5, "C#6", 0.075),
        (21, 0.0, "E6", 0.12), (21, 2.0, "B5", 0.08), (22, 2.0, "D#6", 0.09), (22, 3.0, "F#6", 0.07),
        (23, 0.0, "E6", 0.125), (23, 0.0, "B5", 0.09), (24, 0.0, "E6", 0.08), (24, 0.5, "B5", 0.065),
    ]
    for bar, b, p, g in events:
        g_hit(gt(bar, b), p, g, pan=0.16 if (bar + int(b * 4)) % 2 else -0.12)
    return bus


# ============================================================================
# Mix, master, export
# ============================================================================
import pyloudnorm as pyln
import pedalboard as pbd


def integrated_lufs(x: np.ndarray) -> float:
    meter = pyln.Meter(SR)
    return float(meter.integrated_loudness(np.ascontiguousarray(x.astype(np.float64))))


def true_peak_linear(x: np.ndarray, oversample: int = 4) -> float:
    y = signal.resample_poly(x, oversample, 1, axis=0)
    return float(np.max(np.abs(y)))


def true_peak_db(x: np.ndarray) -> float:
    return float(20.0 * np.log10(max(true_peak_linear(x), 1e-12)))


def pb_process(proc, x: np.ndarray) -> np.ndarray:
    arr = np.ascontiguousarray(x.T.astype(np.float32))  # pedalboard wants (channels, samples)
    out = proc(arr, SR)
    return np.ascontiguousarray(np.asarray(out).T.astype(np.float64))


def sidechain_env(kick_times, depth, release=0.085, length=0.34):
    """Smooth post-kick ducking envelope (1.0 = no ducking)."""
    env = np.ones(N)
    L = int(length * SR)
    tt = np.arange(L) / SR
    shape = np.where(tt < 0.006, tt / 0.006, np.exp(-(tt - 0.006) / release))
    shape = np.clip(shape, 0.0, 1.0) * np.clip((length - tt) / 0.08, 0.0, 1.0)
    for tk in kick_times:
        i0 = int(round((tk - 0.001) * SR))
        if i0 < 0 or i0 >= N:
            continue
        m = min(L, N - i0)
        env[i0:i0 + m] = np.minimum(env[i0:i0 + m], 1.0 - depth * shape[:m])
    return env


MIX_CFG = {
    "gain": {"piano": 0.90, "strings": 0.75, "xiao": 1.22, "pipa": 1.10, "pad": 0.50,
             "bass": 0.82, "kick": 0.95, "snare": 1.32, "hats": 3.30, "cym": 1.25, "glock": 4.00},
    "hall": {"piano": 0.15, "strings": 0.19, "xiao": 0.21, "pipa": 0.11, "pad": 0.14,
             "glock": 0.34, "cym": 0.13, "snare": 0.03, "hats": 0.015},
    "plate": {"snare": 0.22, "hats": 0.055, "pipa": 0.04, "glock": 0.045},
    "delay": {"xiao": 0.045, "piano": 0.026, "pipa": 0.020, "glock": 0.095},
    "sc": {"bass": 0.36, "pad": 0.25, "strings": 0.10},
    "target_lufs": -16.4,
    "ceiling_db": -1.7,
    "comp_threshold": -15.0,
    "comp_ratio": 1.5,
    "fade_start": 46.78,
    "fade_end": 47.46,
}


def final_fade_curve(fade_start=None, fade_end=None):
    if fade_start is None:
        fade_start = MIX_CFG["fade_start"]
    if fade_end is None:
        fade_end = MIX_CFG["fade_end"]
    t = np.arange(N) / SR
    env = np.ones(N)
    fi = 0.02
    env[t < fi] = me.smoothstep(t[t < fi] / fi)
    m = (t >= fade_start) & (t < fade_end)
    u = (t[m] - fade_start) / (fade_end - fade_start)
    env[m] = (0.5 + 0.5 * np.cos(np.pi * u)) ** 1.25
    env[t >= fade_end] = 0.0
    return env[:, None]


def build_mix(buses, kick_times, cfg=None, verbose=True):
    if cfg is None:
        cfg = MIX_CFG
    g = cfg["gain"]
    sc = sidechain_env(kick_times, cfg["sc"]["bass"])
    sc_pad = sidechain_env(kick_times, cfg["sc"]["pad"])
    sc_str = sidechain_env(kick_times, cfg["sc"]["strings"])

    B = {}
    # ---- piano ----
    x = buses["piano"].copy()
    x = me.highpass(x, 38, 2)
    x = me.peaking_eq(x, 280, -1.2, 0.8)
    x = me.peaking_eq(x, 1800, 0.6, 0.9)
    x = me.peaking_eq(x, 3000, 2.2, 0.75)
    x = me.shelf_eq(x, 8500, 2.4, "high")
    B["piano"] = x * g["piano"]

    # ---- strings ----
    x = buses["strings"].copy()
    x = me.highpass(x, 100, 2)
    x = me.peaking_eq(x, 320, -1.8, 0.9)
    x = me.peaking_eq(x, 2800, 0.8, 0.8)
    x = me.shelf_eq(x, 7500, 1.7, "high")
    x = x * g["strings"] * sc_str[:, None]
    B["strings"] = x

    # ---- xiao ----
    x = buses["xiao"].copy()
    x = me.highpass(x, 160, 2)
    x = me.peaking_eq(x, 1100, 0.8, 0.9)
    x = me.peaking_eq(x, 3800, -0.2, 1.0)
    x = me.shelf_eq(x, 6500, 1.5, "high")
    x = me.lowpass(x, 11000, 2)
    B["xiao"] = x * g["xiao"]

    # ---- pipa ----
    x = buses["pipa"].copy()
    x = me.highpass(x, 150, 2)
    x = me.peaking_eq(x, 1600, 0.5, 1.0)
    x = me.peaking_eq(x, 3000, 0.8, 1.0)
    x = me.shelf_eq(x, 7000, 1.8, "high")
    x = me.lowpass(x, 13000, 2)
    B["pipa"] = x * g["pipa"]

    # ---- pad ----
    x = buses["pad"].copy()
    x = me.highpass(x, 140, 2)
    x = me.peaking_eq(x, 300, -1.5, 0.8)
    x = me.lowpass(x, 7000, 2)
    B["pad"] = x * g["pad"] * sc_pad[:, None]

    # ---- bass ----
    x = buses["bass"].copy()
    x = me.highpass(x, 32, 2)
    x = me.peaking_eq(x, 80, 0.2, 0.8)
    x = me.peaking_eq(x, 260, -1.0, 0.9)
    B["bass"] = x * g["bass"] * sc[:, None]

    # ---- drums / cymbals / glock ----
    x = me.highpass(buses["kick"], 30, 2)
    B["kick"] = x * g["kick"]

    x = me.highpass(buses["snare"], 100, 2)
    x = me.peaking_eq(x, 190, 0.5, 0.9)
    x = me.peaking_eq(x, 3500, 0.8, 0.9)
    x = me.shelf_eq(x, 7000, 1.5, "high")
    B["snare"] = x * g["snare"]

    x = me.highpass(buses["hats"], 250, 2)
    B["hats"] = x * g["hats"]

    x = me.highpass(buses["cym"], 250, 2)
    B["cym"] = x * g["cym"]

    x = me.highpass(buses["glock"], 450, 2)
    x = me.lowpass(x, 11000, 2)
    B["glock"] = x * g["glock"]

    # ---- reverb sends (post-fader) ----
    hall_in = me.new_bus()
    for name, send in cfg["hall"].items():
        if name in B:
            hall_in += B[name] * send
    hall_in = me.highpass(hall_in, 170, 2)
    hall_wet = me.convolve_reverb(hall_in, HALL_IR)

    plate_in = me.new_bus()
    for name, send in cfg["plate"].items():
        if name in B:
            plate_in += B[name] * send
    plate_in = me.highpass(plate_in, 200, 2)
    plate_wet = me.convolve_reverb(plate_in, PLATE_IR)

    # tempo-synced dotted-eighth ping-pong delay
    dl_mono = np.zeros(N)
    for name, send in cfg["delay"].items():
        if name in B:
            dl_mono += B[name].mean(axis=1) * send
    dl_wet = me.pingpong_delay(dl_mono, delay_sec=0.375, feedback=0.27, taps=4, lowpass_hz=3300.0)

    dry = me.new_bus()
    for name in B:
        dry += B[name]

    if verbose:
        print("  --- bus levels (post-fader, dry) ---")
        for name, b in B.items():
            active = b[np.abs(b).max(axis=1) > 1e-5]
            if len(active) == 0:
                continue
            print(f"    {name:8s} peak {me.peak_db(active):6.1f} dBFS   rms(active) {me.rms_db(active):6.1f} dBFS")
        print(f"    hall wet rms {me.rms_db(hall_wet):.1f} dBFS, peak {me.peak_db(hall_wet):.1f}; "
              f"plate wet rms {me.rms_db(plate_wet):.1f}; delay wet rms {me.rms_db(dl_wet):.1f}")

    mix = dry + hall_wet + plate_wet + dl_wet
    # small master balance trim: the Salamander piano is slightly right-heavy in RMS
    mix[:, 0] *= me.db(0.24)
    mix[:, 1] *= me.db(-0.24)

    # ---- master tone shaping ----
    raw = me.highpass(mix, 24, 2)
    raw = me.shelf_eq(raw, 85, -0.4, "low")
    raw = me.peaking_eq(raw, 280, -0.7, 0.8)
    raw = me.peaking_eq(raw, 3100, 1.6, 0.65)
    raw = me.shelf_eq(raw, 10500, 1.6, "high")

    # ---- glue compression at a controlled pre-level ----
    pre = integrated_lufs(raw)
    raw = raw * me.db(-20.0 - pre)
    if cfg["comp_ratio"] > 1.0001:
        comp = pbd.Compressor(threshold_db=cfg["comp_threshold"], ratio=cfg["comp_ratio"],
                              attack_ms=35.0, release_ms=280.0)
        raw = pb_process(comp, raw)
    # ---- loudness target with fade, then true-peak brickwall limiting ----
    target = cfg["target_lufs"]
    fade = final_fade_curve()
    raw_f = raw * fade
    lf = integrated_lufs(raw_f)
    raw_f = raw_f * me.db(target - lf)
    prelim_tp = true_peak_db(raw_f)
    lim = pbd.BrickwallLimiter(ceiling_db=cfg["ceiling_db"], release_ms=150.0, lookahead_ms=5.0, true_peak=True)
    out = pb_process(lim, raw_f)
    for _ in range(3):
        lf = integrated_lufs(out)
        if abs(lf - target) <= 0.06:
            break
        raw_f = raw_f * me.db(target - lf)
        out = pb_process(lim, raw_f)
    # guarantee exact digital silence after fade_end
    t = np.arange(N) / SR
    out[t >= cfg["fade_end"]] = 0.0
    out[t < 0.02] *= (me.smoothstep(t[t < 0.02] / 0.02))[:, None]
    if verbose:
        print(f"  master: pre-mix {pre:.2f} LUFS, target {target:.2f} LUFS, final {integrated_lufs(out):.2f} LUFS, "
              f"true peak {true_peak_db(out):.2f} dBTP, peak {me.peak_db(out):.2f} dBFS "
              f"(pre-limiter true peak {prelim_tp:.2f} dBTP)")
    return out, B, {"hall": hall_wet, "plate": plate_wet, "delay": dl_wet}


def export_stems(B, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, b in B.items():
        sf.write(out_dir / f"{name}.wav", np.clip(b, -1.0, 1.0), SR, subtype="PCM_24", format="WAV")


def render_all(args):
    t0 = time.time()
    print("[1/7] rendering piano ...", flush=True)
    piano = render_piano()
    print(f"      done in {time.time() - t0:.1f}s", flush=True)
    t1 = time.time()
    print("[2/7] rendering strings ...", flush=True)
    strings = render_strings()
    print(f"      done in {time.time() - t1:.1f}s", flush=True)
    t1 = time.time()
    print("[3/7] rendering xiao ...", flush=True)
    xiao = render_xiao(flute_blend=args.flute_blend)
    print(f"      done in {time.time() - t1:.1f}s", flush=True)
    t1 = time.time()
    print("[4/7] rendering pipa + pad + bass ...", flush=True)
    pipa = render_pipa()
    pad = render_pad()
    bass = render_bass()
    print(f"      done in {time.time() - t1:.1f}s", flush=True)
    t1 = time.time()
    print("[5/7] rendering drums, cymbals, glock ...", flush=True)
    drums = render_drums()
    cym = render_cymbals()
    glock = render_glock()
    print(f"      done in {time.time() - t1:.1f}s", flush=True)
    buses = {"piano": piano, "strings": strings, "xiao": xiao, "pipa": pipa, "pad": pad, "bass": bass,
             "kick": drums["kick"], "snare": drums["snare"], "hats": drums["hats"], "cym": cym, "glock": glock}
    t1 = time.time()
    print("[6/7] mixing and mastering ...", flush=True)
    final, B, wet = build_mix(buses, drums["kick_times"], cfg=MIX_CFG, verbose=True)
    print(f"      done in {time.time() - t1:.1f}s", flush=True)
    print("[7/7] exporting ...", flush=True)
    out_path = Path(args.out) if args.out else (HERE / "music.wav")
    if not out_path.is_absolute():
        out_path = HERE / out_path
    sf.write(out_path, np.clip(final, -1.0, 1.0), SR, subtype="PCM_24", format="WAV")
    print(f"      wrote {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)", flush=True)
    if args.stems:
        stems_dir = HERE / "stems"
        export_stems(B, stems_dir)
        for wn, wv in wet.items():
            sf.write(stems_dir / f"wet_{wn}.wav", np.clip(wv, -1.0, 1.0), SR, subtype="PCM_24", format="WAV")
        print(f"      wrote stems to {stems_dir}", flush=True)
    metrics = {
        "duration_s": DURATION, "tempo_bpm": me.BPM, "bars": 24, "sample_rate": SR,
        "channels": 2, "bit_depth": 24, "integrated_lufs": integrated_lufs(final),
        "sample_peak_dbfs": me.peak_db(final), "true_peak_dbtp": true_peak_db(final),
        "last_500ms_peak_dbfs": me.peak_db(final[int(47.5 * SR):]),
        "last_500ms_rms_dbfs": me.rms_db(final[int(47.5 * SR):]),
        "flute_blend": args.flute_blend if args.flute_blend is not None else XIAO_FLUTE_BLEND,
        "mix_cfg": {k: v for k, v in MIX_CFG.items() if k not in ("hall", "plate", "delay", "sc", "gain")},
        "total_render_s": time.time() - t0,
    }
    with open(HERE / "render_metrics.json", "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2)
    print(f"total render time {time.time() - t0:.1f}s", flush=True)
    return final, B


def main():
    ap = argparse.ArgumentParser(description="Render '刺桐晨光 · 学府' (48 s, 120 BPM, 48 kHz stereo).")
    ap.add_argument("--out", default=None, help="output WAV filename (default: music.wav)")
    ap.add_argument("--stems", action="store_true", help="also export post-fader dry stems and wet returns")
    ap.add_argument("--flute-blend", type=float, default=None,
                    help=f"sampled flute doubling gain for the xiao (default {XIAO_FLUTE_BLEND}; 0 disables)")
    args = ap.parse_args()
    render_all(args)


if __name__ == "__main__":
    main()


# === END PART 4 ===
