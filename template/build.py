"""Turn a reel folder into everything the page and the mix need.

    python template/build.py reels/01-buffett-bet [--out renders/01-buffett-bet] [--lib <toolkit>]

Reads reel.yaml and voice.mp3, lines the scenes and captions up with the voice,
writes scene.json, mix.wav and a copy of the page beside them. render.sh calls
this; it is not meant to be run on its own, though it is safe to.
"""

import argparse, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import yaml_lite, align, music

TYPES = ('hook', 'story', 'chart', 'quote', 'end')
COLOURS = ('forest', 'cream', 'sage', 'gold')
SIGNOFF = 'Invest slowly. Grow quietly.'
TAIL = 1.35         # seconds the end screen holds after the last word
CAP_OFF = ('quote', 'end')   # scenes whose own text is the spoken line: no captions over it


def die(msg): sys.exit('build: ' + msg)


def run(cmd, what):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode: die(f'{what} failed:\n{(p.stderr or p.stdout).strip()[-800:]}')
    return p.stdout


def wav_from_voice(src, out):
    run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-ac', '1', '-ar', '48000', out], f'reading {src}')
    return out


def check(reel, path):
    if not isinstance(reel, dict): die(f'{path}: the file should be a map of keys, starting with "id:"')
    for k in ('id', 'scenes'):
        if not reel.get(k): die(f'{path}: "{k}:" is missing')
    scenes = reel['scenes']
    if not isinstance(scenes, list): die(f'{path}: "scenes:" should be a list of "- type: ..." items')
    for n, s in enumerate(scenes, 1):
        if not isinstance(s, dict) or s.get('type') not in TYPES:
            die(f'{path}: scene {n} needs "type:" as one of {", ".join(TYPES)}')
        if not s.get('says'): die(f'{path}: scene {n} ({s["type"]}) needs "says:", the line the voice speaks in it')
        t = s['type']
        if t in ('hook', 'quote') and not s.get('text'): die(f'{path}: scene {n} ({t}) needs "text:"')
        if t == 'end' and not s.get('cta'): die(f'{path}: scene {n} (end) needs "cta:"')
        if t == 'chart':
            c = s.get('chart') or {}
            if c.get('kind') not in ('bars', 'lines'): die(f'{path}: scene {n} (chart) needs "kind: bars" or "kind: lines"')
            if not c.get('series'): die(f'{path}: scene {n} (chart) needs "series:"')
            for sr in c['series']:
                if sr.get('colour') and sr['colour'] not in COLOURS: die(f'{path}: colour "{sr["colour"]}" is not one of {", ".join(COLOURS)}')
                if c['kind'] == 'bars' and sr.get('value') is None: die(f'{path}: scene {n} (chart): every bar needs "value:"')
                if c['kind'] == 'lines' and not sr.get('points'): die(f'{path}: scene {n} (chart): every line needs "points:"')
        if t == 'story':
            v = s.get('visual') or {}
            if v and v.get('kind') not in ('dots', 'plain'): die(f'{path}: scene {n} (story): "visual.kind" should be dots or plain')
    if scenes[0]['type'] != 'hook': die(f'{path}: the first scene has to be the hook (the first frame is always the hook)')
    if scenes[-1]['type'] != 'end': die(f'{path}: the last scene has to be the end screen')
    if SIGNOFF.lower().rstrip('.') not in ' '.join(s['says'] for s in scenes).lower():
        die(f'{path}: the voice has to end with "{SIGNOFF}" (house rule)')


# —— captions ——

def cap_lines(words, times, lo, hi):
    """Group a scene's words into caption lines of a few words each, timed to the voice."""
    cues, cur = [], []
    for i in range(lo, hi):
        cur.append(i)
        w = words[i][0]
        txt = ' '.join(words[k][0] for k in cur)
        ends = w.endswith(('.', '?', '!', ':', ';'))
        longish = len(cur) >= 5 or len(txt) >= 26
        comma = w.endswith(',') and len(cur) >= 3
        if ends or longish or comma:
            cues.append(cur); cur = []
    if cur:
        if len(cur) == 1 and cues: cues[-1] += cur     # never leave one word on its own
        else: cues.append(cur)
    out = []
    for cue in cues:
        gold = gold_word(cue, words)
        out.append({'t0': round(max(0.0, times[cue[0]][0]), 3), 't1': round(times[cue[-1]][1], 3),
                    'words': [{'text': words[k][0], 'gold': k == gold} for k in cue]})
    for a, b in zip(out, out[1:]):                      # hold each line until the next one starts
        a['t1'] = round(min(b['t0'], a['t1'] + 0.45), 3)
    return out


