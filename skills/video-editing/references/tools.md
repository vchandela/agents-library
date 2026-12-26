# Tools

Checked on 26 December 2026. Versions and prices change within weeks.

| Job | Default | Notes |
|---|---|---|
| Inspect, cut, mix, export | `ffmpeg`, `ffprobe` | Check filters first: `ffmpeg -filters`. A plain Homebrew build can lack `drawtext`, `subtitles` (libass) and `zscale` |
| Transcribe with word times | a Whisper model, for example `uv run --with faster-whisper --with 'av<17'` (without the pin it crashed here on 26 December 2026; if you cannot pin it, decode to 16 kHz mono yourself and pass the samples as an array) with `word_timestamps=True` and `vad_filter=True` | Keep the transcriber swappable |
| Transcribe speech under music | Filter the voice first: `ffmpeg -i in.mp4 -af "highpass=f=120,lowpass=f=7000,afftdn,dynaudnorm" -ac 1 -ar 16000 voice.wav`, then transcribe with no prompt | On one reel (26 December 2026) Whisper large-v3 invented the first 30 seconds as a "subscribe" line, and given a prompt it repeated the prompt. Filtering fixed it. The cut-off values are a starting point |
| Text when ffmpeg cannot draw it, without installing a renderer | Pillow draws each caption or card as a transparent PNG; `ffmpeg` overlays it by time | Enough for captions and simple cards |
| Captions and motion graphics | HyperFrames (HTML, Apache-2.0) or Remotion (React; free for up to 3 employees, then paid) | Use these when ffmpeg cannot draw text. In Remotion animate with `useCurrentFrame` and `interpolate`; CSS transitions do not render. Check fonts loaded |
| Reference transcripts | `yt-dlp` | Subtitles only, unless the user owns the video |
| Generated shots | the user's chosen video model | See `generate.md` |
| Editors with their own agent routes | Descript, Adobe, Canva | Check what each can export before planning on it |

Install nothing from a third party without reading it and asking the user. Cloud transcription, dubbing and generation send the footage or words to another company and often cost money: ask first.
