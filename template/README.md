# Reel template

One command turns a reel folder into an MP4:

```
sh template/render.sh reels/01-buffett-bet                    # → finished/01-buffett-bet.mp4
sh template/render.sh reels/01-buffett-bet --stills           # review stills, no video
sh template/render.sh reels/01-buffett-bet --stills --safe    # the same, with the safe-zone guides drawn
```

It needs `reel.yaml` and `voice.mp3` in that folder, and the Lemo-Opuscar toolkit
installed (SETUP.md step 3, with the `voice` tier: the caption timing uses its
speech check). Everything it builds goes in `renders/<id>/`, which git ignores;
only the MP4 lands in `finished/`.

Options: `--out <file.mp4>`, `--workers <n>` (default 4), `--safe`.

## What it does

1. Reads `reel.yaml`.
2. Listens to `voice.mp3` with the toolkit's speech check and gives every word of
   the script a time, so scenes, captions and numbers land with the voice.
3. Writes `renders/<id>/scene.json` (the whole reel, resolved to seconds) and
   `mix.wav` (voice, music under it, the end-screen note).
4. Renders 1080×1920 at 30 fps, checks that every piece of text is on screen long
   enough to read, then masters to H.264 / AAC 48 kHz at about −14 LUFS.

Each reel is only a new `reel.yaml`. Change the template itself only to change how
every reel looks.

## reel.yaml

```yaml
id: 03-fifty-a-week          # the folder name, and the MP4's name
voice: voice.mp3
scenes:                      # the first has to be a hook, the last an end screen
  - type: hook
    text: "..."              # 3 to 6 words, big
    highlight: "..."         # the part of it in gold (optional)
    says: "..."              # the line the voice speaks in this scene
```

`says` is how a scene finds its place in the voice track: paste the sentences of
`script.md` that belong to that scene. Every `cue` below is a few words from the
`says` line; whatever it marks appears as those words are spoken.

| Scene | Keys |
|---|---|
| `hook` | `text`, `highlight` |
| `story` | `text` and `highlight` (optional headline), `visual` |
| `chart` | `chart`, and `label` (a line above it, optional) |
| `quote` | `text`, `attribution` (optional) |
| `end` | `cta`, `signoff` (defaults to "Invest slowly. Grow quietly.") |

Any scene also takes `tone: light` (cream background, forest text) and
`captions: true` / `captions: false` (captions are on everywhere except the quote
and end screens, whose own text is the spoken line).

**story visuals**

```yaml
    visual:
      kind: dots             # or: plain (the headline on its own)
      left:  { count: 200, colour: sage, label: "200+ hedge funds" }
      right: { count: 1, colour: gold, label: "1 index fund", cue: "index fund" }
```

**charts**

```yaml
    chart:
      kind: bars             # bars that grow, or: lines
      series:
        - label: "Index fund"
          value: 125.8       # bars: how tall
          display: "126%"    # the number on screen; it has to match script.md
          colour: gold       # gold is the one that matters, sage the rest
          cue: "twenty-six percent"
      annotations:           # short notes above the chart, each replacing the last
        - text: "Fees: about 2.5% a year"
          cue: "fees"
```

`kind: lines` takes `points: [ ... ]` per series instead of `value`, plus
`x_labels: ["2008", "2017"]` for the two ends. Every point is a number you put
there: the template draws what the script says, it never invents data.

Colours are the four in STYLE.md: `forest`, `cream`, `sage`, `gold`.

## When something needs changing

Change `reel.yaml` first: the wording, a `cue`, a `colour`, how long a scene runs
(move the `says` lines between scenes). The files here — `render.sh`, `build.py`,
`align.py`, `music.py`, `page/` — set the house style for every reel, so only
change them when the look of the whole channel should change.

The fonts in `fonts/` are Fraunces and Inter (SIL Open Font License, licences
beside them).
