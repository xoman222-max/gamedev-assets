#!/usr/bin/env python3
"""
Procedural Chiptune SFX & BGM Generator for Retro Fantasy RPG
Pure Python stdlib (wave, struct, math, random) — zero external dependencies.
Outputs 22050 Hz, 16-bit signed mono PCM WAV files.

Run from repository root:
    python3 source/audio/generate_audio.py
"""

import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SR = 22050

# Note frequencies (Hz)
NOTES = {
    "REST": 0.0,
    "C3": 130.81, "D3": 146.83, "E3": 164.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "B3": 246.94,
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00, "A4": 440.00, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99, "A5": 880.00, "B5": 987.77,
    "C6": 1046.50,
    "Bb3": 233.08, "Eb4": 311.13, "Ab4": 415.30, "Bb4": 466.16, "F#4": 369.99, "G#4": 415.30,
    "F#3": 185.00, "G#3": 207.65, "Eb3": 155.56, "D#4": 311.13,
}


def save_wav(rel_path: str, samples: list[float]):
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    # Soft normalize / clamp
    peak = max((abs(s) for s in samples), default=1.0)
    scale = 0.85 / peak if peak > 0.85 else 1.0
    pcm = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s * scale))
        pcm.extend(struct.pack("<h", int(v * 32767)))
    with wave.open(str(out), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))


def osc(wave_type: str, phase: float) -> float:
    p = phase % 1.0
    if wave_type == "square":
        return 1.0 if p < 0.5 else -1.0
    if wave_type == "pulse25":
        return 1.0 if p < 0.25 else -1.0
    if wave_type == "triangle":
        return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p
    if wave_type == "saw":
        return 2.0 * p - 1.0
    if wave_type == "sine":
        return math.sin(2.0 * math.pi * p)
    if wave_type == "noise":
        return random.uniform(-1.0, 1.0)
    return 0.0


def render_sweep(f_start: float, f_end: float, dur: float, wave_type: str = "square",
                 vol: float = 0.5, decay: float = 3.0) -> list[float]:
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        frac = i / max(1, n - 1)
        freq = f_start + (f_end - f_start) * frac
        env = math.exp(-decay * frac) * min(1.0, i / (SR * 0.004))
        phase += freq / SR
        out.append(osc(wave_type, phase) * env * vol)
    return out


def render_notes(seq: list[tuple[str, float]], wave_type: str = "square",
                 vol: float = 0.35, attack: float = 0.006, release: float = 0.04) -> list[float]:
    out = []
    phase = 0.0
    for note, dur in seq:
        freq = NOTES[note]
        n = int(SR * dur)
        att_n = max(1, int(SR * attack))
        rel_n = max(1, int(SR * min(release, dur * 0.4)))
        for i in range(n):
            if freq == 0.0:
                out.append(0.0)
                continue
            env = 1.0
            if i < att_n:
                env = i / att_n
            elif i >= n - rel_n:
                env = (n - i) / rel_n
            phase += freq / SR
            out.append(osc(wave_type, phase) * env * vol)
    return out


def mix(tracks: list[list[float]]) -> list[float]:
    length = max(len(t) for t in tracks)
    out = [0.0] * length
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


# ---------------------------------------------------------------------------
# SFX (12 crisp retro game sound effects)
# ---------------------------------------------------------------------------
def build_sfx():
    random.seed(42)

    # Sword swing: fast filtered noise whoosh + quick low pulse
    whoosh = render_sweep(900, 180, 0.14, "noise", 0.35, 3.8)
    edge = render_sweep(520, 140, 0.11, "triangle", 0.25, 4.5)
    save_wav("audio/sfx/sfx_sword_swing.wav", mix([whoosh, edge]))

    # Hit enemy: punchy crunch
    crunch = render_sweep(260, 70, 0.12, "square", 0.45, 5.0)
    nz = render_sweep(400, 80, 0.09, "noise", 0.35, 6.0)
    save_wav("audio/sfx/sfx_hit_enemy.wav", mix([crunch, nz]))

    # Hit player: descending low thud
    thud = render_sweep(190, 55, 0.22, "saw", 0.5, 3.5)
    save_wav("audio/sfx/sfx_hit_player.wav", thud)

    # Coin pickup: classic bright 2-note chime
    coin = render_notes([("B5", 0.07), ("E6", 0.22)] if "E6" in NOTES else [("B5", 0.07), ("C6", 0.22)],
                        "square", 0.35, 0.003, 0.12)
    save_wav("audio/sfx/sfx_coin_pickup.wav", coin)

    # Potion heal: sparkling rising arpeggio
    heal = render_notes([("C5", 0.07), ("E5", 0.07), ("G5", 0.07), ("C6", 0.18)],
                        "triangle", 0.45, 0.005, 0.10)
    save_wav("audio/sfx/sfx_potion_heal.wav", heal)

    # Chest open: triumphant fanfare
    chest = render_notes([("G4", 0.09), ("B4", 0.09), ("D5", 0.09), ("G5", 0.28)],
                         "square", 0.32, 0.005, 0.14)
    save_wav("audio/sfx/sfx_chest_open.wav", chest)

    # Door open: heavy stone/wood slide
    door = mix([render_sweep(140, 95, 0.32, "noise", 0.28, 2.2),
                render_sweep(110, 75, 0.32, "triangle", 0.30, 2.0)])
    save_wav("audio/sfx/sfx_door_open.wav", door)

    # Footstep grass: soft tiny brush
    step = render_sweep(350, 120, 0.055, "noise", 0.18, 6.5)
    save_wav("audio/sfx/sfx_footstep_grass.wav", step)

    # UI select: crisp blip
    sel = render_notes([("A5", 0.045)], "pulse25", 0.25, 0.002, 0.02)
    save_wav("audio/sfx/sfx_ui_select.wav", sel)

    # UI confirm: two-tone positive ping
    conf = render_notes([("E5", 0.06), ("A5", 0.12)], "pulse25", 0.28, 0.003, 0.06)
    save_wav("audio/sfx/sfx_ui_confirm.wav", conf)

    # Enemy defeat: downward crumble
    defeat = mix([render_sweep(420, 65, 0.28, "saw", 0.32, 2.5),
                  render_sweep(280, 50, 0.28, "noise", 0.25, 3.0)])
    save_wav("audio/sfx/sfx_enemy_defeat.wav", defeat)

    # Level up: joyful RPG fanfare
    lvl = render_notes([
        ("C5", 0.09), ("E5", 0.09), ("G5", 0.09),
        ("REST", 0.04), ("E5", 0.08), ("G5", 0.08), ("C6", 0.36)
    ], "square", 0.32, 0.005, 0.16)
    save_wav("audio/sfx/sfx_level_up.wav", lvl)


