"""A small YAML reader for reel.yaml files.

Only what a reel file needs: nested maps by indentation, lists of maps and of
scalars, inline lists ([1, 2, 3]), quoted and plain strings, numbers, true/false
and comments. Anything else raises ValueError with the line number, so a typo in
a reel file is a clear message rather than a strange render.
"""

import re

_NUM = re.compile(r'[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?$')


def _scalar(s, ln):
    s = s.strip()
    if s in ('', '~', 'null'): return None
    if s[0] in '"\'':
        if len(s) < 2 or s[-1] != s[0]: raise ValueError(f'line {ln}: unclosed quote: {s}')
        body = s[1:-1]
        return body.replace('\\"', '"').replace("\\'", "'") if s[0] == '"' else body
    if s[0] == '[':
        if s[-1] != ']': raise ValueError(f'line {ln}: unclosed "[": {s}')
        inner = s[1:-1].strip()
        return [] if not inner else [_scalar(p, ln) for p in _split_flow(inner, ln)]
    if s in ('true', 'yes', 'on'): return True
    if s in ('false', 'no', 'off'): return False
    if _NUM.match(s): return float(s) if any(c in s for c in '.eE') else int(s)
    return s


def _split_flow(s, ln):
    """Split "a, b, 'c, d'" on commas outside quotes."""
    out, cur, q = [], '', ''
    for c in s:
        if q: cur += c; q = '' if c == q else q
        elif c in '"\'': cur += c; q = c
        elif c == ',': out.append(cur); cur = ''
        else: cur += c
    if q: raise ValueError(f'line {ln}: unclosed quote in [...]')
    out.append(cur)
    return [p for p in (x.strip() for x in out) if p != '']


def _strip_comment(line, ln):
    """Drop a trailing # comment that is outside quotes."""
    q = ''
    for i, c in enumerate(line):
        if q: q = '' if c == q else q
        elif c in '"\'': q = c
        elif c == '#' and (i == 0 or line[i - 1] in ' \t'): return line[:i]
    return line


def loads(text):
    # (indent, is_list_item, key, value_text, line_no) for every meaningful line
    rows = []
    for ln, raw in enumerate(text.splitlines(), 1):
        line = _strip_comment(raw.rstrip(), ln)
        if not line.strip(): continue
        if '\t' in line[:len(line) - len(line.lstrip())]: raise ValueError(f'line {ln}: tab used for indentation; use spaces')
        indent = len(line) - len(line.lstrip())
        body = line.strip()
        item = body.startswith('- ') or body == '-'
        if item:
            body = body[2:].strip()
            indent += 2
        key, val = None, body
        m = re.match(r'([A-Za-z_][\w .-]*)\s*:(?:\s+(.*))?$', body)
        if m and not body.startswith(('"', "'", '[')):
            key, val = m.group(1).strip(), (m.group(2) or '')
        rows.append((indent, item, key, val, ln))

    def block(i, indent):
        """Parse the rows at this indentation; returns (value, next row index)."""
        if rows[i][1]:                                    # a list
            out = []
            while i < len(rows) and rows[i][0] == indent and rows[i][1]:
                ind, _, key, val, ln = rows[i]
                if key is None:                           # - scalar
                    out.append(_scalar(val, ln)); i += 1
                else:                                     # - key: ... (a map, starting on this line)
                    rows[i] = (ind, False, key, val, ln)
                    m, i = block(i, indent)
                    out.append(m)
            return out, i
        out = {}                                          # a map
        while i < len(rows) and rows[i][0] == indent and not rows[i][1]:
            ind, _, key, val, ln = rows[i]
            if key is None: raise ValueError(f'line {ln}: expected "key: value", got: {val}')
            if val.strip():
                out[key] = _scalar(val, ln); i += 1
            else:                                          # value is the indented block below
                if i + 1 < len(rows) and rows[i + 1][0] > ind:
                    out[key], i = block(i + 1, rows[i + 1][0])
                else:
                    out[key] = None; i += 1
        return out, i

    if not rows: return {}
    value, i = block(0, rows[0][0])
    if i < len(rows): raise ValueError(f'line {rows[i][4]}: unexpected indentation')
    return value


def load(path):
    with open(path, encoding='utf-8') as f:
        return loads(f.read())
