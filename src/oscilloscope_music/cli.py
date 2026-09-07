"""CLI: compose, render, and mux the oscilloscope song."""
import argparse
import wave
from pathlib import Path

import numpy as np

from .song import build_song, VOICES
from .render import render_frames, mux
from .synth import SR

MIX = {"pad": 0.55, "bass": 0.75, "mel": 0.85, "drum": 0.80}
FADE_IN = 0.8
FADE_OUT = 3.0


def write_wav(L, R, dur_s, path):
    n = int(dur_s * SR)
    mixL = sum(L[v][:n] * MIX[v] for v in VOICES)
    mixR = sum(R[v][:n] * MIX[v] for v in VOICES)
    mix = np.stack([mixL, mixR], axis=1)
    mix = np.tanh(2.0 * mix)
    mix /= max(1e-9, np.max(np.abs(mix))) * 1.02
    mix = np.clip(mix, -0.98, 0.98)
    fi = int(FADE_IN * SR)
    fo = int(FADE_OUT * SR)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


def main():
    ap = argparse.ArgumentParser(description="Compose + render an oscilloscope song")
    ap.add_argument("--out", default="out", help="output directory (default: out)")
    ap.add_argument("--no-render", action="store_true",
                    help="write only the WAV (no video frames or mux)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--width", type=int, default=960,
                    help="render width in px (default 960)")
    ap.add_argument("--height", type=int, default=540,
                    help="render height in px (default 540)")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    frames_dir = out / "frames"
    wav_path = out / "oscilloscope_song.wav"
    mp4_path = out / "oscilloscope_song.mp4"

    print("composing...")
    L, R, dur_s = build_song()
    write_wav(L, R, dur_s, wav_path)
    print(f"WAV {wav_path}  {dur_s:.1f}s")

    if not args.no_render:
        print("rendering...")
        render_frames(L, R, dur_s, frames_dir, fps=args.fps,
                      width=args.width, height=args.height)
        mp4, size = mux(frames_dir, wav_path, mp4_path, fps=args.fps)
        print(f"MP4 {mp4}  {size // 1024}KB")
    else:
        print("--no-render: skipped video")


if __name__ == "__main__":
    main()