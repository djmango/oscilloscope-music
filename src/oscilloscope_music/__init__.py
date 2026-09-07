"""oscilloscope-music: genuine oscilloscope music.

The rule of the genre (made famous by Jerobeam Fenderson): the STEREO AUDIO
IS THE DRAWING. Left channel drives the scope's X input, right channel
drives Y. Integer frequency ratios close the traces into shapes, so a closed
curve you hear is the exact closed curve you see.

This package composes a full song - melody, chords, bass, drums, arrangement -
from scratch with numpy, then renders it with phosphor persistence via
Pillow and muxes with ffmpeg.

Libraries used: numpy (synthesis), Pillow (phosphor render), ffmpeg (mux).
"""

__version__ = "0.1.0"