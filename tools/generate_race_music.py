import math
import random
import wave
import struct
import os

SAMPLE_RATE = 22050
OUTPUT_DIR = "assets/audio"

os.makedirs(OUTPUT_DIR, exist_ok=True)
random.seed(7)


def add_tone(buffer, start, duration, frequency, volume=0.2,
             decay=3.0, harmonics=True):
    start_sample = int(start * SAMPLE_RATE)
    length = int(duration * SAMPLE_RATE)

    for i in range(length):
        index = start_sample + i

        if index >= len(buffer):
            break

        t = i / SAMPLE_RATE
        envelope = math.exp(-decay * t)

        value = math.sin(2 * math.pi * frequency * t)

        if harmonics:
            value += 0.3 * math.sin(
                2 * math.pi * frequency * 2 * t
            )

        buffer[index] += value * volume * envelope


def add_kick(buffer, start):
    start_sample = int(start * SAMPLE_RATE)
    duration = 0.22

    for i in range(int(duration * SAMPLE_RATE)):
        index = start_sample + i
        if index >= len(buffer):
            break

        t = i / SAMPLE_RATE
        frequency = 95 - 55 * (t / duration)
        envelope = math.exp(-18 * t)

        buffer[index] += (
            math.sin(2 * math.pi * frequency * t)
            * 0.65 * envelope
        )


def add_snare(buffer, start):
    start_sample = int(start * SAMPLE_RATE)
    duration = 0.16

    for i in range(int(duration * SAMPLE_RATE)):
        index = start_sample + i
        if index >= len(buffer):
            break

        t = i / SAMPLE_RATE
        envelope = math.exp(-22 * t)
        noise = random.uniform(-1, 1)

        buffer[index] += noise * 0.22 * envelope


def save_wav(filename, buffer):
    peak = max(abs(x) for x in buffer) or 1.0
    scale = min(0.90 / peak, 1.0)

    with wave.open(
        os.path.join(OUTPUT_DIR, filename), "wb"
    ) as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)

        frames = bytearray()

        for sample in buffer:
            value = int(max(-1, min(1, sample * scale)) * 32767)
            frames.extend(struct.pack("<h", value))

        wav.writeframes(frames)

    print("Created:", filename)


# -------------------------------------------------
# 1. Original looping electronic racing background
# -------------------------------------------------

duration = 8.0
music = [0.0] * int(duration * SAMPLE_RATE)

beat = 0.5

for index in range(16):
    time = index * beat

    add_kick(music, time)

    if index % 4 in (1, 3):
        add_snare(music, time)

    add_tone(
        music, time, 0.08, 8500,
        volume=0.035, decay=35, harmonics=False
    )

    add_tone(
        music, time + 0.25, 0.06, 9500,
        volume=0.025, decay=40, harmonics=False
    )

bass_notes = [55, 55, 65.41, 73.42, 55, 55, 82.41, 73.42]

for index, frequency in enumerate(bass_notes):
    add_tone(
        music, index * beat, 0.46, frequency,
        volume=0.17, decay=2.5
    )

lead_notes = [
    440, 523.25, 659.25, 523.25,
    493.88, 587.33, 698.46, 587.33,
    440, 523.25, 659.25, 783.99,
    698.46, 659.25, 587.33, 523.25
]

for index, frequency in enumerate(lead_notes):
    add_tone(
        music, index * 0.25, 0.22, frequency,
        volume=0.075, decay=5
    )

save_wav("race_background.wav", music)


# -------------------------------------------------
# 2. Victory sound
# -------------------------------------------------

victory = [0.0] * int(2.5 * SAMPLE_RATE)

victory_notes = [
    (0.00, 523.25),
    (0.22, 659.25),
    (0.44, 783.99),
    (0.72, 1046.50),
    (1.15, 1318.51),
    (1.55, 1567.98),
]

for start, frequency in victory_notes:
    add_tone(
        victory, start, 0.75, frequency,
        volume=0.22, decay=2.2
    )

save_wav("victory.wav", victory)


# -------------------------------------------------
# 3. Podium celebration fanfare
# -------------------------------------------------

podium = [0.0] * int(3.2 * SAMPLE_RATE)

chords = [
    (0.00, [523.25, 659.25, 783.99]),
    (0.85, [587.33, 739.99, 880.00]),
    (1.70, [659.25, 783.99, 1046.50]),
    (2.35, [783.99, 987.77, 1174.66]),
]

for start, frequencies in chords:
    for frequency in frequencies:
        add_tone(
            podium, start, 0.85, frequency,
            volume=0.16, decay=2.0
        )

save_wav("podium.wav", podium)

print("\nAll race music and celebration sounds generated!")
