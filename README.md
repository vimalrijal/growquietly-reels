# growquietly reels

Private workspace for the growquietly Instagram reels: calm, patient investing for everyday Australians.

Every reel is made from three small files and one shared template. The template is built once. After that, each reel is a script, a voice file and a scene file.

## How a reel gets made

| Step | Where | Who | Result |
|---|---|---|---|
| 1. Pick the topic | Content tracker | You | Topic and your angle |
| 2. Write the script | Claude Project "growquietly" (Sonnet) | You and Claude | `script.md` |
| 3. Make the voice | ElevenLabs | You | `voice.mp3` |
| 4. Build the reel | Claude Code in this folder (Sonnet) | Claude and your Mac | `reel.yaml` and the MP4 |
| 5. Check it | Your phone | You | Final MP4 |
| 6. Post it | Instagram | You | Live reel |
| 7. Learn from it | Instagram Insights, 2 days later | You | Notes for the next reel |

To build a reel, open Terminal in this folder, run `claude`, and say:

> Make reel 03 from script.md and voice.mp3

## Folders

```
growquietly-reels/
├─ CLAUDE.md          instructions Claude Code follows in this repo
├─ STYLE.md           the growquietly house style (look, motion, captions, sound)
├─ SETUP.md           one-time setup for your Mac
├─ .claude/skills/    the growquietly script-writing skill
├─ assets/logo/       logo files
├─ template/          the reel template, built once (don't touch)
├─ reels/
│  └─ 01-buffett-bet/
│     ├─ script.md    from step 2
│     ├─ voice.mp3    from step 3
│     └─ reel.yaml    from step 4
└─ finished/          rendered MP4s (kept on your Mac, not uploaded to GitHub)
```

## Links

- Content tracker: https://claude.ai/artifact/VF86SU9kSuoXDeBjAN3ZH1
- Brand, logo and workflow guide: https://claude.ai/artifact/PSNYDFdBK9smNRuCCttpRP

## Golden rules

- Lock the words before you generate the voice.
- Every number needs a source.
- General information only. No stock tips, no promised returns.
- One idea per reel, under 50 seconds.
- Always end with "Invest slowly. Grow quietly."
