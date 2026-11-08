import math
import random
import wave
import struct

sample_rate = 44100
duration = 0.8
output_file = "assets/audio/collision.wav"

samples = []

for i in range(int(sample_rate * duration)):
    t = i / sample_rate

    # Strong low-frequency impact
    low_impact = math.sin(2 * math.pi * 110 * t) * math.exp(-12 * t)

    # Sharp metallic crash
    metallic = (
        math.sin(2 * math.pi * 850 * t)
        + 0.5 * math.sin(2 * math.pi * 1450 * t)
    ) * math.exp(-18 * t)

    # Short broadband crash noise
    noise = random.uniform(-1, 1) * math.exp(-22 * t)

    # Secondary impact
    secondary = (
        math.sin(2 * math.pi * 220 * t)
        * math.exp(-35 * max(0, t - 0.12))
        if t >= 0.12 else 0
    )

    sound = (
        0.45 * low_impact
        + 0.30 * metallic
        + 0.35 * noise
        + 0.20 * secondary
    )

    sound = max(-1.0, min(1.0, sound))

    samples.append(struct.pack("<h", int(sound * 30000)))

with wave.open(output_file, "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(sample_rate)
    wav.writeframes(b"".join(samples))

print("New collision sound generated successfully!")
print("File:", output_file)
