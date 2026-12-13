# growquietly house style

The rulebook every reel follows, so the channel looks and sounds the same every time. The template is built from this file.

## Feel

Calm, patient, honest. Investing that feels like gardening, not gambling. No hype, no rockets, no money raining down, no red-and-green panic charts.

## Look

**Colours**

| Name | Hex | Use |
|---|---|---|
| Forest | #1F3A2E | Main background, headings, logo |
| Cream | #F3EEE3 | Text on forest, light scenes |
| Sage | #A9C3A0 | Shapes, charts, secondary highlights |
| Gold | #D6B25E | Only the one number or word that matters in a scene |

**Fonts** (free on Google Fonts)

- Fraunces: headlines, big numbers, quotes. Semi-bold for headlines, italic for quotes.
- Inter: captions, labels, small text.

**Logo**

- The seedling mark (`assets/logo/`) appears small on the end screen with the name.
- Never as an intro. The first frame is always the hook.

## Format

- Vertical 1080×1920, 30 fps, under 50 seconds.
- Safe zones: keep text out of roughly the top 250 px, the bottom 400 px and the right 120 px, where Instagram puts its buttons and caption.
- The grid shows reels cropped to 3:4, so the hook text sits in the upper two-thirds of the frame.

## Motion

- Slow fades and gentle slides. Ease in and out. No shake, no whip pans, no flashy zooms.
- Charts draw themselves in time with the voice: the number lands on screen as it's spoken.
- One idea on screen at a time. Something changes every 2 to 4 seconds so the eye stays awake.

## Captions

- Burned in, Inter, large, a few words at a time, centred in the safe zone.
- The key word of each line in gold.
- Generated from the voice track so they always match what's said.
- On-screen headline text (3 to 5 words) is separate from captions and restates the beat.

## Sound

**Voice**
- The ElevenLabs voice comes first and stays clear. Nothing plays over a key word or number.

**Music**
- Soft background music underneath, dipping whenever the voice speaks.

**Sound effects**
Made in code with Lemo-Opuscar's sound-effects tool, so they're original and safe from copyright claims. The same set in every reel, so they become part of the brand.

| Moment | Sound | Feel |
|---|---|---|
| Hook text lands (first frame) | Soft low thump | Felt more than heard |
| Scene change | Gentle whoosh | Short and quiet |
| On-screen label appears | Soft click or pop | Light |
| Chart drawing | Quiet rising whoosh under the draw | Builds a little anticipation |
| Key number lands in gold | Soft ding | The one "reward" sound |
| Just before the takeaway | Half a second of near-silence, music dips | Makes the line land |
| End screen | growquietly signature: soft thump plus a warm ding | Identical every reel |

Rules:
- Effects sit well below the voice and never land on a key word.
- At most one effect every 2 to 3 seconds. Fewer is better.
- No cartoon sounds, cash registers, coin drops, explosions or hype risers.
- Every effect lines up exactly with the frame it belongs to.

**Loudness**
- Final mix around -14 LUFS with a true-peak limit (Lemo-Opuscar's final step does this).

## Structure

| Beat | Time | Scene type |
|---|---|---|
| Hook | 0 to 3 s | Hook card |
| Story | 3 to 15 s | Story |
| Explanation | 15 to 40 s | Chart or story |
| Takeaway | 40 to 47 s | Quote |
| CTA | 47 to 50 s | End screen |

## Scene types the template provides

1. **Hook card:** big Fraunces headline on forest, appears on frame one.
2. **Story:** simple flat shapes or icons in the palette, with a short label.
3. **Chart:** a bar, line or compound-growth chart that draws in time with the voice, with the key value in gold.
4. **Quote:** one line in Fraunces italic, centred, lots of space.
5. **End screen:** the logo with the name, the CTA line, then "Invest slowly. Grow quietly."
