# One-time setup for your Mac

Do these once. After that, every reel is the 7-step routine in the README.

## 1. Install the tools

In Terminal:

```
brew install node ffmpeg python@3.12 git gh
```

(No Homebrew yet? Install it first from https://brew.sh.)

## 2. Install Claude Code

Install it with the command on Anthropic's Claude Code page, then run `claude` once and sign in.

## 3. Install the Lemo-Opuscar toolkit

```
claude plugin marketplace add lemomo-ai/lemo-opuscar
claude plugin install lemo-opuscar@lemolab
```

The first time it's used, it downloads its library into `~/lemo-opuscar`. To install its packages up front:

```
sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps
```

You don't need its voice or music add-ons: your voice comes from ElevenLabs.

## 4. Get this repo onto your Mac

```
gh auth login
gh repo clone vimalrijal/growquietly-reels ~/growquietly-reels
cd ~/growquietly-reels
claude
```

Claude Code reads `CLAUDE.md` and the growquietly script skill from this folder automatically.

## 5. ElevenLabs

- Pick one voice and save it. Use the same one for every reel.
- Download each voice track in the highest quality your plan allows.
- Save it as `voice.mp3` in that reel's folder.

## 6. Instagram

- @growquietly as a creator account.
- Settings › Media quality › turn on "Upload at highest quality".
- Profile picture from the design canvas.

## 7. Build the template (one session with Claude)

In Claude Code, in this folder:

> Build the growquietly reel template from STYLE.md, using the Lemo-Opuscar toolkit. Then render reels/01-buffett-bet as the test reel.

## Checklist

- [ ] Tools installed
- [ ] Claude Code signed in
- [ ] Lemo-Opuscar installed
- [ ] Repo cloned
- [ ] ElevenLabs voice saved
- [ ] Instagram settings done
- [ ] Template built and test reel approved
