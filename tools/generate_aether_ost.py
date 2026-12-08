#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「湮灭：以太纪元」(Annihilation: Aether Era) Original Sci-Fi Soundtrack Synthesizer (v6.1)
----------------------------------------------------------------------------------------
Synthesizes 8 lush, warm, stereo 44.1 kHz OGG Vorbis background music tracks tailored to
the mod's post-cataclysm sci-fi industrial & dual-realm Aether atmosphere:
  1. bgm_menu_aether_era.ogg           - Title Screen (D minor / F major, 72 BPM)
  2. bgm_overworld_shattered_horizon.ogg - Shattered Overworld Ambient (A minor, 66 BPM)
  3. bgm_overworld_industrial_pulse.ogg  - Industrial Engineering Focus (E minor, 84 BPM)
  4. bgm_overworld_rebirth_dawn.ogg      - World Restoration Dawn / Credits (F major, 70 BPM)
  5. bgm_underwater_hydro_sanctum.ogg    - Underwater Hydro-Sanctum (C Lydian, 60 BPM)
  6. bgm_wasteland_irradiated_ash.ogg    - Irradiated Wasteland / Nether (C# Phrygian, 62 BPM)
  7. bgm_aether_expanse_starport.ogg     - Aether Realm / End Starport (F# minor, 74 BPM)
  8. bgm_boss_aether_devourer.ogg        - Boss Clash: Aether Devourer (D minor, 118 BPM)

Also writes:
  - src/main/resources/assets/annihilation/sounds.json (preserves 16 SFX + adds 8 streaming BGM)
  - src/main/resources/assets/minecraft/sounds.json (overrides ALL 31 vanilla music.* events + ui.button.click)
"""
from __future__ import annotations

import json
import math
import pathlib
import subprocess
import tempfile
import wave
from typing import List, Sequence, Tuple

import numpy as np
from scipy.signal import butter, sosfilt

REPO = pathlib.Path(__file__).resolve().parents[1]
SOUNDS_DIR = REPO / "src/main/resources/assets/annihilation/sounds/music"
ANNIH_SOUNDS_JSON = REPO / "src/main/resources/assets/annihilation/sounds.json"
MC_SOUNDS_JSON = REPO / "src/main/resources/assets/minecraft/sounds.json"
FFMPEG = r"D:\FFmpeg\bin\ffmpeg.exe"

SR = 44100


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def lp_filter(sig: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    cutoff = max(40.0, min(SR * 0.45, cutoff_hz))
    sos = butter(order, cutoff / (SR * 0.5), btype="low", output="sos")
    return sosfilt(sos, sig, axis=0)


def hp_filter(sig: np.ndarray, cutoff_hz: float, order: int = 2) -> np.ndarray:
    cutoff = max(15.0, min(SR * 0.45, cutoff_hz))
    sos = butter(order, cutoff / (SR * 0.5), btype="high", output="sos")
    return sosfilt(sos, sig, axis=0)


def add_stereo(buf: np.ndarray, start_sec: float, mono: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    """Mix a mono voice into stereo buffer with equal-power panning (-1=L .. +1=R)."""
    s0 = int(round(start_sec * SR))
    if s0 >= len(buf) or s0 + len(mono) <= 0:
        return
    src_start = max(0, -s0)
    dst_start = max(0, s0)
    n = min(len(mono) - src_start, len(buf) - dst_start)
    if n <= 0:
        return
    ang = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi * 0.25)
    gl = math.cos(ang) * gain
    gr = math.sin(ang) * gain
    seg = mono[src_start:src_start + n]
    buf[dst_start:dst_start + n, 0] += seg * gl
    buf[dst_start:dst_start + n, 1] += seg * gr


def add_stereo_pair(buf: np.ndarray, start_sec: float, stereo: np.ndarray, gain: float = 1.0) -> None:
    s0 = int(round(start_sec * SR))
    if s0 >= len(buf) or s0 + len(stereo) <= 0:
        return
    src_start = max(0, -s0)
    dst_start = max(0, s0)
    n = min(len(stereo) - src_start, len(buf) - dst_start)
    if n <= 0:
        return
    buf[dst_start:dst_start + n] += stereo[src_start:src_start + n] * gain


# =========================================================================
# Warm Studio-Quality Instruments
# =========================================================================

def felt_piano(midi: float, dur: float = 3.2, vel: float = 0.75) -> np.ndarray:
    """Warm, delicate felted grand/electric piano with natural harmonic rolloff."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    # Soft attack (12ms) + dual exponential natural string decay
    att = np.minimum(1.0, t / 0.012)
    env1 = att * np.exp(-t * (0.95 + (midi - 48) * 0.015))
    env2 = att * np.exp(-t * 3.4)
    env3 = att * np.exp(-t * 7.5)
    # Slight realistic string inharmonicity & detune
    w = (
        1.00 * np.sin(2 * math.pi * f * t) * env1
        + 0.38 * np.sin(2 * math.pi * f * 2.001 * t + 0.2) * env2
        + 0.14 * np.sin(2 * math.pi * f * 3.003 * t + 0.5) * env3
        + 0.05 * np.sin(2 * math.pi * f * 4.006 * t) * env3
        + 0.18 * np.sin(2 * math.pi * (f * 0.9992) * t) * env1
    )
    # Gentle felt hammer transient
    rng = np.random.default_rng(int(midi * 100))
    hammer = lp_filter(rng.standard_normal(n).astype(np.float32), 750.0, 2) * np.exp(-t * 55.0) * 0.09
    sig = lp_filter((w + hammer).astype(np.float32), 2400.0 + vel * 1400.0, 2)
    # Smooth end release so zero click
    rel = min(n, int(SR * 0.08))
    sig[-rel:] *= np.linspace(1.0, 0.0, rel, dtype=np.float32)
    return sig * (0.28 * vel)


def aether_bell(midi: float, dur: float = 3.8, vel: float = 0.6) -> np.ndarray:
    """Shimmering crystalline glass-harp / Aether bell with pure floating partials."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    att = np.minimum(1.0, t / 0.018)
    s = (
        1.00 * np.sin(2 * math.pi * f * t) * np.exp(-t * 0.85)
        + 0.30 * np.sin(2 * math.pi * f * 2.0 * t) * np.exp(-t * 1.9)
        + 0.12 * np.sin(2 * math.pi * f * 2.998 * t) * np.exp(-t * 3.6)
        + 0.05 * np.sin(2 * math.pi * f * 4.01 * t) * np.exp(-t * 5.2)
    ) * att
    rel = min(n, int(SR * 0.1))
    s[-rel:] *= np.linspace(1.0, 0.0, rel, dtype=np.float32)
    return (s * (0.19 * vel)).astype(np.float32)


def synth_pluck(midi: float, dur: float = 0.9, vel: float = 0.6, bright: float = 1800.0) -> np.ndarray:
    """Warm muted sci-fi analog pluck (Endfield/electronic pulse style)."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    att = np.minimum(1.0, t / 0.006)
    env = att * np.exp(-t * 5.2)
    # Warm band-limited additive saw/tri blend (zero aliasing!)
    sig = np.zeros(n, dtype=np.float32)
    for k in range(1, 7):
        if f * k < SR * 0.4:
            sig += (1.0 / (k ** 1.25)) * np.sin(2 * math.pi * f * k * t) * np.exp(-t * (2.5 + k * 1.6))
    sig = lp_filter((sig * att).astype(np.float32), bright, 2) * (0.26 * vel)
    rel = min(n, int(SR * 0.04))
    sig[-rel:] *= np.linspace(1.0, 0.0, rel, dtype=np.float32)
    return sig


def lush_pad_chord(midis: Sequence[float], dur: float, vel: float = 0.55, cutoff: float = 1150.0, dark: bool = False) -> np.ndarray:
    """Wide stereo detuned analog synth string/choir pad with slow organic swell."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    att_s = min(dur * 0.35, 2.2)
    rel_s = min(dur * 0.40, 2.8)
    env = np.minimum(1.0, t / max(0.05, att_s)) * np.minimum(1.0, np.maximum(0.0, (dur - t) / max(0.05, rel_s)))
    # Smooth cosine-shaped envelope
    env = 0.5 - 0.5 * np.cos(np.clip(env, 0.0, 1.0) * math.pi)
    lfo = 1.0 + 0.06 * np.sin(2 * math.pi * 0.18 * t)

    out = np.zeros((n, 2), dtype=np.float32)
    detunes = (-0.0045, -0.0018, 0.0, 0.0019, 0.0046)
    pans = (-0.75, -0.35, 0.0, 0.35, 0.75)

    for m in midis:
        f0 = midi_to_hz(m)
        for dt, pan in zip(detunes, pans):
            f = f0 * (1.0 + dt)
            # Warm bandlimited organ/string partials
            ph = 2 * math.pi * f * t
            v = np.sin(ph) * 0.65 + np.sin(ph * 2.0 + 0.4) * (0.20 if dark else 0.32) + np.sin(ph * 3.0 + 0.9) * (0.07 if dark else 0.14)
            if not dark:
                v += np.sin(ph * 4.0) * 0.05
            ang = (pan + 1.0) * (math.pi * 0.25)
            out[:, 0] += v * math.cos(ang)
            out[:, 1] += v * math.sin(ang)

    out /= max(1.0, len(midis) * 2.8)
    out[:, 0] = lp_filter(out[:, 0], cutoff, 3) * env * lfo
    out[:, 1] = lp_filter(out[:, 1], cutoff * 1.06, 3) * env * lfo
    return (out * (0.28 * vel)).astype(np.float32)


def sub_bass(midi: float, dur: float, vel: float = 0.65) -> np.ndarray:
    """Clean, deep analog sub-bass with gentle warm 2nd harmonic."""
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    f = midi_to_hz(midi)
    att = np.minimum(1.0, t / 0.06)
    rel = np.minimum(1.0, np.maximum(0.0, (dur - t) / min(0.45, dur * 0.35)))
    env = att * rel
    sig = (0.85 * np.sin(2 * math.pi * f * t) + 0.22 * np.sin(2 * math.pi * f * 2.0 * t)) * env
    return lp_filter(sig.astype(np.float32), 260.0, 2) * (0.34 * vel)


def cinematic_perc(kind: str = "taiko", vel: float = 0.7) -> np.ndarray:
    """Deep cinematic sci-fi low drum / subtle pulse click (never harsh)."""
    if kind == "taiko":
        dur = 0.75
        n = int(SR * dur)
        t = np.arange(n, dtype=np.float32) / SR
        freq = 54.0 + 95.0 * np.exp(-t * 26.0)
        ph = 2 * math.pi * np.cumsum(freq) / SR
        body = np.sin(ph) * np.exp(-t * 4.8)
        rng = np.random.default_rng(77)
        thump = lp_filter(rng.standard_normal(n).astype(np.float32), 420.0, 2) * np.exp(-t * 22.0) * 0.35
        return ((body + thump) * (0.42 * vel)).astype(np.float32)
    # Soft filtered hi-tick
    dur = 0.09
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(19)
    noise = hp_filter(lp_filter(rng.standard_normal(n).astype(np.float32), 5200.0, 2), 1800.0, 2)
    return (noise * np.exp(-t * 48.0) * (0.14 * vel)).astype(np.float32)


def wind_atmosphere(dur: float, seed: int, cutoff: float = 520.0, gain: float = 0.04) -> np.ndarray:
    """Subtle stereo atmospheric breeze / deep-space cosmic airbed."""
    n = int(SR * dur)
    rng = np.random.default_rng(seed)
    t = np.arange(n, dtype=np.float32) / SR
    raw_l = rng.standard_normal(n).astype(np.float32)
    raw_r = rng.standard_normal(n).astype(np.float32)
    l = hp_filter(lp_filter(raw_l, cutoff, 3), 90.0, 2)
    r = hp_filter(lp_filter(raw_r, cutoff * 1.12, 3), 90.0, 2)
    swell_l = 0.55 + 0.45 * np.sin(2 * math.pi * 0.07 * t)
    swell_r = 0.55 + 0.45 * np.cos(2 * math.pi * 0.063 * t + 0.8)
    out = np.stack([l * swell_l, r * swell_r], axis=1)
    peak = max(1e-5, float(np.max(np.abs(out))))
    return (out / peak * gain).astype(np.float32)


def stereo_reverb(stereo: np.ndarray, wet: float = 0.34, decay: float = 0.58) -> np.ndarray:
    """Multi-tap prime-delay stereo hall reverb with warm HF damping (vectorized, fast, lush!)."""
    n = len(stereo)
    # 6 multi-tap reflections + cascaded diffusion taps for genuine spacious hall bloom
    delays_l = [1327, 2111, 3313, 4799, 6827, 9419, 13259, 18433]
    delays_r = [1481, 2297, 3541, 5107, 7213, 9949, 13903, 19181]
    rev = np.zeros_like(stereo)
    mono = 0.5 * (stereo[:, 0] + stereo[:, 1])
    damped = lp_filter(mono, 3600.0, 2)

    for i, (dl, dr) in enumerate(zip(delays_l, delays_r)):
        g = (decay ** (i * 0.65)) * 0.24
        if dl < n:
            rev[dl:, 0] += damped[:-dl] * g
        if dr < n:
            rev[dr:, 1] += damped[:-dr] * g

    # Second diffusion layer for smooth tail
    rev_l2 = lp_filter(rev[:, 0], 2600.0, 2)
    rev_r2 = lp_filter(rev[:, 1], 2600.0, 2)
    for d1, d2, g in ((4127, 4409, 0.42), (8219, 8647, 0.30), (14923, 15511, 0.22)):
        if d1 < n:
            rev[d1:, 0] += rev_r2[:-d1] * g
        if d2 < n:
            rev[d2:, 1] += rev_l2[:-d2] * g

    return stereo * (1.0 - wet * 0.35) + rev * wet


def master_and_export_ogg(stereo: np.ndarray, out_ogg: pathlib.Path, wet: float = 0.34, decay: float = 0.60) -> float:
    """Apply hall reverb, DC filter, warm limiter, smooth fade-in/out, and encode OGG Vorbis."""
    out_ogg.parent.mkdir(parents=True, exist_ok=True)
    mix = stereo_reverb(stereo, wet=wet, decay=decay)
    mix[:, 0] = hp_filter(mix[:, 0], 24.0, 2)
    mix[:, 1] = hp_filter(mix[:, 1], 24.0, 2)

    # Gentle warm analog soft-clipping & normalization to -1.5 dBFS (~0.84)
    peak = max(1e-5, float(np.max(np.abs(mix))))
    mix = mix / peak * 0.92
    mix = np.tanh(mix * 1.12) / math.tanh(1.12) * 0.84

    # Smooth fade-in (2.0s) and fade-out (3.5s) for seamless ambient cycling
    fi = min(len(mix) // 4, int(SR * 2.0))
    fo = min(len(mix) // 3, int(SR * 3.5))
    mix[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = pathlib.Path(tf.name)
    try:
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        subprocess.run(
            [FFMPEG, "-y", "-loglevel", "error", "-i", str(wav_path), "-c:a", "libvorbis", "-q:a", "4", str(out_ogg)],
            check=True,
        )
    finally:
        wav_path.unlink(missing_ok=True)
    return out_ogg.stat().st_size / 1024.0


# =========================================================================
# 8 Bespoke Musical Compositions for 「湮灭：以太纪元」
# =========================================================================

def compose_menu_aether_era() -> np.ndarray:
    """1. Title Screen: Iconic Aether Era Theme (D minor / F major, 72 BPM, 76s)."""
    bpm = 72.0
    beat = 60.0 / bpm
    bars = 22
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=101, cutoff=460.0, gain=0.025)

    # Chord progression: Dm9 -> Bbmaj7 -> Fmaj7 -> Csus4/C -> Gm9 -> Dm9 -> Bbmaj7 -> Asus4
    chords = [
        (38, [50, 57, 60, 64, 69]),  # Dm9
        (34, [46, 53, 57, 62, 65]),  # Bbmaj7
        (41, [48, 53, 57, 60, 64]),  # Fmaj7
        (36, [48, 55, 60, 62, 67]),  # C9sus
        (43, [50, 55, 58, 62, 65]),  # Gm7
        (38, [50, 57, 60, 62, 69]),  # Dm7
        (34, [46, 53, 57, 60, 65]),  # Bbmaj9
        (33, [45, 52, 57, 62, 64]),  # A7sus4
    ]
    melody_a = [
        (0.0, 74, 2.8), (2.5, 76, 1.8), (3.5, 77, 2.2),
        (4.0, 81, 3.2), (7.0, 79, 2.0),
        (8.0, 76, 3.4), (11.0, 74, 2.0),
        (12.0, 72, 3.6), (15.0, 74, 1.8),
        (16.0, 77, 2.8), (18.5, 79, 2.0), (19.5, 81, 2.4),
        (20.0, 86, 3.6), (23.0, 81, 2.0),
        (24.0, 79, 2.6), (26.0, 77, 2.4), (27.5, 76, 2.0),
        (28.0, 74, 4.2),
    ]

    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        # Lush breathing pad
        energy = 0.45 if bar < 4 else (0.78 if bar < 16 else 0.52)
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.4 * beat, vel=energy, cutoff=950.0 + energy * 650.0))
        if bar >= 2:
            add_stereo(buf, t0, sub_bass(bass_n, 3.8 * beat, vel=energy * 0.85), pan=0.0)
        # Signature crystalline felt-piano arpeggio (gentle 8th notes)
        arp = [notes[0] + 12, notes[1] + 12, notes[2] + 12, notes[3] + 12, notes[4], notes[2] + 12, notes[1] + 12, notes[3] + 12]
        for step in range(8):
            if bar >= 18 and step % 2 == 1:
                continue
            pan = -0.45 + 0.9 * (step / 7.0)
            add_stereo(buf, t0 + step * 0.5 * beat, felt_piano(arp[step], dur=2.6, vel=0.52 if bar < 4 else 0.64), pan=pan)
        # Sparkling Aether glass bells on bars 4..18
        if 4 <= bar < 18:
            add_stereo(buf, t0 + 0.0, aether_bell(notes[-1] + 12, dur=4.0, vel=0.52), pan=0.55 if bar % 2 == 0 else -0.55)
            add_stereo(buf, t0 + 2.0 * beat, aether_bell(notes[-2] + 12, dur=3.5, vel=0.40), pan=-0.45 if bar % 2 == 0 else 0.45)

    # Soaring piano + crystal bell main theme twice (bars 4..12 and 12..20)
    for start_bar, bell_layer in ((4, False), (12, True)):
        for b_off, note, ndur in melody_a:
            ts = (start_bar * 4 + b_off) * beat
            add_stereo(buf, ts, felt_piano(note, dur=ndur * beat, vel=0.78), pan=0.12)
            if bell_layer:
                add_stereo(buf, ts, aether_bell(note + 12, dur=ndur * beat * 1.1, vel=0.38), pan=-0.28)
    return buf


def compose_overworld_shattered() -> np.ndarray:
    """2. Shattered Overworld Ambient: Sparse melancholic felt piano & horizon pads (A minor, 66 BPM, 82s)."""
    bpm = 66.0
    beat = 60.0 / bpm
    bars = 22
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=202, cutoff=420.0, gain=0.032)

    chords = [
        (33, [45, 52, 57, 60, 64]),  # Am9
        (29, [41, 48, 53, 57, 60]),  # Fmaj7
        (31, [43, 50, 55, 59, 62]),  # G6
        (33, [45, 52, 55, 60, 64]),  # Am7
        (36, [48, 55, 60, 64, 67]),  # Cmaj7
        (31, [43, 50, 55, 57, 62]),  # Gsus2
        (29, [41, 48, 52, 57, 60]),  # Fmaj7
        (28, [40, 47, 52, 55, 59]),  # Em7
    ]
    sparse_phrases = [
        (0.5, 72, 3.2), (2.5, 76, 3.5), (5.0, 74, 3.0), (6.5, 72, 2.8), (8.0, 71, 4.0),
        (13.0, 69, 3.4), (15.0, 72, 3.0), (16.5, 76, 3.6), (19.0, 79, 3.8),
        (22.0, 76, 3.2), (24.5, 74, 3.2), (27.0, 72, 3.6), (29.5, 69, 4.5),
    ]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        # Gentle sparse pad (breathes in and out)
        if bar % 2 == 0:
            add_stereo_pair(buf, t0, lush_pad_chord(notes, 7.6 * beat, vel=0.48, cutoff=820.0, dark=True))
            add_stereo(buf, t0, sub_bass(bass_n, 6.0 * beat, vel=0.52), pan=0.0)
        # Occasional delicate left-hand piano fifths
        add_stereo(buf, t0, felt_piano(notes[0] + 12, dur=3.8, vel=0.44), pan=-0.35)
        add_stereo(buf, t0 + 1.5 * beat, felt_piano(notes[2], dur=3.4, vel=0.38), pan=0.25)
        if bar % 3 == 1:
            add_stereo(buf, t0 + 3.0 * beat, aether_bell(notes[-1] + 12, dur=4.5, vel=0.34), pan=0.6)

    for offset_bar in (2, 11):
        for b_off, note, ndur in sparse_phrases:
            ts = (offset_bar * 4 + b_off) * beat
            if ts + 3.0 < dur:
                add_stereo(buf, ts, felt_piano(note, dur=ndur, vel=0.68), pan=-0.15 if offset_bar == 2 else 0.18)
                if offset_bar == 11 and note >= 74:
                    add_stereo(buf, ts + 0.12, aether_bell(note + 12, dur=3.8, vel=0.28), pan=-0.42)
    return buf


def compose_overworld_industrial() -> np.ndarray:
    """3. Industrial Engineering Focus: Subtle Endfield-style muted pluck & electric piano (E minor, 84 BPM, 80s)."""
    bpm = 84.0
    beat = 60.0 / bpm
    bars = 26
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)

    chords = [
        (40, [52, 55, 59, 62, 66]),  # Em9
        (36, [48, 52, 55, 59, 64]),  # Cmaj7
        (43, [50, 55, 59, 62, 66]),  # Gmaj7
        (38, [50, 54, 57, 62, 64]),  # Dadd9
    ]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        intensity = 0.45 if bar < 4 else (0.76 if bar < 20 else 0.48)
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.3 * beat, vel=intensity * 0.72, cutoff=980.0 + intensity * 450.0))
        add_stereo(buf, t0, sub_bass(bass_n, 3.6 * beat, vel=intensity * 0.75))

        # Subtle warm muted 8th-note engineering ostinato
        ost = [notes[0] + 12, notes[2] + 12, notes[1] + 12, notes[3] + 12, notes[4], notes[2] + 12, notes[3] + 12, notes[1] + 12]
        for s in range(8):
            if bar >= 22 and s % 2 == 1:
                continue
            v = (0.48 if s % 2 == 0 else 0.34) * intensity
            pan = math.sin(s * 0.9) * 0.55
            add_stereo(buf, t0 + s * 0.5 * beat, synth_pluck(ost[s], dur=0.75, vel=v, bright=1350.0 + intensity * 500.0), pan=pan)

        # Gentle Rhodes/felt chords on offbeats
        if 4 <= bar < 22:
            for n_ch in notes[1:4]:
                add_stereo(buf, t0 + 1.5 * beat, felt_piano(n_ch + 12, dur=2.2, vel=0.38), pan=-0.25)
            if bar % 2 == 0:
                add_stereo(buf, t0 + 0.0, aether_bell(notes[-1] + 12, dur=3.2, vel=0.40), pan=0.48)
        # Soft tactile pulse tick in middle section (bars 8..20)
        if 8 <= bar < 20:
            add_stereo(buf, t0, cinematic_perc("taiko", vel=0.22), pan=0.0)
            for s in (1, 3, 5, 7):
                add_stereo(buf, t0 + s * 0.5 * beat, cinematic_perc("tick", vel=0.26), pan=0.2 if s % 4 == 1 else -0.2)
    return buf


def compose_overworld_rebirth() -> np.ndarray:
    """4. World Restoration Dawn & Credits: Warm uplifting piano & blooming strings (F major, 70 BPM, 84s)."""
    bpm = 70.0
    beat = 60.0 / bpm
    bars = 24
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=404, cutoff=560.0, gain=0.020)

    chords = [
        (41, [53, 57, 60, 64, 67]),  # Fmaj9
        (36, [48, 55, 60, 62, 64]),  # Cadd9
        (38, [50, 53, 57, 60, 64]),  # Dm9
        (34, [46, 53, 57, 60, 62]),  # Bbmaj9
    ]
    dawn_melody = [
        (0.0, 77, 2.5), (2.0, 79, 1.8), (3.0, 81, 2.5),
        (4.0, 79, 3.0), (6.5, 76, 2.2),
        (8.0, 74, 2.8), (10.5, 76, 1.8), (11.5, 77, 2.0),
        (12.0, 72, 3.8),
        (16.0, 81, 2.6), (18.0, 84, 2.4), (20.0, 81, 2.6), (22.0, 79, 2.4),
        (24.0, 77, 3.0), (26.5, 79, 2.0), (28.0, 81, 4.4),
    ]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        bloom = 0.50 if bar < 4 else (0.82 if bar < 18 else 0.55)
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.5 * beat, vel=bloom, cutoff=1100.0 + bloom * 600.0))
        add_stereo(buf, t0, sub_bass(bass_n, 3.8 * beat, vel=bloom * 0.78))
        # Flowing harp-like piano broken chords
        for idx, step in enumerate((0.0, 0.75, 1.5, 2.0, 2.75, 3.5)):
            note = notes[idx % len(notes)] + (12 if idx >= 3 else 0)
            add_stereo(buf, t0 + step * beat, felt_piano(note, dur=2.8, vel=0.52 * bloom), pan=-0.5 + idx * 0.2)
        if 4 <= bar < 20:
            add_stereo(buf, t0 + 2.0 * beat, aether_bell(notes[-1] + 12, dur=4.2, vel=0.38), pan=0.45 if bar % 2 == 0 else -0.45)

    for start_bar in (4, 12):
        for b_off, note, ndur in dawn_melody:
            ts = (start_bar * 4 + b_off) * beat
            if ts + 3.0 < dur:
                add_stereo(buf, ts, felt_piano(note, dur=ndur * beat, vel=0.76), pan=0.14)
                if start_bar == 12:
                    add_stereo(buf, ts, aether_bell(note + 12, dur=ndur * beat, vel=0.32), pan=-0.22)
    return buf


def compose_underwater_hydro() -> np.ndarray:
    """5. Underwater Hydro-Sanctum: Weightless liquid pads & water-drop chimes (C Lydian, 60 BPM, 74s)."""
    bpm = 60.0
    beat = 60.0 / bpm
    bars = 18
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=505, cutoff=310.0, gain=0.036)

    chords = [
        (36, [48, 55, 59, 64, 66]),  # Cmaj7#11
        (38, [50, 57, 62, 66, 69]),  # Dadd9
        (35, [47, 54, 59, 62, 66]),  # Bm7
        (40, [52, 59, 64, 66, 71]),  # Em9
    ]
    rng = np.random.default_rng(512)
    lydian_top = [72, 74, 76, 78, 79, 83, 86]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.8 * beat, vel=0.64, cutoff=640.0, dark=True))
        add_stereo(buf, t0, sub_bass(bass_n, 4.0 * beat, vel=0.58))
        # Liquid crystal water-droplet chimes
        for _ in range(4):
            off = float(rng.choice([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]))
            note = int(rng.choice(lydian_top))
            pan = float(rng.uniform(-0.7, 0.7))
            add_stereo(buf, t0 + off * beat, aether_bell(note, dur=4.2, vel=0.44), pan=pan)
        if bar % 2 == 0:
            add_stereo(buf, t0 + 1.0 * beat, felt_piano(notes[2] + 12, dur=3.6, vel=0.42), pan=-0.25)
    return buf


def compose_wasteland_ash() -> np.ndarray:
    """6. Irradiated Wasteland & Nether: Deep brooding drone, metallic chimes & lonely ash piano (C# Phrygian, 62 BPM, 78s)."""
    bpm = 62.0
    beat = 60.0 / bpm
    bars = 19
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=606, cutoff=390.0, gain=0.045)

    chords = [
        (37, [49, 56, 61, 64]),  # C#m
        (38, [50, 57, 61, 65]),  # Dmaj7 (Phrygian bII tension!)
        (33, [45, 52, 56, 61]),  # Amaj7
        (32, [44, 51, 56, 59]),  # G#m
    ]
    lonely_notes = [(0.5, 73), (3.0, 74), (6.0, 73), (8.5, 68), (11.0, 71), (14.5, 69), (16.5, 68)]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.6 * beat, vel=0.66, cutoff=680.0, dark=True))
        add_stereo(buf, t0, sub_bass(bass_n, 4.2 * beat, vel=0.78))
        # Distant slow industrial pulse hit every 2 bars
        if bar % 2 == 0 and 2 <= bar < 16:
            add_stereo(buf, t0, cinematic_perc("taiko", vel=0.36), pan=-0.15)
        if bar % 3 == 1:
            add_stereo(buf, t0 + 2.5 * beat, aether_bell(notes[-1] + 12, dur=4.8, vel=0.36), pan=0.62)

    for start_bar in (2, 10):
        for b_off, note in lonely_notes:
            ts = (start_bar * 4 + b_off) * beat
            if ts + 3.0 < dur:
                add_stereo(buf, ts, felt_piano(note, dur=4.2, vel=0.58), pan=-0.22 if start_bar == 2 else 0.25)
    return buf


