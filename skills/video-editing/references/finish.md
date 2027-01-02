# Finishing: sound, colour, export, publishing

Checked on 26 December 2026.

## Sound

- Pick the feeling of each scene first. Build in this order: room or place sound, speech with room tone in the gaps, spot effects, music last. The edit must still work with the music muted (practice).
- Clean the voice first, mix, then set loudness once on the finished mix.
- Social video: -14 LUFS with peaks at or below -1 dBTP. This is common practice; no platform document states it. Speech-only podcasts: -18 (AES TD1008).
- `loudnorm` aims at -24 unless told, so always set `I`, `TP` and `LRA`; run it twice (measure, then apply the measured values) and set `-ar 48000`. It switches to dynamic mode on its own when the target cannot be reached by level alone; read `normalization_type`, and then compare the loud and quiet parts. Put a mono voice in both channels.
- Music sits about 12 to 15 dB under speech (`sidechaincompress`), and fades out before the end card. A fixed duck to a gain of about 0.22 under speech (about 13 dB down) also worked (2 January 2027).
- Give each transition a short dip in the music, so its effect cuts through (practice, 2 January 2027).
- Measure each section's level with `-ss` and `-t` before `-i`: `ffmpeg -ss 12 -t 3 -i mix.wav -af volumedetect -f null -`. Placed after `-i`, they trim only the output: the filter still hears everything from 0 s, so the figure is wrong (checked 3 January 2027: -17.0 dB after `-i` against -16.5 dB before it, for the same 3 s).
- Change or thin the music when the script's point changes; a short silence can set up the key line (practice).
- Use effects from a library the user has chosen and has the right to use.
- Few effects, each tied to something visible; start the file early by its attack so the hit lands on the frame. Measure each effect against the voice beside it. Effects made in code first sat 10 to 19 dB under the voice and went unheard; about 9 dB more fixed it (2 January 2027).
- Clean lightly (`highpass`, `afftdn`, `deesser`) and compare with the original. If noise remains, say so.

## Colour

- Default is no grade. Order when needed: exposure, white balance, contrast, saturation, then any look at about half strength. Check skin on a still, and match shots on something visible in both (practice).
- Camera log footage needs converting to BT.709 first; ordinary footage does not.
- Phone HDR exported as normal video needs tone mapping, or it looks washed out. Check `color_transfer` with `ffprobe` (`smpte2084` or `arib-std-b67` means HDR); the `zscale` filter may be missing.
- Deliver BT.709, 4:2:0.

## Export

- MP4, H.264, `yuv420p`, AAC at 48 kHz, `-movflags +faststart`, the source frame rate. YouTube asks about 8 Mbps for 1080p (12 at 48 to 60 fps).
- Vertical: 1080x1920. Render each shape from the sources; never re-encode a re-encode.
- Never post a copy carrying another app's watermark, and make each platform's copy its own.
- YouTube only: thumbnail 3840x2160 (Shorts 2160x3840), up to 3 title and thumbnail pairs, and chapters (first at 00:00, at least 3, each 10 seconds or more).
- Reels and TikTok: a 1080x1920 cover with its words near the middle, inside the safe area (`craft.md`, Frame).
- The cover is its own design, made before upload and set in the upload's cover step. Never let the first frame stand in. A text-only opening card made a weak cover: the profile grid crops each reel to a centred 3:4 box (y 240 to 1680 of 1920), which cut its top line, and it was the only tile with no face. Put the speaker's face and a three-to-five-word hook inside that box, match the grid's other tiles, and check it with the box drawn on a small copy (practice, 28 December 2026).
- Pick the cover's face from a contact sheet, never one seek: pull face crops every half second, then every tenth of a second around the best, and take a frame with open eyes, a closed or smiling mouth and a straight gaze. A single seek gave a mid-word frame with half-shut eyes, and the user called it "such a bad face". Zoom until the face fills the middle of the grid tile, then look at it at tile size (about 180 px wide) before sending (practice, 28 December 2026). When the user points at a moment, match that exact frame and use it; swapping in a nearby frame the editor liked better was rejected again.
- Browser upload tools may take only files under 10 MB, from a folder the session can read. Make a separate upload copy with a two-pass encode (about 1 Mbps video, 96 kbps audio held a 63-second vertical video at 9 MB with sharp text), and check a still of its smallest text before uploading (practice, 27 December 2026).
- Chat apps often refuse files over about 30 MB. To send a render for review, make a share copy at `-crf 22` and keep the master for upload (2 January 2027: a 37 MB master became 19 MB).
- No music the user has the right to use means no music; say so.
- An end card holds one action, long enough to read, on a solid background.

## Publishing rules to tell the user

- **AI:** YouTube, TikTok and Meta require a label on realistic generated or altered scenes. Captions, voice cleanup, colour and AI-written scripts or titles need none on YouTube.
- **Paid posts:** say "Ad" or "#Advertisement" plainly at the start; a platform's partnership label alone may not be enough, and the brand is liable with the creator.
- **Rights:** use music, footage and faces the user has the right to use.
- **Scale:** many near-identical scripted videos risk being treated as mass-produced.
