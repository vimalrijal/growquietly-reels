"""Line the scenes and captions up with the voice track.

Whisper (the toolkit's core/tts/asr_check.py) gives a time for every word it
hears. Those times are matched onto the words of the script, so what appears on
screen is always the script's own wording, timed to the voice. Words Whisper
misses get a time interpolated between their neighbours.
"""

import json, os, re, shutil, subprocess, sys, difflib

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']

# words that never carry the meaning of a caption line, so never the gold word
STOP = set('''a an the and or but so then than that this these those of in on at to for from with without by as is are was were be been being am
it its it's he she they them their there here you your yours we our ours i me my mine not no nor if when while over under about into out up down
one just only also very much more most some any each every all both few own same too can could would should will shall may might must do does did
doing done have has had having what which who whom whose how why where after before again further once other another'''.split())


def say_numbers(w):
    """"126" → one hundred twenty six, so digits in Whisper's text match words in the script."""
    if not w.isdigit(): return [w]
    n = int(w)
    if n > 999: return [w]
    out = []
    if n >= 100: out += [ONES[n // 100], 'hundred']; n %= 100
    if n >= 20: out.append(TENS[n // 10]); n %= 10
    if n or not out: out.append(ONES[n])
    return out


def tokens(text):
    """Script text → [(word as written, [comparison words])], punctuation kept on the written word."""
    out = []
    for raw in text.split():
        bare = re.sub(r"[^A-Za-z0-9'%$.]", ' ', raw.replace('-', ' ')).lower()
        cmp = []
        for p in bare.split():
            p = p.strip('.').replace('%', ' percent').replace('$', ' dollars ')
            for q in p.split():
                cmp += say_numbers(q) if q.isdigit() else [q.replace("'", '')]
        cmp = [c for c in cmp if c and c != 'and']
        out.append((raw, cmp))
    return out


def whisper_words(lib, wav, text, work):
    """Run the toolkit's speech check; returns ([(word, t0, t1)], its report)."""
    os.makedirs(work, exist_ok=True)
    if os.path.abspath(wav) != os.path.abspath(os.path.join(work, 'voice.wav')):
        shutil.copyfile(wav, os.path.join(work, 'voice.wav'))
    lines = os.path.join(work, 'lines.json')
    json.dump([{'id': 'voice', 'text': text}], open(lines, 'w', encoding='utf-8'))
    p = subprocess.run([os.path.join(lib, '.venv/bin/python'), os.path.join(lib, 'core/tts/asr_check.py'),
                        lines, work, '--lang', 'en'], capture_output=True, text=True)
    wf = os.path.join(work, 'words.json')
    if not os.path.exists(wf):
        sys.exit('align: the speech check wrote no words.json\n' + p.stdout + p.stderr)
    got = json.load(open(wf, encoding='utf-8'))['voice']
    return [(w, float(a), float(b)) for w, a, b in got], (p.stdout or '') + (p.stderr or '')


def norm_heard(w):
    bare = re.sub(r"[^A-Za-z0-9']", ' ', w.replace('-', ' ').replace('%', ' percent')).lower()
    out = []
    for p in bare.split():
        out += say_numbers(p) if p.isdigit() else [p.replace("'", '')]
    return [w for w in out if w != 'and'] or []


def match(script, heard, dur):
    """Give every script word a (t0, t1). Matched words take Whisper's times; the rest are
    spread between their matched neighbours by how long they are to say."""
    # flatten both sides to comparison words, remembering which script word each came from
    s_flat, s_owner = [], []
    for i, (_, cmp) in enumerate(script):
        for c in cmp: s_flat.append(c); s_owner.append(i)
    h_flat, h_time = [], []
    for w, a, b in heard:
        ns = norm_heard(w)
        for k, c in enumerate(ns):
            h_flat.append(c)
            lo = a + (b - a) * k / len(ns); hi = a + (b - a) * (k + 1) / len(ns)
            h_time.append((lo, hi))

    times = [None] * len(script)
    sm = difflib.SequenceMatcher(None, s_flat, h_flat, autojunk=False)
    hits = 0
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            w = s_owner[i + k]; t = h_time[j + k]; hits += 1
            if times[w] is None: times[w] = [t[0], t[1]]
            else: times[w] = [min(times[w][0], t[0]), max(times[w][1], t[1])]

    # anchors must move forward in time; drop any that don't
    last = -1
    for i, t in enumerate(times):
        if t is None: continue
        if t[0] < last: times[i] = None
        else: last = t[0]

    anchored = [i for i, t in enumerate(times) if t is not None]
    if not anchored: sys.exit('align: the voice track and the script share no words. Is voice.mp3 the right file?')
    cost = lambda i: max(2, len(re.sub(r'[^A-Za-z0-9]', '', script[i][0])))
    # before the first and after the last anchor, and between anchors: share the gap by word length
    def fill(a, b, t0, t1):
        span = sum(cost(i) for i in range(a, b)) or 1
        acc = 0.0
        for i in range(a, b):
            w = cost(i) / span
            times[i] = [t0 + (t1 - t0) * acc, t0 + (t1 - t0) * (acc + w)]
            acc += w
    fill(0, anchored[0], max(0.0, times[anchored[0]][0] - 0.28 * anchored[0]), times[anchored[0]][0])
    for a, b in zip(anchored, anchored[1:]):
        if b > a + 1: fill(a + 1, b, times[a][1], times[b][0])
    fill(anchored[-1] + 1, len(script), times[anchored[-1]][1], min(dur, times[anchored[-1]][1] + 0.3 * (len(script) - anchored[-1])))
    return times, hits / max(1, len(s_flat))
