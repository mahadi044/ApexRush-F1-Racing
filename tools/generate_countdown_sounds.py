import math
import wave
import struct
import os

sample_rate = 44100
output_dir = "assets/audio"
os.makedirs(output_dir, exist_ok=True)

sounds = {
    "countdown_3.wav": (660, 0.35),
    "countdown_2.wav": (660, 0.35),
    "countdown_1.wav": (880, 0.35),
    "countdown_go.wav": (1320, 0.75),
}

for filename, (frequency, duration) in sounds.items():
    samples = []

    for i in range(int(sample_rate * duration)):
        t = i / sample_rate

        attack = min(1.0, t / 0.025)
        release = min(1.0, (duration - t) / 0.06)
        envelope = max(0.0, min(attack, release))

        tone = math.sin(2 * math.pi * frequency * t)
        sample = int(tone * envelope * 23000)

        samples.append(struct.pack("<h", sample))

    with wave.open(os.path.join(output_dir, filename), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(samples))

    print("Created:", filename)

print("Countdown sound effects generated successfully!")
