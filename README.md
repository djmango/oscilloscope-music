# oscilloscope-music

Genuine oscilloscope music, composed from scratch and rendered with code.

The rule of the genre (made famous by [Jerobeam Fenderson](https://www.youtube.com/@jerobeamfenderson)): **the stereo audio IS the drawing.** The left channel drives the scope's X input, the right channel drives Y. Integer frequency ratios close the traces into shapes, so every closed curve you *hear* is the exact closed curve you *see*.

This project composes a full song — melody, chords, bass, drums, arrangement — with numpy, then renders it with true phosphor persistence (Pillow) and muxes video + audio with ffmpeg. The signature move: every scale degree gets its own Lissajous glyph, so the melody reads as a sentence of distinct shapes.

## Demo

The shipped demo is `media/oscilloscope_song.mp4` (A minor, 100 BPM, ~1:46). Hosted on [skg.gg](https://skg.gg/pages/oscilloscope-music/).

## Run

Requires [uv](https://docs.astral.sh/uv/) and ffmpeg on PATH.

```bash
uv sync          # create the venv + install numpy, pillow
uv run oscilloscope-music --out out
# -> out/oscilloscope_song.wav + out/oscilloscope_song.mp4 + out/frames/
```

Everything is seeded and deterministic: the same command reproduces the same song and the same video.

## Layout

- `src/oscilloscope_music/synth.py` — synthesis primitives: Lissajous glyphs, envelopes, drum voices (kick = phase-quadrature shrinking circle, snare = independent-noise blob)
- `src/oscilloscope_music/song.py` — composition: glyph alphabet per scale degree, chord progression, melodies, arrangement
- `src/oscilloscope_music/render.py` — phosphor-persistence scope renderer (per-voice color + decay) and ffmpeg mux
- `src/oscilloscope_music/cli.py` — CLI entry point

Voices are placed in different screen regions via DC offsets and colorized per voice: pads upper-left (green), bass lower-right (blue), melody center (amber), drums center (white).

## Credits & inspiration

- **[Jerobeam Fenderson](https://www.youtube.com/@jerobeamfenderson)** — inventor of the genre. His "Oscilloscope Music" videos are the reference for every shape here. The glyph-per-scale-degree idea is his signature.
- **[Hansi3D](https://www.youtube.com/@hansi3d)** — Fenderson's collaborator on the classic oscilloscope music videos.
- **[soemdsp-sandbox](https://github.com/soundemote/soemdsp-sandbox)** — Jerobeam's motion/oscillator patch project, source of the "Plans", "Kepler", "Mushroom" etc. shapes.
- **[jerobeam-modules](https://github.com/elanhickler/jerobeam-modules)** — direct C++/WASM ports of Fenderson's patches.
- **[OSCAR](https://github.com/azzeloof/oscar-language)** — Python live-coding language specifically for X/Y scope visuals.
- **[Pippi](https://github.com/luvsound/pippi)** — Python computer-music library with `Osc2d`/`Pulsar2d` 2D wavetable oscillators.
- Libraries: [numpy](https://numpy.org/), [Pillow](https://python-pillow.org/), [ffmpeg](https://ffmpeg.org/).

All composition in this repo is original (melody, harmony, arrangement, synthesis), written by hand in the spirit of the genre.

## License

MIT