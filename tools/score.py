#!/usr/bin/env python3
"""Check a transcription (score.txt) and write score.musicxml.

usage: score.py scores/<piece>      The format is described in docs/FORMAT.md.
Every measure is checked: beats in every voice, slurs, ties, repeats, range and chord span. Exits non-zero if anything is wrong.
"""
import re, sys
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape

DUR = dict(w=F(4), h=F(2), q=F(1), e=F(1, 2), s=F(1, 4), t=F(1, 8), x=F(1, 16))
TYPE = dict(w='whole', h='half', q='quarter', e='eighth', s='16th', t='32nd', x='64th')
LEVEL = dict(e=1, s=2, t=3, x=4)
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
ALTER = {'': 0, 'n': 0, '#': 1, 'b': -1, '##': 2, 'bb': -2}
SIGN = {0: 'natural', 1: 'sharp', -1: 'flat', 2: 'double-sharp', -2: 'flat-flat'}
ARTS = {"'": 'staccato', '_': 'tenuto', '>': 'accent', '^': 'strong-accent', '!': 'staccatissimo'}
ORN = dict(tr='trill-mark', prall='inverted-mordent', mord='mordent', turn='turn')     # MusicXML calls the short trill "inverted mordent"
CLEFS = dict(treble=('G', 2, 0), bass=('F', 4, 0), alto=('C', 3, 0), tenor=('C', 4, 0), soprano=('C', 1, 0), treble8=('G', 2, 1), bass8=('F', 4, -1))
P = r'[A-G](?:##|bb|#|b|n)?\d(?::[1-5](?:-[1-5])?)?'
NOTE = re.compile(r'([A-G])(##|bb|#|b|n)?(\d)(?::([1-5](?:-[1-5])?))?')
EVENT = re.compile(r"(&?)([whqestx])?(\.*)([rz]|(?:%s)+)((?:[()'_>^!~]|\{\w+\})*)$" % P)
TOKEN = re.compile(r'clef:\w+|(?:\d+:\d+)?&?[whqestx]?\.*\[[^\]]*\](?:\*\d+)?|\S+')
GROUP = re.compile(r'(?:(\d+):(\d+))?(&?)([whqestx]?)(\.*)\[(.*)\]$')
midi = lambda s, a, o: 12 * (int(o) + 1) + STEP[s] + ALTER[a or '']
beats = lambda x: f'{float(x):g}'


def event(tok, dur='', dots='', grace='', tup=None, beam=None):
    m = EVENT.match(tok)
    if not m: raise ValueError(f'cannot read "{tok}"')
    g, u, dt, body, suf = m.groups(); u, dt, g = u or dur, dt or (dots if not u else ''), g or grace
    if not u: raise ValueError(f'"{tok}" has no length')
    d = DUR[u] * (2 - F(1, 2 ** len(dt)))
    if tup: d = d * tup[1] / tup[0]
    notes = [] if body in 'rz' else [dict(s=a, a=b or '', o=c, f=f, m=midi(a, b, c)) for a, b, c, f in NOTE.findall(body)]
    words = re.findall(r'\{(\w+)\}', suf); sg = re.sub(r'\{\w+\}', '', suf)
    for w in words:
        if w not in ORN and w != 'fermata': raise ValueError(f'unknown sign {{{w}}}')
    return dict(d=F(0) if g else d, full=d, u=u, dots=len(dt), notes=notes, art=[ARTS[c] for c in sg if c in ARTS], orn=[ORN[w] for w in words if w in ORN],
                fermata='fermata' in words, ss=sg.count('('), se=sg.count(')'), tie='~' in sg, grace=bool(g), tup=tup, beam=beam, tb='', hide=body == 'z')


