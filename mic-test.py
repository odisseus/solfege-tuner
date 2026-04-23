import sounddevice as sd
import numpy as np

print("=== Available audio devices ===")
print(sd.query_devices())
print(f"\nDefault input device: {sd.default.device}")

print("\n=== Recording 3 seconds from default input ===")
print("Play your tone NOW...")
rec = sd.rec(int(3 * 44100), samplerate=44100, channels=1, dtype='float32')
sd.wait()

rms = np.sqrt(np.mean(rec**2))
peak = np.max(np.abs(rec))
print(f"\nRMS level: {rms:.5f}")
print(f"Peak level: {peak:.5f}")

if peak < 0.001:
    print("❌ Almost no signal — wrong input device or mic muted.")
elif peak < 0.01:
    print("⚠️  Signal very weak — raise input volume or move closer.")
else:
    print("✓ Signal looks fine.")