def compose_aether_realm() -> np.ndarray:
    """7. Aether Realm & End Starport: Ethereal cosmic crystal ocean & soaring bells (F# minor / A major, 74 BPM, 82s)."""
    bpm = 74.0
    beat = 60.0 / bpm
    bars = 24
    dur = bars * 4 * beat + 4.0
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)
    buf += wind_atmosphere(dur, seed=707, cutoff=680.0, gain=0.024)

    chords = [
        (42, [54, 61, 64, 68, 73]),  # F#m9
        (45, [57, 61, 64, 68, 71]),  # Amaj9
        (38, [50, 57, 61, 64, 66]),  # Dmaj9
        (40, [52, 59, 64, 66, 68]),  # Eadd9
    ]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        glow = 0.52 if bar < 4 else (0.85 if bar < 18 else 0.55)
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.5 * beat, vel=glow, cutoff=1350.0 + glow * 550.0))
        add_stereo(buf, t0, sub_bass(bass_n, 3.9 * beat, vel=glow * 0.72))

        # Cascading stereo celestial glass-harp arpeggio
        arp = [notes[1] + 12, notes[2] + 12, notes[3] + 12, notes[4] + 12, notes[3] + 12, notes[2] + 12, notes[4], notes[1] + 12]
        for s in range(8):
            if bar >= 20 and s % 2 == 1:
                continue
            pan = math.sin((bar * 8 + s) * 0.55) * 0.72
            add_stereo(buf, t0 + s * 0.5 * beat, aether_bell(arp[s], dur=3.2, vel=0.48 * glow), pan=pan)

        # Expressive cosmic piano high-register motif
        if 4 <= bar < 20 and bar % 2 == 0:
            add_stereo(buf, t0, felt_piano(notes[-1] + 12, dur=3.4, vel=0.68), pan=-0.18)
            add_stereo(buf, t0 + 2.0 * beat, felt_piano(notes[-2] + 12, dur=3.0, vel=0.58), pan=0.22)
            add_stereo(buf, t0 + 3.0 * beat, felt_piano(notes[-1] + 7, dur=2.6, vel=0.52), pan=0.05)
    return buf