def gold_word(cue, words):
    """The one word of the line that carries it: a number if there is one, else the longest real word."""
    best, best_score = None, 0
    for k in cue:
        w = words[k][0]
        bare = re.sub(r"[^A-Za-z0-9%$']", '', w)
        if not bare: continue
        score = 0
        if re.search(r'[0-9%$]', bare): score = 100 + len(bare)
        elif bare.lower().strip("'") not in align.STOP and len(bare) >= 4: score = len(bare)
        if score > best_score: best, best_score = k, score
    return best


def find_cue(phrase, words, times, lo, hi):
    """When in the voice a phrase is said; None when it isn't in this scene's words.
    Letters and digits only on both sides, so "twenty-six" and "twenty six" are the same phrase."""
    bare = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    want = bare(phrase)
    if not want: return None
    flat = [bare(words[i][0]) for i in range(lo, hi)]
    for i in range(len(flat)):
        acc = ''
        for j in range(i, len(flat)):
            acc += flat[j]
            if acc == want: return round(times[lo + j][1], 3)
            if not want.startswith(acc): break
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('reel'); ap.add_argument('--out'); ap.add_argument('--lib', default=os.environ.get('LEMO_LIB', ''))
    a = ap.parse_args()
    folder = os.path.abspath(a.reel.rstrip('/'))
    yml = os.path.join(folder, 'reel.yaml')
    if not os.path.exists(yml): die(f'no reel.yaml in {folder}')
    reel = yaml_lite.load(yml)
    check(reel, os.path.relpath(yml))
    scenes = reel['scenes']
    voice = os.path.join(folder, reel.get('voice') or 'voice.mp3')
    if not os.path.exists(voice): die(f'no voice track at {voice}')
    out = os.path.abspath(a.out or os.path.join('renders', reel['id']))
    work = os.path.join(out, 'work')
    os.makedirs(work, exist_ok=True)

    # 1. the voice, as a wav the tools can read
    wav = wav_from_voice(voice, os.path.join(work, 'voice.wav'))
    vdur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav], 'reading the voice length').strip())

    # 2. every word of the script, timed to the voice
    words, owner = [], []
    for i, s in enumerate(scenes):
        for tok in align.tokens(s['says']):
            words.append(tok); owner.append(i)
    heard, report = align.whisper_words(a.lib, wav, ' '.join(s['says'] for s in scenes), work)
    times, hit = align.match(words, heard, vdur)
    print(f'voice: {vdur:.2f}s, {len(words)} words, {hit * 100:.0f}% heard by the speech check')
    if hit < 0.7: print('! only a few words were recognised: check that voice.mp3 is the track for this script', file=sys.stderr)

    # 3. scene boundaries: a scene starts a breath before its first word
    starts = []
    for i in range(len(scenes)):
        first = owner.index(i)
        starts.append(0.0 if i == 0 else round(max(starts[-1] + 0.6, times[first][0] - 0.22), 3))
    dur = round(max(vdur, times[-1][1]) + TAIL, 2)
    ends = starts[1:] + [dur]

    # 4. the scenes, with everything the page draws resolved to a time
    page = []
    for i, s in enumerate(scenes):
        lo, hi = owner.index(i), len(owner) - owner[::-1].index(i)
        sc = {k: v for k, v in s.items() if k != 'says'}
        sc['start'], sc['end'] = starts[i], ends[i]
        span = ends[i] - starts[i]
        if s['type'] == 'chart':
            c = dict(s['chart']); c['series'] = [dict(x) for x in c['series']]
            n = len(c['series'])
            for k, sr in enumerate(c['series']):
                at = find_cue(sr['cue'], words, times, lo, hi) if sr.get('cue') else None
                if sr.get('cue') and at is None:
                    print(f'! scene {i + 1}: "{sr["cue"]}" is not in what the voice says there; timing that bar evenly', file=sys.stderr)
                sr['at'] = at if at is not None else round(starts[i] + span * (k + 1) / (n + 1), 3)
                sr.pop('cue', None)
            c['annotations'] = [dict(x) for x in (c.get('annotations') or [])]
            for an in c['annotations']:
                at = find_cue(an['cue'], words, times, lo, hi) if an.get('cue') else None
                if an.get('cue') and at is None:
                    print(f'! scene {i + 1}: "{an["cue"]}" is not in what the voice says there; showing the note halfway through', file=sys.stderr)
                an['at'] = at if at is not None else round(starts[i] + span * 0.6, 3)
                an.pop('cue', None)
            sc['chart'] = c
        if s['type'] == 'story' and (s.get('visual') or {}).get('kind') == 'dots':
            v = {k: (dict(x) if isinstance(x, dict) else x) for k, x in s['visual'].items()}
            for side in ('left', 'right'):
                g = v.get(side)
                if not isinstance(g, dict): continue
                at = find_cue(g['cue'], words, times, lo, hi) if g.get('cue') else None
                if g.get('cue') and at is None:
                    print(f'! scene {i + 1}: "{g["cue"]}" is not in what the voice says there; showing that group from the start', file=sys.stderr)
                g['at'] = at if at is not None else (round(starts[i] + 0.3, 3) if side == 'left' else round(starts[i] + span * 0.5, 3))
                g.pop('cue', None)
            sc['visual'] = v
        if s['type'] == 'end':
            sc['signoff'] = s.get('signoff') or SIGNOFF
            at = find_cue('invest slowly', words, times, lo, hi)
            sc['signoff_at'] = at if at is not None else round(ends[i] - 2.4, 3)
        page.append(sc)

    # 5. captions, except where the scene's own text is the spoken line
    caps = []
    for i, s in enumerate(scenes):
        want = s['type'] not in CAP_OFF if s.get('captions') is None else bool(s['captions'])
        if not want: continue
        lo, hi = owner.index(i), len(owner) - owner[::-1].index(i)
        caps += cap_lines(words, times, lo, hi)

    # 6. the page, its fonts and the logo in cream, next to the scene file
    for name in ('index.html', 'reel.js'):
        shutil.copyfile(os.path.join(HERE, 'page', name), os.path.join(out, name))
    if os.path.isdir(os.path.join(out, 'fonts')): shutil.rmtree(os.path.join(out, 'fonts'))
    shutil.copytree(os.path.join(HERE, 'fonts'), os.path.join(out, 'fonts'))
    mark = open(os.path.join(HERE, '..', 'assets', 'logo', 'mark.svg'), encoding='utf-8').read()
    for a_, b_ in (('#1F3A2E', '#F3EEE3'), ('#C9A043', '#D6B25E'), ('#8FAF8A', '#A9C3A0')):
        mark = mark.replace(a_, b_)
    open(os.path.join(out, 'mark.svg'), 'w', encoding='utf-8').write(mark)
    scene = {'id': reel['id'], 'dur': dur, 'fps': 30, 'scenes': page, 'captions': caps}
    json.dump(scene, open(os.path.join(out, 'scene.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

    # 7. the mix: voice first, music under it, the end-screen sound
    end_at = next(s['start'] for s in page if s['type'] == 'end')
    music.mix(wav, dur, end_at, os.path.join(out, 'mix.wav'))
    json.dump({'words': [[w, round(t[0], 3), round(t[1], 3)] for (w, _), t in zip(words, times)], 'report': report.strip()},
              open(os.path.join(work, 'alignment.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'built {os.path.relpath(out)}: {len(page)} scenes, {len(caps)} caption lines, {dur:.2f}s')
    for s in page: print(f"  {s['start']:6.2f}–{s['end']:6.2f}  {s['type']}")


if __name__ == '__main__':
    main()
