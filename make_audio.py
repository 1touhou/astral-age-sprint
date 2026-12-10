#!/usr/bin/env python3
"""make_audio.py — synthesize an ORIGINAL 60-second ambient soundtrack.

Pure Python standard library (wave, math, random). No borrowed music,
no samples, no recordings. Dreamy slow pad chords (Cmaj9 -> Am9 -> Fmaj9
-> G6) with a gentle high shimmer arpeggio and soft filtered-noise wind.
Output: 44.1 kHz stereo 16-bit WAV.
"""

import math
import random
import struct
import sys
import wave

SR = 44100
DURATION = 60.0
N = int(SR * DURATION)

# Pad chords: (start_s, [frequencies in Hz]).
# Each chord lasts 15 s; adjacent chords crossfade over 3 s.
CHORDS = [
    (0.0, [130.81, 164.81, 196.00, 246.94, 293.66]),   # Cmaj9
    (15.0, [110.00, 130.81, 164.81, 196.00, 246.94]),  # Am9
    (30.0, [87.31, 110.00, 130.81, 164.81, 196.00]),   # Fmaj9
    (45.0, [98.00, 123.47, 146.83, 164.81, 220.00]),   # G6
]
CHORD_LEN = 15.0
XFADE = 3.0

# Shimmer arpeggio: (time_s, freq_hz, pan 0=left .. 1=right).
ARP_NOTES = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 783.99,
             659.25, 880.00, 1046.50, 1318.51, 1046.50, 880.00, 783.99,
             659.25, 587.33, 523.25, 659.25, 783.99, 880.00, 1046.50,
             880.00, 783.99, 659.25, 587.33, 523.25, 587.33, 659.25,
             783.99, 880.00, 1046.50, 1318.51, 1046.50, 880.00, 783.99,
             659.25, 587.33, 523.25, 659.25, 783.99]
ARP_STEP = 1.5        # seconds between notes
ARP_AMP = 0.055
ARP_TAU = 1.4         # exponential decay, seconds

WIND_AMP = 0.045


def chord_envelope(t, start):
    """Slow attack, sustain, slow release for one chord window."""
    rel = t - start
    if rel < 0 or rel > CHORD_LEN:
        return 0.0
    # attack over first 2.5 s
    a = min(1.0, rel / 2.5)
    # release over last 3 s (overlaps the next chord's attack)
    r = min(1.0, (CHORD_LEN - rel) / 3.0)
    return a * r


def main(out_path):
    left = [0.0] * N
    right = [0.0] * N

    # --- shimmer arpeggio (added first, note by note) ---
    for k, freq in enumerate(ARP_NOTES):
        t0 = 1.0 + k * ARP_STEP
        if t0 >= DURATION - 1.0:
            break
        pan = 0.25 + 0.5 * (k % 2)          # alternate sides
        i0 = int(t0 * SR)
        span = int(4.0 * ARP_TAU * SR)      # decay tail
        omega = 2.0 * math.pi * freq / SR
        for j in range(min(span, N - i0)):
            env = math.exp(-j / (ARP_TAU * SR))
            s = ARP_AMP * env * math.sin(omega * j)
            left[i0 + j] += s * (1.0 - pan)
            right[i0 + j] += s * pan

    # --- pad + wind, sample by sample ---
    rng = random.Random(20261210)           # fixed seed: reproducible
    wind = 0.0
    # Per-note phase state, rebuilt per chord segment is unnecessary:
    # phases advance continuously; chord changes only swap amplitudes.
    phases = {}
    for chord in CHORDS:
        for f in chord[1]:
            phases[f] = rng.random() * 2.0 * math.pi

    for i in range(N):
        t = i / SR
        # slow global swell for the pad
        swell = 0.85 + 0.15 * math.sin(2.0 * math.pi * t / 30.0)
        pad_l = 0.0
        pad_r = 0.0
        for start, freqs in CHORDS:
            env = chord_envelope(t, start)
            if env <= 0.0:
                continue
            for fi, f in enumerate(freqs):
                # gentle per-note shimmer LFO
                lfo = 0.9 + 0.1 * math.sin(2.0 * math.pi * 0.05 * t
                                           + fi * 1.3 + f * 0.01)
                ph = phases[f] + 2.0 * math.pi * f * t
                s = math.sin(ph) + 0.35 * math.sin(2.0 * ph)
                amp = env * lfo / len(freqs)
                # spread notes slightly across the stereo field
                pan = 0.5 + 0.3 * math.sin(fi * 2.1)
                pad_l += s * amp * (1.0 - pan) * 2.0
                pad_r += s * amp * pan * 2.0
        # wind: white noise through a slow one-pole lowpass
        a = 0.0015 + 0.0010 * math.sin(2.0 * math.pi * t / 17.0)
        wind += a * (rng.uniform(-1.0, 1.0) - wind)
        wind_env = 0.6 + 0.4 * math.sin(2.0 * math.pi * t / 23.0 + 1.0)
        w = WIND_AMP * wind * 8.0 * wind_env
        left[i] += pad_l * 0.30 * swell + w
        right[i] += pad_r * 0.30 * swell + w

    # --- master fade in/out + normalize to peak 0.75 ---
    peak = 0.0
    for i in range(N):
        t = i / SR
        fade = min(1.0, t / 2.0, (DURATION - t) / 3.0)
        left[i] *= fade
        right[i] *= fade
        peak = max(peak, abs(left[i]), abs(right[i]))
    gain = 0.75 / peak if peak > 0 else 1.0

    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for i in range(N):
            l = max(-1.0, min(1.0, left[i] * gain))
            r = max(-1.0, min(1.0, right[i] * gain))
            frames += struct.pack("<hh", int(l * 32767), int(r * 32767))
        wf.writeframes(bytes(frames))
    print(f"wrote {out_path} ({DURATION:.0f}s, {SR} Hz stereo, peak {peak*gain:.2f})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "audio.wav")
