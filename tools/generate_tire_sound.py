
import math
import random
import wave
import struct
from pathlib import Path

SAMPLE_RATE = 44100
DURATION = 3
OUTPUT = Path("assets/audio/tire_screech.wav")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with wave.open(str(OUTPUT), "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(SAMPLE_RATE)

    frames = []

    for i in range(SAMPLE_RATE * DURATION):
        t = i / SAMPLE_RATE

        frequency = 1800 + 250 * math.sin(2 * math.pi * 5 * t)

        tone = math.sin(2 * math.pi * frequency * t)
        noise = random.uniform(-1, 1) * 0.25

        fade_in = min(t / 0.15, 1)
        fade_out = min((DURATION - t) / 0.2, 1)
        envelope = max(0, min(fade_in, fade_out))

        sample = (tone * 0.55 + noise) * envelope
        sample = int(max(-1, min(1, sample)) * 18000)

        frames.append(struct.pack("<h", sample))

    audio.writeframes(b"".join(frames))

print(f"Tire screech sound created: {OUTPUT}")
