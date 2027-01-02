# Tools

Checked on 26 December 2026. Versions and prices change within weeks.

| Job | Default | Notes |
|---|---|---|
| Inspect, cut, mix, export | `ffmpeg`, `ffprobe` | Check filters first: `ffmpeg -filters`. A plain Homebrew build can lack `drawtext`, `subtitles` (libass) and `zscale` |
| Transcribe with word times | a Whisper model, for example `uv run --with faster-whisper --with 'av<17'` (without the pin it crashed here on 26 December 2026; if you cannot pin it, decode to 16 kHz mono yourself and pass the samples as an array) with `word_timestamps=True` and `vad_filter=True` | Keep the transcriber swappable. Large models on the CPU can take many minutes for a few short clips: use the GPU build or a turbo model, and never run two CPU jobs at once. Transcribe in windows of 15 s or less, plus one window across every join: one pass over a whole file silently dropped half the words, and another dropped a phrase at a join that was really there (2 January 2027) |
| Transcribe speech under music | Filter the voice first: `ffmpeg -i in.mp4 -af "highpass=f=120,lowpass=f=7000,afftdn,dynaudnorm" -ac 1 -ar 16000 voice.wav`, then transcribe with no prompt | On one reel (26 December 2026) Whisper large-v3 invented the first 30 seconds as a "subscribe" line, and given a prompt it repeated the prompt. Filtering fixed it. The cut-off values are a starting point |
| Text when ffmpeg cannot draw it, without installing a renderer | Pillow draws each caption or card as a transparent PNG; `ffmpeg` overlays it by time | Enough for captions and simple cards |
| Captions and motion graphics | HyperFrames (HTML, Apache-2.0) or Remotion (React; free for up to 3 employees, then paid) | Use these when ffmpeg cannot draw text. In Remotion animate with `useCurrentFrame` and `interpolate`; CSS transitions do not render. Check fonts loaded |
| Designed scenes without installing a renderer | One HTML page with a `seek(t)` function that sets every element from the time alone, photographed frame by frame by a headless browser (Playwright), then joined by `ffmpeg` | Worked on 26 December 2026: 1,366 frames at 1080x1920, five browsers at once, in under a minute on a 10-core Mac. No CSS transitions or timers, so any frame can be redrawn. Render about 20 stills first |
| Music and effects with no rights question | Make them in code (`numpy`: a low pulse, plucked notes, hits, whooshes), each effect on something visible; a tape rewind is a falling pitch sweep with a little noise | Plain, but original. The user can add a platform's own track when posting |
| Reference transcripts | `yt-dlp` | Subtitles only, unless the user owns the video |
| Generated shots | the user's chosen video model | See `generate.md` |
| Editors with their own agent routes | Descript, Adobe, Canva | Check what each can export before planning on it |

Install nothing from a third party without reading it and asking the user. Cloud transcription, dubbing and generation send the footage or words to another company and often cost money: ask first.