# ---------------------------------------------------------------------------
# BGM (3 seamless chiptune RPG loops)
# ---------------------------------------------------------------------------
def build_bgm():
    # 1. Village loop (~12.8s at 150 BPM -> 8th note = 0.2s)
    beat = 0.2
    lead_v = [
        ("E5", 2), ("G5", 2), ("A5", 2), ("G5", 1), ("E5", 1),
        ("D5", 2), ("E5", 2), ("C5", 4),
        ("F5", 2), ("E5", 2), ("D5", 2), ("C5", 2),
        ("D5", 4), ("G4", 4),
        ("E5", 2), ("G5", 2), ("A5", 2), ("B5", 2),
        ("C6", 3), ("B5", 1), ("A5", 2), ("G5", 2),
        ("F5", 2), ("D5", 2), ("E5", 2), ("D5", 2),
        ("C5", 6), ("REST", 2),
    ]
    bass_v = [
        ("C3", 4), ("G3", 4), ("C3", 4), ("G3", 4),
        ("F3", 4), ("C3", 4), ("G3", 4), ("G3", 4),
        ("C3", 4), ("G3", 4), ("A3", 4), ("E3", 4),
        ("F3", 4), ("G3", 4), ("C3", 4), ("G3", 4),
    ]
    t1 = render_notes([(n, d * beat) for n, d in lead_v], "pulse25", 0.22, 0.008, 0.03)
    t2 = render_notes([(n, d * beat) for n, d in bass_v], "triangle", 0.28, 0.01, 0.04)
    save_wav("audio/bgm/bgm_village_loop.wav", mix([t1, t2]))

    # 2. Dungeon loop (~12.8s, moody A minor arpeggio)
    beat_d = 0.2
    arp_d = [
        ("A3", 1), ("C4", 1), ("E4", 1), ("C4", 1),
        ("A3", 1), ("C4", 1), ("E4", 1), ("A4", 1),
        ("F3", 1), ("A3", 1), ("C4", 1), ("A3", 1),
        ("G3", 1), ("B3", 1), ("D4", 1), ("B3", 1),
        ("E3", 1), ("G#3", 1), ("B3", 1), ("G#3", 1),
        ("A3", 1), ("C4", 1), ("E4", 1), ("B4", 1),
        ("F3", 1), ("A3", 1), ("D4", 1), ("A3", 1),
        ("E3", 1), ("G#3", 1), ("B3", 1), ("E4", 1),
    ] * 2
    bass_d = [
        ("A3", 8), ("F3", 4), ("G3", 4),
        ("E3", 4), ("A3", 4), ("D3", 4), ("E3", 4),
    ] * 2
    d1 = render_notes([(n, d * beat_d) for n, d in arp_d], "square", 0.14, 0.006, 0.04)
    d2 = render_notes([(n, d * beat_d) for n, d in bass_d], "triangle", 0.30, 0.02, 0.06)
    save_wav("audio/bgm/bgm_dungeon_loop.wav", mix([d1, d2]))

    # 3. Battle loop (~9.6s, fast 16th-drive)
    beat_b = 0.15
    lead_b = [
        ("E4", 1), ("E4", 1), ("G4", 2), ("A4", 2), ("G4", 1), ("E4", 1),
        ("F4", 1), ("F4", 1), ("A4", 2), ("B4", 2), ("A4", 2),
        ("C5", 2), ("B4", 2), ("A4", 2), ("G4", 2),
        ("E4", 4), ("B4", 2), ("G4", 2),
    ] * 2
    bass_b = [
        ("E3", 1), ("E3", 1), ("REST", 1), ("E3", 1), ("G3", 2), ("A3", 2),
        ("F3", 1), ("F3", 1), ("REST", 1), ("F3", 1), ("D3", 2), ("F3", 2),
        ("A3", 1), ("A3", 1), ("G3", 2), ("F3", 2), ("E3", 2),
        ("E3", 2), ("B3", 2), ("G3", 2), ("E3", 2),
    ] * 2
    b1 = render_notes([(n, d * beat_b) for n, d in lead_b], "square", 0.22, 0.004, 0.025)
    b2 = render_notes([(n, d * beat_b) for n, d in bass_b], "saw", 0.18, 0.004, 0.025)
    save_wav("audio/bgm/bgm_battle_loop.wav", mix([b1, b2]))


def main():
    build_sfx()
    build_bgm()
    print("Generated 12 SFX and 3 seamless BGM WAV files.")


if __name__ == "__main__":
    main()