def compose_boss_devourer() -> np.ndarray:
    """8. Boss Clash (Aether Devourer / Ender Dragon): Driving sci-fi orchestral-electronic pulse (D minor, 118 BPM, 70s)."""
    bpm = 118.0
    beat = 60.0 / bpm
    bars = 32
    dur = bars * 4 * beat + 3.5
    buf = np.zeros((int(SR * dur), 2), dtype=np.float32)

    chords = [
        (38, [50, 57, 62, 65]),  # Dm
        (34, [46, 53, 58, 62]),  # Bb
        (31, [43, 50, 55, 58]),  # Gm
        (33, [45, 52, 57, 61]),  # A (harmonic minor drive!)
    ]
    lead = [
        (0.0, 74, 1.2), (1.5, 77, 1.0), (2.5, 76, 1.0), (3.5, 74, 1.0),
        (4.0, 81, 1.8), (6.0, 79, 1.2), (7.0, 77, 1.2),
        (8.0, 79, 1.6), (10.0, 77, 1.0), (11.0, 76, 1.2),
        (12.0, 73, 2.2), (14.5, 76, 1.2),
    ]
    for bar in range(bars):
        t0 = bar * 4 * beat
        bass_n, notes = chords[bar % len(chords)]
        heavy = bar >= 4 and bar < 28
        # Tense dark synth-brass pad
        add_stereo_pair(buf, t0, lush_pad_chord(notes, 4.1 * beat, vel=0.78 if heavy else 0.55, cutoff=1500.0 if heavy else 950.0, dark=True))
        # Driving 8th-note low synth-bass ostinato
        for s in range(8):
            acc = 0.85 if s in (0, 3, 6) else 0.58
            add_stereo(buf, t0 + s * 0.5 * beat, synth_pluck(bass_n + (12 if s == 6 else 0), dur=0.45, vel=acc * 0.72, bright=900.0), pan=0.0)
        # Cinematic low taiko & crisp pulse percussion
        if heavy:
            add_stereo(buf, t0, cinematic_perc("taiko", vel=0.72), pan=0.0)
            add_stereo(buf, t0 + 1.5 * beat, cinematic_perc("taiko", vel=0.48), pan=-0.2)
            add_stereo(buf, t0 + 2.5 * beat, cinematic_perc("taiko", vel=0.62), pan=0.2)
            for s in range(8):
                add_stereo(buf, t0 + s * 0.5 * beat, cinematic_perc("tick", vel=0.38 if s % 2 == 0 else 0.22), pan=0.3 if s % 2 == 0 else -0.3)
        # Rapid sci-fi arpeggio layer
        if bar >= 8 and bar < 28:
            for s in range(8):
                note = notes[s % len(notes)] + 12
                add_stereo(buf, t0 + s * 0.5 * beat, synth_pluck(note, dur=0.38, vel=0.42, bright=2200.0), pan=-0.55 if s % 2 == 0 else 0.55)

    for start_bar in (4, 12, 20):
        for b_off, note, ndur in lead:
            ts = (start_bar * 4 + b_off) * beat
            add_stereo(buf, ts, felt_piano(note, dur=ndur * beat * 1.4, vel=0.88), pan=0.1)
            add_stereo(buf, ts, aether_bell(note + 12, dur=ndur * beat * 1.3, vel=0.54), pan=-0.2)
    return buf


