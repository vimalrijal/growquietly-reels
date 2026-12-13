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

Then install its packages, including the `voice` tier (the template uses its
speech check to time the captions to your ElevenLabs track):

```
sh ~/.claude/plugins/marketplaces/lemolab/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice
```

That takes a few minutes the first time. You don't need the `music` add-on: the
template makes its own bed.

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

Once it's built, every reel is one command (see `template/README.md`):

```
sh template/render.sh reels/01-buffett-bet
```

## Checklist

- [ ] Tools installed
- [ ] Claude Code signed in
- [ ] Lemo-Opuscar installed
- [ ] Repo cloned
- [ ] ElevenLabs voice saved
- [ ] Instagram settings done
- [ ] Template built and test reel approved
