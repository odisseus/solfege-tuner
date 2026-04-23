#!/usr/bin/env python3
"""Real-time singing pitch analyzer with solfège output."""

import numpy as np
import sounddevice as sd
import aubio
import sys

# ---------------- Configuration ----------------
SAMPLE_RATE = 44100
BUFFER_SIZE = 2048      # ~46 ms per analysis window
HOP_SIZE    = 1024
TOLERANCE   = 0.18       # YIN confidence threshold (lower = stricter)
A4_FREQ     = 440.0     # reference pitch; change to 442 if desired
MIN_LEVEL   = 0.001      # RMS gate — ignore silence/noise
DEBUG       = True
# -----------------------------------------------

SOLFEGE = ["do", "do#", "re", "re#", "mi", "fa", "fa#",
           "sol", "sol#", "la", "la#", "si"]
NOTES   = ["C",  "C#",  "D",  "D#",  "E",  "F",  "F#",
           "G",   "G#",  "A",  "A#",  "B"]

# Initialize aubio pitch detector (YIN-FFT works very well for voice)
pitch_detector = aubio.pitch("yin", BUFFER_SIZE, HOP_SIZE, SAMPLE_RATE)
pitch_detector.set_unit("Hz")
pitch_detector.set_tolerance(TOLERANCE)

def freq_to_note(freq):
    """Return (solfege, note_name, octave, cents_deviation)."""
    midi_f  = 69 + 12 * np.log2(freq / A4_FREQ)
    midi_i  = int(round(midi_f))
    cents   = (midi_f - midi_i) * 100.0
    pc      = midi_i % 12
    octave  = midi_i // 12 - 1
    return SOLFEGE[pc], NOTES[pc], octave, cents

def tuning_bar(cents, width=41):
    """ASCII bar showing -50..0..+50 cents."""
    c = max(-50, min(50, cents))
    center = width // 2
    pos    = center + int(round(c / 50 * center))
    bar = ['-'] * width
    bar[center] = '|'                       # perfect-pitch mark
    bar[pos]   = '#' if abs(cents) <= 10 else '*'
    return '[' + ''.join(bar) + ']'

def audio_callback(indata, frames, time_info, status):
    if status:
        print(status, file=sys.stderr)

    samples = indata[:, 0].astype(np.float32)

    # Simple RMS gate
    rms = np.sqrt(np.mean(samples**2))
    if rms < MIN_LEVEL:
        sys.stdout.write("\r(silent)".ljust(90))
        sys.stdout.flush()
        return

    freq = pitch_detector(samples)[0]
    conf = pitch_detector.get_confidence()

    if freq <= 0:
        sys.stdout.write(f"\r(no clear pitch) rms={rms:.4f} conf={conf:.2f}".ljust(80))
        sys.stdout.flush()
        return

    solf, note, octv, cents = freq_to_note(freq)
    direction = "♯ sharp" if cents > 5 else ("♭ flat " if cents < -5 else "✓ in tune")
    bar = tuning_bar(cents)

    line = (f"\r{solf:>4} ({note}{octv})  "
            f"conf {conf:.2f}  "
            f"{freq:7.2f} Hz  "
            f"{cents:+6.1f} cents  "
            f"{bar}  {direction}")
    sys.stdout.write(line.ljust(90))
    sys.stdout.flush()

def main():
    print("Real-time Pitch Analyzer — sing into your microphone.")
    print("Press Ctrl+C to quit.\n")
    print(f"{'note':>11}  {'frequency':>10}  {'cents':>11}  {'tuning bar':^43}")
    try:
        with sd.InputStream(channels=1,
                            samplerate=SAMPLE_RATE,
                            blocksize=HOP_SIZE,
                            dtype='float32',
                            callback=audio_callback):
            while True:
                sd.sleep(1000)
    except KeyboardInterrupt:
        print("\nBye!")

if __name__ == "__main__":
    main()