def update_sounds_json() -> None:
    """Register all 8 streaming BGM events in annihilation/sounds.json and override ALL 31 vanilla music.* events."""
    # 1. Update annihilation/sounds.json (keep all existing 16 SFX untouched!)
    annih = json.loads(ANNIH_SOUNDS_JSON.read_text(encoding="utf-8"))
    bgm_entries = {
        "music_menu": "annihilation:music/bgm_menu_aether_era",
        "music_overworld_shattered": "annihilation:music/bgm_overworld_shattered_horizon",
        "music_overworld_industrial": "annihilation:music/bgm_overworld_industrial_pulse",
        "music_overworld_rebirth": "annihilation:music/bgm_overworld_rebirth_dawn",
        "music_underwater": "annihilation:music/bgm_underwater_hydro_sanctum",
        "music_wasteland": "annihilation:music/bgm_wasteland_irradiated_ash",
        "music_aether_realm": "annihilation:music/bgm_aether_expanse_starport",
        "music_boss_devourer": "annihilation:music/bgm_boss_aether_devourer",
    }
    for evt, snd in bgm_entries.items():
        annih[evt] = {
            "sounds": [{"name": snd, "stream": True, "volume": 0.85}]
        }
    ANNIH_SOUNDS_JSON.write_text(json.dumps(annih, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 2. Override ALL 31 vanilla MC 1.21.1 music.* sound events cleanly in minecraft/sounds.json!
    def s(name: str, weight: int = 1, vol: float = 0.85) -> dict:
        return {"name": name, "stream": True, "weight": weight, "volume": vol}

    ow_mix = [
        s("annihilation:music/bgm_overworld_shattered_horizon", 3),
        s("annihilation:music/bgm_overworld_industrial_pulse", 3),
        s("annihilation:music/bgm_overworld_rebirth_dawn", 2),
    ]
    creative_mix = [
        s("annihilation:music/bgm_overworld_industrial_pulse", 3),
        s("annihilation:music/bgm_overworld_rebirth_dawn", 3),
        s("annihilation:music/bgm_aether_expanse_starport", 2),
        s("annihilation:music/bgm_overworld_shattered_horizon", 2),
    ]
    nether_mix = [
        s("annihilation:music/bgm_wasteland_irradiated_ash", 3),
        s("annihilation:music/bgm_overworld_shattered_horizon", 1),
    ]

    mc = {
        "ui.button.click": {
            "replace": True,
            "sounds": ["annihilation:ui_click_blip"],
        },
        "music.menu": {
            "replace": True,
            "sounds": [s("annihilation:music/bgm_menu_aether_era", 3), s("annihilation:music/bgm_aether_expanse_starport", 1)],
        },
        "music.game": {"replace": True, "sounds": ow_mix},
        "music.creative": {"replace": True, "sounds": creative_mix},
        "music.credits": {"replace": True, "sounds": [s("annihilation:music/bgm_overworld_rebirth_dawn", 2), s("annihilation:music/bgm_menu_aether_era", 1)]},
        "music.under_water": {"replace": True, "sounds": [s("annihilation:music/bgm_underwater_hydro_sanctum", 3)]},
        "music.end": {"replace": True, "sounds": [s("annihilation:music/bgm_aether_expanse_starport", 3)]},
        "music.dragon": {"replace": True, "sounds": [s("annihilation:music/bgm_boss_aether_devourer", 3)]},
    }
    for n_evt in (
        "music.nether.basalt_deltas", "music.nether.crimson_forest",
        "music.nether.nether_wastes", "music.nether.soul_sand_valley",
        "music.nether.warped_forest",
    ):
        mc[n_evt] = {"replace": True, "sounds": nether_mix}
    for ow_evt in (
        "music.overworld.badlands", "music.overworld.bamboo_jungle",
        "music.overworld.cherry_grove", "music.overworld.deep_dark",
        "music.overworld.desert", "music.overworld.dripstone_caves",
        "music.overworld.flower_forest", "music.overworld.forest",
        "music.overworld.frozen_peaks", "music.overworld.grove",
        "music.overworld.jagged_peaks", "music.overworld.jungle",
        "music.overworld.lush_caves", "music.overworld.meadow",
        "music.overworld.old_growth_taiga", "music.overworld.snowy_slopes",
        "music.overworld.sparse_jungle", "music.overworld.stony_peaks",
        "music.overworld.swamp",
    ):
        if ow_evt in ("music.overworld.deep_dark", "music.overworld.badlands"):
            mc[ow_evt] = {"replace": True, "sounds": [s("annihilation:music/bgm_wasteland_irradiated_ash", 2), s("annihilation:music/bgm_overworld_shattered_horizon", 2)]}
        else:
            mc[ow_evt] = {"replace": True, "sounds": ow_mix}

    MC_SOUNDS_JSON.write_text(json.dumps(mc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Updated {ANNIH_SOUNDS_JSON.name} (+8 BGM) & {MC_SOUNDS_JSON.name} (31 vanilla music.* overridden)")


def main() -> None:
    tracks = [
        ("bgm_menu_aether_era.ogg", compose_menu_aether_era, 0.36, 0.62),
        ("bgm_overworld_shattered_horizon.ogg", compose_overworld_shattered, 0.42, 0.66),
        ("bgm_overworld_industrial_pulse.ogg", compose_overworld_industrial, 0.30, 0.56),
        ("bgm_overworld_rebirth_dawn.ogg", compose_overworld_rebirth, 0.38, 0.62),
        ("bgm_underwater_hydro_sanctum.ogg", compose_underwater_hydro, 0.46, 0.68),
        ("bgm_wasteland_irradiated_ash.ogg", compose_wasteland_ash, 0.44, 0.66),
        ("bgm_aether_expanse_starport.ogg", compose_aether_realm, 0.42, 0.65),
        ("bgm_boss_aether_devourer.ogg", compose_boss_devourer, 0.28, 0.54),
    ]
    total_kb = 0.0
    for fname, fn, wet, dec in tracks:
        stereo = fn()
        dur_s = len(stereo) / SR
        kb = master_and_export_ogg(stereo, SOUNDS_DIR / fname, wet=wet, decay=dec)
        total_kb += kb
        print(f"  [OST] {fname:38s} | {dur_s:5.1f}s | {kb:6.1f} KB")
    update_sounds_json()
    print(f"[PASS] All 8 「湮灭：以太纪元」 stereo OST tracks synthesized ({total_kb/1024:.2f} MB total)!")


if __name__ == "__main__":
    main()