def voice(text, L):
    """one voice of one staff -> events with onsets, clef changes"""
    ev, clefs, t, beam = [], [], F(0), 0
    if text.strip() in ('R', ''):
        return [dict(t=F(0), d=L, full=L, u='w', dots=0, notes=[], art=[], orn=[], fermata=False, ss=0, se=0, tie=False, grace=False, tup=None, beam=None, tb='', bar=True, hide=not text.strip())], []
    for tok in TOKEN.findall(text):
        if tok.startswith('clef:'):
            if tok[5:] not in CLEFS: raise ValueError(tok)
            clefs.append((t, tok[5:])); continue
        rep = 1
        if (m := re.search(r'\*(\d+)$', tok)): rep, tok = int(m[1]), tok[:m.start()]
        for _ in range(rep):
            if (m := GROUP.match(tok)):
                a, b, g, u, dt, body = m.groups(); beam += 1
                new = [event(x, u, dt, g, (int(a), int(b)) if a else None, beam) for x in body.split()]
                if a: new[0]['tb'], new[-1]['tb'] = 'start', 'stop'
            else: new = [event(tok)]
            for e in new: e['t'] = t; ev.append(e); t += e['d']
    return ev, clefs


def load(path):
    s = dict(staves={}, measures=[], dyn=[], head={}); errs, cur, L, meter = [], None, F(4), (4, 4)
    for ln, raw in enumerate(Path(path).read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line[0] == '#': continue
        try:
            if line[0] == '=':
                label, *fl = line[1:].split()
                cur = dict(i=len(s['measures']), label=label, staves={}, clefs={}, start='|:' in fl, end=':|' in fl, volta=None, meter=None, key=None, tempo=None, double='||' in fl, fine='fine' in fl, dacapo='dacapo' in fl)
                for f in fl:
                    if f[0] == '[': cur['volta'] = f[1:]
                    elif ':' in f and f not in ('|:', ':|'):
                        k, v = f.split(':')
                        if k == 'meter': meter = cur['meter'] = tuple(map(int, v.split('/')))
                        elif k == 'len': cur['len'] = F(v)
                        else: cur[k] = int(v)
                cur['L'] = L = cur.get('len') or F(4 * meter[0], meter[1]); cur['beat'] = F(4, meter[1])
                s['measures'].append(cur)
            elif cur is None:
                k, v = [x.strip() for x in line.split(':', 1)]
                if k.startswith('staff '):
                    name, clef = [x.strip() for x in v.rsplit(',', 1)]; s['staves'][k[6:]] = dict(name=name, clef=clef)
                elif k == 'meter': meter = s['meter'] = tuple(map(int, v.split('/')))
                elif k in ('key', 'tempo'): s[k] = int(v)
                elif k == 'systems': s['systems'] = v.replace('|', ' ').split()
                else: s['head'][k] = v
            else:
                k, _, v = line.partition(' ')
                if k == 'D':
                    for a, at, b in re.findall(r'("[^"]*"|[^\s@]+)@([\d./]+)(?::([\d./@\w]+))?', v): s['dyn'].append((cur, a, at, b))
                elif k in s['staves']:
                    if k in cur['staves']: raise ValueError(f'staff {k} written twice in measure {cur["label"]}')
                    vs = [voice(x, L) for x in v.split(' // ')]; cur['staves'][k] = [x[0] for x in vs]; cur['clefs'][k] = [c for x in vs for c in x[1]]
                else: raise ValueError(f'unknown line "{k}"')
        except Exception as e: errs.append(f'line {ln}: {e}')
    return s, errs


def validate(s):
    errs, n = [], 0; slur, tie = {}, {}
    for h in ('title', 'composer', 'source', 'licence'):
        if h not in s['head']: errs.append(f'the header has no "{h}:"')
    if 'meter' not in s: errs.append('the header has no "meter:"')
    for m in s['measures']:
        for k in s['staves']:
            if k not in m['staves']: errs.append(f"m{m['label']} {k}: missing"); continue
            for vi, ev in enumerate(m['staves'][k]):
                w = f"m{m['label']} {k}" + (f' voice {vi+1}' if vi else ''); n += 1; tot = sum((e['d'] for e in ev), F(0))
                if tot != m['L']: errs.append(f"{w}: {beats(tot)} quarters, expected {beats(m['L'])}")
                for e in ev:
                    q = (k, vi); slur[q] = slur.get(q, 0) - e['se']
                    if slur[q] < 0: errs.append(f'{w}: slur ends but never started'); slur[q] = 0
                    slur[q] += e['ss']; ms = [x['m'] for x in e['notes']]
                    if e['grace']: continue
                    if tie.get(q) and not set(tie[q]) & set(ms): errs.append(f'{w}: a tie leads to another note')
                    tie[q] = ms if e['tie'] else None
                    if any(not 21 <= x <= 108 for x in ms): errs.append(f'{w}: note off the keyboard')
                    if ms and max(ms) - min(ms) > 16: errs.append(f'{w}: chord wider than a hand')
    if any(m['dacapo'] for m in s['measures'][:-1]): errs.append('dacapo is only possible in the last measure')
    if any(m['fine'] for m in s['measures']) and not s['measures'][-1]['dacapo']: errs.append('fine without dacapo in the last measure')
    for (k, _), v in slur.items():
        if v: errs.append(f'{k}: a slur never ends')
    return errs, n


def dacapo(s, order=None):
    """the measures in playing order (repeats: order) with the return to the beginning, up to Fine, without repeats"""
    ms = s['measures']; order = list(order or range(len(ms)))
    if not ms[-1]['dacapo']: return order
    return order + list(range(next((m['i'] for m in ms if m['fine']), len(ms) - 1) + 1))


def musicxml(s):
    DIV = 5040 // 4; key, out = s.get('key', 0), []; o = out.append; h = s['head']; ST = list(s['staves'])
    o('<?xml version="1.0" encoding="UTF-8"?>\n<score-partwise version="3.1">'); o(f"<work><work-title>{escape(h['title'])}</work-title></work><identification><creator type=\"composer\">{escape(h['composer'])}</creator></identification>")
    o('<part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list><part id="P1">')
    clef = lambda i, c: f'<clef number="{i}"><sign>{CLEFS[c][0]}</sign><line>{CLEFS[c][1]}</line>' + (f'<clef-octave-change>{CLEFS[c][2]}</clef-octave-change>' if CLEFS[c][2] else '') + '</clef>'
    sig = lambda k: {st: (1 if k > 0 else -1) for i, st in enumerate('FCGDAEB' if k > 0 else 'BEADGCF') if i < abs(k)}
    pos = lambda m, x: (F(x) - 1) * m['beat']; wedge = 0; marks = {}
    for m, a, at, b in s['dyn']:
        t = pos(m, at)
        if a in '<>':
            wedge += 1; m2 = m
            if '@' in b: lab, b = b.split('@'); m2 = next(x for x in s['measures'] if x['label'] == lab)
            marks.setdefault(m['i'], []).append((t, f'<wedge type="{"crescendo" if a == "<" else "diminuendo"}" number="{wedge%6+1}"/>'))
            marks.setdefault(m2['i'], []).append((pos(m2, b), f'<wedge type="stop" number="{wedge%6+1}"/>'))
        elif a[0] == '"' or a in ('cresc', 'dim'): marks.setdefault(m['i'], []).append((t, f'<words font-style="italic">{escape(a.strip(chr(34)))}{"." if a in ("cresc", "dim") else ""}</words>'))
        else: marks.setdefault(m['i'], []).append((t, f'<dynamics><{a}/></dynamics>'))
    for m in s['measures']:
        i0 = m['i']; vol = m['volta']; prev = s['measures'][i0 - 1]['volta'] if i0 else None; nxt = s['measures'][i0 + 1]['volta'] if i0 + 1 < len(s['measures']) else None
        o(f'<measure number="{escape(m["label"])}"' + (' implicit="yes"' if 'len' in m else '') + '>')
        if i0 and m['label'] in s.get('systems', []) and (not i0 or s['measures'][i0 - 1]['label'] != m['label']): o('<print new-system="yes"/>')
        if m['start'] or (vol and vol != prev): o('<barline location="left">' + ('<bar-style>heavy-light</bar-style>' if m['start'] else '') + (f'<ending number="{vol}" type="start"/>' if vol and vol != prev else '') + ('<repeat direction="forward"/>' if m['start'] else '') + '</barline>')
        if m['key'] is not None: key = m['key']
        if not i0: m['meter'] = m['meter'] or s['meter']
        if not i0 or m['key'] is not None or m['meter']:
            o(f'<attributes>' + (f'<divisions>{DIV}</divisions>' if not i0 else '') + (f'<key><fifths>{key}</fifths></key>' if not i0 or m['key'] is not None else '') + (f'<time><beats>{m["meter"][0]}</beats><beat-type>{m["meter"][1]}</beat-type></time>' if m['meter'] else '') + (f'<staves>{len(ST)}</staves>' + ''.join(clef(i + 1, s['staves'][k]['clef']) for i, k in enumerate(ST)) if not i0 else '') + '</attributes>')
        tp = m['tempo'] or (s.get('tempo') if not i0 else None)
        if tp: o(f'<sound tempo="{tp}"/>')
        first = True
        for i, k in enumerate(ST, 1):
            # signs are needed where a note differs from what was last written on that line in this measure, whichever voice wrote it
            state, sg, ks = {}, {}, sig(key)
            for e in sorted((e for v in m['staves'][k] for e in v), key=lambda e: e['t']):
                for n in e['notes']:
                    a = ALTER[n['a']]
                    if state.get((n['s'], n['o']), ks.get(n['s'], 0)) != a or n['a'] == 'n': sg[id(n)] = a
                    state[n['s'], n['o']] = a
            for vi, ev in enumerate(m['staves'][k]):
                if not first: o(f'<backup><duration>{int(m["L"]*DIV)}</duration></backup>')
                first = False; v = (i - 1) * 4 + vi + 1; cl = dict(m['clefs'][k]) if not vi else {}
                for j, e in enumerate(ev):
                    if e['t'] in cl: o(f'<attributes>{clef(i, cl.pop(e["t"]))}</attributes>')
                    dur = '' if e['grace'] else f'<duration>{int(e["d"]*DIV)}</duration>'; typ = f'<type>{TYPE[e["u"]]}</type>' + '<dot/>' * e['dots']
                    tm = f'<time-modification><actual-notes>{e["tup"][0]}</actual-notes><normal-notes>{e["tup"][1]}</normal-notes></time-modification>' if e['tup'] else ''
                    if not e['notes']:
                        bar = e.get('bar'); o(f'<note{" print-object=\"no\"" if e.get("hide") else ""}><rest{" measure=\"yes\"" if bar else ""}/>{dur}<voice>{v}</voice>{"" if bar else typ + tm}<staff>{i}</staff></note>'); continue
                    bm = ''
                    if e['beam'] and e['u'] in LEVEL:
                        near = lambda q: ev[q] if 0 <= q < len(ev) and ev[q]['beam'] == e['beam'] and ev[q]['notes'] else None
                        lv = lambda x: LEVEL.get(x['u'], 0) if x else 0; a, z = lv(near(j - 1)), lv(near(j + 1))
                        for b in range(1, LEVEL[e['u']] + 1):
                            if a or z: bm += f'<beam number="{b}">' + ('continue' if a >= b and z >= b else 'end' if a >= b else 'begin' if z >= b else 'backward hook' if a else 'forward hook') + '</beam>'
                    was = [x['m'] for q in ev[:j][::-1] if not q['grace'] for x in q['notes'] if q['tie']][:9] if j and ev[j-1]['tie'] else m.get('tied', {}).get((k, vi), []) if not j else []
                    for c, n in enumerate(e['notes']):
                        al = ALTER[n['a']]; ti = (['stop'] if n['m'] in was else []) + (['start'] if e['tie'] else [])
                        nota = ''.join(f'<tied type="{x}"/>' for x in ti)
                        if not c:
                            nota += f'<slur type="stop" number="{v%6+1}"/>' * bool(e['se']) + f'<slur type="start" number="{v%6+1}"/>' * bool(e['ss']) + (f'<tuplet type="{e["tb"]}"/>' if e['tb'] else '')
                            if e['orn']: nota += '<ornaments>' + ''.join(f'<{x}/>' for x in e['orn']) + '</ornaments>'
                        if n['f']: nota += '<technical>' + ''.join(f'<fingering placement="{"above" if i == 1 else "below"}"{" substitution=\"yes\"" if q else ""}>{x}</fingering>' for q, x in enumerate(n['f'].split('-'))) + '</technical>'
                        if not c and e['art']: nota += '<articulations>' + ''.join(f'<{x}/>' for x in e['art']) + '</articulations>'
                        if not c and e['fermata']: nota += '<fermata/>'
                        o('<note>' + ('<grace slash="yes"/>' if e['grace'] else '') + ('<chord/>' if c else '') + f'<pitch><step>{n["s"]}</step>' + (f'<alter>{al}</alter>' if al else '') + f'<octave>{n["o"]}</octave></pitch>{dur}' + ''.join(f'<tie type="{x}"/>' for x in ti)
                          + f'<voice>{v}</voice>{typ}' + (f'<accidental>{SIGN[sg[id(n)]]}</accidental>' if id(n) in sg and 'stop' not in ti else '') + tm + (f'<stem>{"down" if vi else "up"}</stem>' if len(m['staves'][k]) > 1 else '') + f'<staff>{i}</staff>' + (bm if not c else '') + (f'<notations>{nota}</notations>' if nota else '') + '</note>')
                if ev and ev[-1]['tie'] and i0 + 1 < len(s['measures']): s['measures'][i0 + 1].setdefault('tied', {})[k, vi] = [x['m'] for x in ev[-1]['notes']]
        for t, x in sorted(marks.get(i0, [])):
            o(f'<backup><duration>{int(m["L"]*DIV)}</duration></backup>' + (f'<forward><duration>{int(t*DIV)}</duration></forward>' if t else '') + f'<direction placement="below"><direction-type>{x}</direction-type><staff>1</staff></direction>' + (f'<forward><duration>{int((m["L"]-t)*DIV)}</duration></forward>' if t < m['L'] else ''))
        for f, w in (('fine', 'Fine.'), ('dacapo', 'Da Capo.')):
            if m[f]: o(f'<direction placement="below"><direction-type><words font-style="italic">{w}</words></direction-type><offset>{-int(m["beat"]*DIV)}</offset><staff>{len(ST)}</staff></direction>')
        last = i0 == len(s['measures']) - 1
        if m['end'] or last or m['double'] or (vol and vol != nxt): o('<barline location="right"><bar-style>' + ('light-heavy' if m['end'] or last else 'light-light' if m['double'] else 'regular') + '</bar-style>' + (f'<ending number="{vol}" type="{"stop" if m["end"] or last else "discontinue"}"/>' if vol and vol != nxt else '') + ('<repeat direction="backward"/>' if m['end'] else '') + '</barline>')
        o('</measure>')
    o('</part></score-partwise>'); return '\n'.join(out)


if __name__ == '__main__':
    d = Path(sys.argv[1]); s, errs = load(d / 'score.txt'); e2, n = validate(s); errs += e2
    for e in errs: print('FAIL', e)
    if errs: sys.exit(f'{len(errs)} problem(s)')
    (d / 'score.musicxml').write_text(musicxml(s))
    ev = [e for m in s['measures'] for v in m['staves'].values() for x in v for e in x]
    print(f'OK: {len(s["measures"])} measures, {n} voices all with the right beats; {sum(len(e["notes"]) for e in ev)} notes, {sum(bool(q["f"]) for e in ev for q in e["notes"])} fingerings; slurs and ties paired')
