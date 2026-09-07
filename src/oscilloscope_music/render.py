"""Phosphor-persistence scope renderer + ffmpeg mux."""
import os
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from .song import VOICES

W, H = 960, 540
FPS = 30

# per-voice persistence decay, brightness gain, and color
DECAY = dict(pad=0.87, bass=0.88, mel=0.85, drum=0.78)
GAIN = dict(pad=135, bass=85, mel=150, drum=180)
COLOR = dict(pad=(0.20, 0.95, 0.30), bass=(0.25, 0.75, 1.0),
             mel=(1.0, 0.62, 0.08), drum=(1.0, 1.0, 1.0))


def _coords(L, R, w, h):
    coords = {}
    for v in VOICES:
        x = (L[v] * 0.42 + 0.5) * w
        y = (R[v] * 0.42 + 0.5) * h
        coords[v] = (np.clip(x, 0, w - 1).astype(int),
                     np.clip(y, 0, h - 1).astype(int))
    return coords


def render_frames(L, R, dur_s, out_dir, t0=0.0, t1=None, fps=FPS,
                  width=W, height=H):
    """Render phosphor frames to out_dir/fNNNNN.png. Returns frame count."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    SR = 44100
    t1 = dur_s if t1 is None else min(t1, dur_s)
    f0, f1 = int(t0 * fps), int(t1 * fps)
    coords = _coords(L, R, width, height)
    bufs = {v: np.zeros((height, width), dtype=np.float32) for v in VOICES}

    for fi in range(f0, f1):
        i0 = int(fi / fps * SR)
        n = int(SR / fps * 0.92)
        img = np.zeros((height, width, 3), dtype=np.float32)
        for v in VOICES:
            b = bufs[v]
            b *= DECAY[v]
            px, py = coords[v]
            p = px[i0:i0 + n]
            q = py[i0:i0 + n]
            np.add.at(b, (q[:-2], p[:-2]), 0.5)
            if len(q) >= 6:
                np.add.at(b, (q[-4:], p[-4:]), 2.2)
            g = GAIN[v]
            c = COLOR[v]
            img[..., 0] += b * g * c[0]
            img[..., 1] += b * g * c[1]
            img[..., 2] += b * g * c[2]
        # faint scope grid
        img[::45, :, 1] += 5
        img[:, ::45, 1] += 5
        out = np.clip(img, 0, 255).astype(np.uint8)
        Image.fromarray(out).save(out_dir / f"f{fi:05d}.png")
        if fi % 300 == 0:
            print(f"  frame {fi}/{f1}")
    return f1 - f0


def mux(out_dir, wav_path, mp4_path, first_frame=0, frame_count=None, fps=FPS):
    out_dir = Path(out_dir)
    mp4_path = Path(mp4_path)
    total = frame_count or len(list(out_dir.glob("f*.png")))
    subprocess.run(
        ["ffmpeg", "-y",
         "-start_number", str(first_frame),
         "-framerate", str(fps),
         "-i", str(out_dir / "f%05d.png"),
         "-i", str(wav_path),
         "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", str(mp4_path)],
        capture_output=True)
    return mp4_path, os.path.getsize(mp4_path)