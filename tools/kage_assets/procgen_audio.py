#!/usr/bin/env python3
"""Original KAGE sound design + score generator (numpy/scipy).

Everything here is synthesised from scratch, so the game owns the audio outright. No sampled
recordings, no lifted tracks. House sound follows .agents/skills/kage-procedural-audio/SKILL.md.

Beds loop seamlessly (equal-power circular crossfade); one-shots are mono 16-bit WAV.
Run: python3 tools/kage_assets/procgen_audio.py [--only cue_id]
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(ROOT, "Assets", "Audio")
GEN = "tools/kage_assets/procgen_audio.py"
LICENCE = "Original work (KAGE procedural audio generator)"
LICENCE_URL = "https://github.com/kartiksharma-TheX/KAGE/blob/main/docs/ASSET_PIPELINE.md"
SR = 44100

sys.path.insert(0, ROOT)
from tools.kage_assets import manifest as M  # noqa: E402


# ---------------------------------------------------------------- dsp helpers
def noise(n, rng, channels=2):
    return rng.standard_normal((n, channels))


def spectral_filter(x, lo, hi, tilt=0.0):
    """Zero-phase band filter with smooth shoulders; tilt<0 = darker, >0 = brighter."""
    n = x.shape[0]
    spec = np.fft.rfft(x, axis=0)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = np.ones_like(freqs)
    if lo > 0:
        mask *= 1.0 / (1.0 + (lo / np.maximum(freqs, 1e-6)) ** 4)
    if hi > 0:
        mask *= 1.0 / (1.0 + (freqs / hi) ** 4)
    if tilt:
        with np.errstate(divide="ignore"):
            mask *= np.where(freqs > 0, (np.maximum(freqs, 1.0) / 1000.0) ** tilt, 1.0)
    mask[0] = 0.0
    return np.fft.irfft(spec * mask[:, None], n=n, axis=0)


def lfo(n, rate, depth, rng=None, phase=None):
    t = np.arange(n) / SR
    p = rng.uniform(0, 2 * np.pi) if phase is None else phase
    return 1.0 - depth * 0.5 * (1.0 - np.cos(2 * np.pi * rate * t + p))


def decay_env(n, attack, tau):
    t = np.arange(n) / SR
    env = np.exp(-np.maximum(t - attack, 0) / tau)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return np.where(t < attack, a, env)


def reverb(x, seconds=1.6, wet=0.35, rng=None):
    rng = rng or np.random.default_rng(7)
    n_ir = int(seconds * SR)
    ir = rng.standard_normal((n_ir, x.shape[1] if x.ndim > 1 else 1)) * \
        decay_env(n_ir, 0.005, seconds / 3.0)[:, None]
    ir = spectral_filter(ir, 120, 5200)
    ir /= np.max(np.abs(ir))
    out = np.zeros_like(x, dtype=np.float32)
    ch = x.shape[1] if x.ndim > 1 else 1
    for c in range(ch):
        src = (x[:, c] if x.ndim > 1 else x).astype(np.float32)
        wetsig = fftconvolve(src, ir[:, c % ir.shape[1]].astype(np.float32))[: len(src)]
        out[:, c] = (1 - wet) * src + wet * wetsig / max(float(np.max(np.abs(wetsig))), 1e-6)
    return out


def loopify(x, cross_seconds=1.2):
    """Equal-power circular crossfade so the file loops without a seam."""
    k = int(cross_seconds * SR)
    if k * 2 >= len(x):
        return x
    head, tail = x[:k].copy(), x[-k:].copy()
    ramp = np.linspace(0, np.pi / 2, k)[:, None]
    blended = tail * np.cos(ramp) + head * np.sin(ramp)
    return np.vstack([blended, x[k:-k]])


def normalise(x, peak_db=-3.0):
    peak = np.max(np.abs(x)) or 1.0
    return x * (10 ** (peak_db / 20.0) / peak)


def fade(x, ms=12):
    k = int(SR * ms / 1000)
    if k * 2 >= len(x):
        return x
    env = np.ones(len(x))
    env[:k] = np.linspace(0, 1, k)
    env[-k:] = np.linspace(1, 0, k)
    return x * (env[:, None] if x.ndim > 1 else env)


def stereo(x_mono, width=0.0, rng=None):
    if x_mono.ndim == 2:
        return x_mono
    rng = rng or np.random.default_rng(3)
    other = x_mono if width <= 0 else x_mono + width * spectral_filter(
        rng.standard_normal(len(x_mono)), 80, 9000) * np.max(np.abs(x_mono))
    return np.stack([x_mono, other], axis=1)


# ---------------------------------------------------------------- cues
def cue_rain_heavy(rng):
    n = 24 * SR
    base = spectral_filter(noise(n, rng), 180, 7000, tilt=-0.25)
    base *= lfo(n, 0.08, 0.35, rng)[:, None]
    drops = np.zeros((n, 2))
    for _ in range(1400):
        i = rng.integers(0, n - 4000)
        amp = rng.uniform(0.02, 0.14)
        length = rng.integers(300, 1800)
        burst = rng.standard_normal((length, 2)) * decay_env(length, 0.0005, 0.008)[:, None]
        drops[i:i + length] += burst * amp
    drops = spectral_filter(drops, 900, 12000)
    return loopify(normalise(base * 0.8 + drops, -6))


def cue_rain_drizzle(rng):
    n = 20 * SR
    base = spectral_filter(noise(n, rng), 400, 5200, tilt=-0.5) * 0.45
    drops = np.zeros((n, 2))
    for _ in range(420):
        i = rng.integers(0, n - 3000)
        length = rng.integers(200, 900)
        drops[i:i + length] += rng.standard_normal((length, 2)) * \
            decay_env(length, 0.0005, 0.006)[:, None] * rng.uniform(0.01, 0.05)
    return loopify(normalise(spectral_filter(drops, 1200, 11000) + base, -9))


def cue_wind_low(rng):
    n = 24 * SR
    bed = spectral_filter(noise(n, rng), 45, 520, tilt=-0.4)
    bed *= lfo(n, 0.05, 0.6, rng)[:, None] * lfo(n, 0.017, 0.4, rng)[:, None]
    whistle = spectral_filter(noise(n, rng), 700, 1500) * lfo(n, 0.09, 0.8, rng)[:, None] * 0.08
    return loopify(normalise(bed + whistle, -8))


def cue_forest_night(rng):
    n = 24 * SR
    air = spectral_filter(noise(n, rng), 300, 2600, tilt=-0.6) * 0.25
    air *= lfo(n, 0.03, 0.4, rng)[:, None]
    insects = np.zeros((n, 2))
    t = 0
    while t < n - 8000:
        t += int(rng.uniform(0.35, 1.4) * SR)
        length = int(rng.uniform(0.02, 0.05) * SR)
        if t + length >= n:
            break
        tone = np.sin(2 * np.pi * rng.uniform(3800, 5200) * np.arange(length) / SR)
        insects[t:t + length] += (tone * decay_env(length, 0.002, 0.02))[:, None] * 0.03
    return loopify(normalise(air + insects, -11))


def cue_room_tone(rng):
    n = 20 * SR
    hum = 0.03 * np.sin(2 * np.pi * 50 * np.arange(n) / SR)[:, None]
    hum += 0.012 * np.sin(2 * np.pi * 100 * np.arange(n) / SR + 0.7)[:, None]
    air = spectral_filter(noise(n, rng), 60, 900, tilt=-0.8) * 0.10
    return loopify(normalise(hum + air, -14))


def cue_electrical_hum(rng):
    n = 12 * SR
    t = np.arange(n) / SR
    sig = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f, a in
              ((100, 0.05), (200, 0.02), (300, 0.012), (50, 0.02)))
    wobble = 1 + 0.02 * np.sin(2 * np.pi * 0.3 * t)
    return loopify(normalise((sig * wobble)[:, None] + spectral_filter(noise(n, rng), 200, 4000) * 0.02, -16))


def cue_tape_hiss(rng):
    n = 12 * SR
    hiss = spectral_filter(noise(n, rng), 1500, 14000, tilt=0.5) * 0.12
    wow = 1 + 0.004 * np.sin(2 * np.pi * 0.6 * np.arange(n) / SR)
    tone = 0.006 * np.sin(2 * np.pi * 60 * np.cumsum(wow) / SR)[:, None]
    return loopify(normalise(hiss + tone, -18))


def cue_radio_static(rng):
    n = 10 * SR
    static = spectral_filter(noise(n, rng), 500, 6000, tilt=0.3) * 0.18
    gate = (np.sin(2 * np.pi * 0.7 * np.arange(n) / SR) > 0.2).astype(float)[:, None]
    return loopify(normalise(static * (0.4 + 0.6 * gate), -12))


def cue_bell_distant(rng):
    n = int(7.0 * SR)
    t = np.arange(n) / SR
    partials = ((196, 0.5, 2.6), (523, 0.28, 1.8), (784, 0.16, 1.4),
                (1176, 0.09, 1.0), (1568, 0.05, 0.7))
    sig = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / tau) for f, a, tau in partials)
    sig = spectral_filter(sig[:, None], 80, 6000)
    return fade(normalise(reverb(sig, 3.2, 0.45, rng), -10), 40)


def cue_wood_creak(rng):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    env = decay_env(n, 0.05, 0.45)
    groan = np.sin(2 * np.pi * (90 + 40 * np.sin(2 * np.pi * 3.2 * t)) * t)
    grit = spectral_filter(rng.standard_normal((n, 1)), 300, 2500) * 0.4
    return fade(normalise((groan[:, None] * env[:, None]) + grit * env[:, None], -8), 20)


def cue_door_slide(rng):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    friction = spectral_filter(rng.standard_normal((n, 1)), 200, 3000, tilt=-0.3)
    friction *= (np.sin(2 * np.pi * 2.6 * t) ** 2)[:, None]
    thump = np.sin(2 * np.pi * 70 * t)[:, None] * decay_env(n, 0.001, 0.05)[:, None]
    return fade(normalise(friction * 0.5 + thump * 0.6, -7), 15)


def cue_footstep_wet(seed_offset=0):
    rng = np.random.default_rng(101 + seed_offset)
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    body = spectral_filter(rng.standard_normal((n, 1)), 60, 700) * decay_env(n, 0.001, 0.05)[:, None]
    splash = spectral_filter(rng.standard_normal((n, 1)), 900, 9000) * decay_env(n, 0.004, 0.07)[:, None]
    return fade(normalise(body * 0.9 + splash * 0.5, -8), 10)


def cue_footstep_wood(seed_offset=0):
    rng = np.random.default_rng(201 + seed_offset)
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 85 * t)[:, None] * decay_env(n, 0.001, 0.045)[:, None]
    resonance = sum(np.sin(2 * np.pi * f * t)[:, None] * a * decay_env(n, 0.002, tau)[:, None]
                    for f, a, tau in ((180, 0.3, 0.09), (320, 0.18, 0.06), (640, 0.08, 0.04)))
    grit = spectral_filter(rng.standard_normal((n, 1)), 700, 5000) * decay_env(n, 0.001, 0.02)[:, None] * 0.15
    return fade(normalise(thump * 0.8 + resonance + grit, -9), 10)


def cue_kage_swell(rng):
    n = int(5.0 * SR)
    t = np.arange(n) / SR
    swell = spectral_filter(noise(n, rng), 120, 2600) * ((t / t[-1]) ** 2.2)[:, None]
    pulse = np.sin(2 * np.pi * 31 * t) * np.exp(-np.maximum(t - 4.2, 0) ** 2 / 0.02)
    breath = spectral_filter(noise(n, rng), 900, 2200) * np.exp(-((t - 4.3) / 0.35) ** 2)[:, None] * 0.35
    sig = swell * 0.5 + pulse[:, None] + breath
    return fade(normalise(reverb(sig, 2.0, 0.3, rng), -6), 30)


def cue_drone_dread(rng):
    n = 40 * SR
    t = np.arange(n) / SR
    bed = np.zeros((n, 2))
    for f, a, det in ((41.2, 0.30, 0.06), (55.0, 0.22, 0.09), (82.4, 0.14, 0.12),
                      (110.0, 0.08, 0.15), (164.8, 0.05, 0.2)):
        for c in range(2):
            bed[:, c] += a * np.sin(2 * np.pi * (f + det * (c * 2 - 1)) * t + rng.uniform(0, 6))
    air = spectral_filter(noise(n, rng), 200, 3000, tilt=-0.7) * 0.10
    swell = lfo(n, 0.021, 0.7, rng)[:, None]
    return loopify(normalise(bed * swell + air * 0.6, -12))


def cue_piano_sparse(rng):
    n = 40 * SR
    out = np.zeros((n, 2))

    def note(freq, start, gain=0.5, tau=2.4):
        length = min(int(6 * SR), n - start)
        if length <= 0:
            return
        t = np.arange(length) / SR
        env = decay_env(length, 0.006, tau)
        sig = np.zeros(length)
        for k, amp in ((1, 1.0), (2, 0.35), (3, 0.18), (4.2, 0.08), (5.4, 0.05)):
            sig += amp * np.sin(2 * np.pi * freq * k * t)
        out[start:start + length] += (gain * sig * env)[:, None]

    for start_s, freq, gain in ((0.5, 146.83, 0.5), (6.0, 220.0, 0.35), (13.5, 174.61, 0.42),
                                (21.0, 110.0, 0.5), (29.0, 196.0, 0.3), (37.0, 87.31, 0.45),
                                (36.0, 146.83, 0.32)):
        note(freq, int(start_s * SR), gain)
    return loopify(normalise(reverb(out, 2.4, 0.4, rng), -12))


CUES = {
    "amb_rain_heavy":      (cue_rain_heavy, "Beds", True,  "ogg"),
    "amb_rain_drizzle":    (cue_rain_drizzle, "Beds", True, "ogg"),
    "amb_wind_low":        (cue_wind_low, "Beds", True, "ogg"),
    "amb_forest_night":    (cue_forest_night, "Beds", True, "ogg"),
    "amb_room_tone":       (cue_room_tone, "Beds", True, "ogg"),
    "amb_electrical_hum":  (cue_electrical_hum, "Beds", True, "ogg"),
    "sfx_tape_hiss":       (cue_tape_hiss, "Beds", True, "ogg"),
    "sfx_radio_static":    (cue_radio_static, "Beds", True, "ogg"),
    "muz_drone_dread":     (cue_drone_dread, "Music", True, "ogg"),
    "muz_piano_sparse":    (cue_piano_sparse, "Music", True, "ogg"),
    "sfx_bell_distant":    (cue_bell_distant, "SFX", False, "wav"),
    "sfx_wood_creak":      (cue_wood_creak, "SFX", False, "wav"),
    "sfx_door_slide":      (cue_door_slide, "SFX", False, "wav"),
    "sfx_kage_swell":      (cue_kage_swell, "SFX", False, "wav"),
    "sfx_footstep_wet_a":  (lambda r: cue_footstep_wet(0), "Footsteps", False, "wav"),
    "sfx_footstep_wet_b":  (lambda r: cue_footstep_wet(1), "Footsteps", False, "wav"),
    "sfx_footstep_wet_c":  (lambda r: cue_footstep_wet(2), "Footsteps", False, "wav"),
    "sfx_footstep_wood_a": (lambda r: cue_footstep_wood(0), "Footsteps", False, "wav"),
    "sfx_footstep_wood_b": (lambda r: cue_footstep_wood(1), "Footsteps", False, "wav"),
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    args = ap.parse_args()
    made = 0
    for cue_id, (fn, folder, is_loop, fmt) in CUES.items():
        if args.only and args.only != cue_id:
            continue
        rng = np.random.default_rng(abs(hash(cue_id)) % (2 ** 32))
        sig = fn(rng)
        if sig.ndim == 1:
            sig = stereo(sig, 0.06, rng)
        sig = np.asarray(sig, dtype=np.float32)
        path = os.path.join(AUDIO, folder, f"{cue_id}.{fmt}")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if fmt == "wav":
            sf.write(path, sig, SR, subtype="PCM_16")
        else:
            sf.write(path, sig, SR, format="OGG", subtype="VORBIS")
        dur = len(sig) / SR
        M.upsert(M.Record(
            asset_id=f"KAGE_AUD_{cue_id.upper()}",
            asset_name=cue_id,
            creator="KAGE procedural generator",
            source_url=f"repo:{GEN}",
            source_page=f"repo:{GEN}",
            licence_name=LICENCE,
            licence_url=LICENCE_URL,
            original_filename=os.path.basename(path),
            project_path=os.path.relpath(path, ROOT),
            sha256=M.sha256_of(path),
            modifications="none (deterministic generation)",
            platform_usage="pc+android",
            review_status="cleared",
            reviewer_notes=f"{'loop, crossfaded seam' if is_loop else 'one-shot'}; "
                           f"{dur:.1f}s; {SR} Hz; mixer bus "
                           f"{'Music' if folder == 'Music' else 'Ambience' if folder == 'Beds' else 'SFX'}",
        ), kind="audio")
        print(f"  {cue_id:22s} {folder:9s} {dur:5.1f}s  {os.path.getsize(path)/1024:7.1f} KB")
        made += 1
    print(f"audio: {made} cues written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
