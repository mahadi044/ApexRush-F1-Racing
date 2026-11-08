import math
import wave
import struct
from pathlib import Path

SAMPLE_RATE = 44100
DURATION = 8
OUTPUT = Path("assets/audio/engine.wav")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with wave.open(str(OUTPUT), "wb") as audio:
    audio.setnchannels(1)
    audio.setsampwidth(2)
    audio.setframerate(SAMPLE_RATE)

    frames = []

    for i in range(SAMPLE_RATE * DURATION):
        t = i / SAMPLE_RATE

        # Engine-like layered frequencies
        frequency = 65 + 12 * math.sin(2 * math.pi * 0.4 * t)

        engine = (
            0.55 * math.sin(2 * math.pi * frequency * t)
            + 0.25 * math.sin(2 * math.pi * frequency * 2 * t)
            + 0.12 * math.sin(2 * math.pi * frequency * 3 * t)
        )

        # Gentle mechanical texture
        texture = 0.08 * math.sin(2 * math.pi * 900 * t)

        sample = int(max(-1, min(1, engine + texture)) * 18000)
        frames.append(struct.pack("<h", sample))

    audio.writeframes(b"".join(frames))

print(f"Engine sound created: {OUTPUT}")