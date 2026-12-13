# Instructions for Claude Code in this repo

This repo makes growquietly Instagram reels: 50-second vertical videos that teach calm, patient investing to everyday Australians. Vimal owns it. Keep replies short and plain.

## Where things live

- `STYLE.md`: the house style. Every reel follows it. Read it before building or changing anything visual or audio.
- `.claude/skills/growquietly-reel-scripts/`: the script-writing skill. Use it for any script, hook or caption.
- `template/`: the reel template. Built once. Change it only when Vimal asks to change the template itself.
- `reels/NN-slug/`: one folder per reel, holding `script.md`, `voice.mp3` and `reel.yaml`.
- `finished/NN-slug.mp4`: rendered reels. Ignored by git.
- `assets/logo/`: logo files.

## The render engine

The template runs on the Lemo-Opuscar toolkit (https://github.com/lemomo-ai/lemo-opuscar), installed on this Mac as a Claude Code plugin. Its library lives in `~/lemo-opuscar`. Use its core tools (frame rendering, caption alignment, audio mix, mux). Never edit files inside the library. Don't re-read its long guides (DIRECTOR.md, TECHNIQUE.md) for every reel: the template already encodes what's needed.

## Making a reel ("Make reel NN from script.md and voice.mp3")

1. Read `reels/NN-slug/script.md`. Check `voice.mp3` exists and get its length.
2. Write `reels/NN-slug/reel.yaml` from the script's scene plan, in the format of `reels/01-buffett-bet/reel.yaml`. Use only scene types the template has.
3. Render with the template's render command into `finished/NN-slug.mp4`.
4. Check the result before reporting: pull stills at the hook (0.5 s), the middle and the end screen, and confirm captions match the voice, text stays inside the safe zones, and the length is under 50 seconds.
5. Report in two or three lines: the file, its length, anything that needs Vimal's eye.
6. Commit `script.md`, `voice.mp3` and `reel.yaml` with a message like `Reel 03: fifty dollars a week`. Never commit MP4s.

If Vimal asks for a fix ("make the chart slower", "the hook text is too long"), change `reel.yaml` first. Touch the template only if the fix can't be done in the scene file.

## Export settings

1080×1920, 30 fps, H.264 at high quality, AAC audio at 48 kHz, loudness around -14 LUFS. Voice always clear above the music.

## Rules that never change

- General information only. No buy, sell or hold advice on any specific stock, ETF or fund. No promised returns.
- Every number on screen must match `script.md`, and every number in `script.md` has a source listed.
- Logo only at the end screen, never as an intro.
- Every reel ends with "Invest slowly. Grow quietly."

## Saving tokens

Use the template, not new code, for every reel. Most reels should only need a new `reel.yaml`. Don't rebuild scenes that already exist.
