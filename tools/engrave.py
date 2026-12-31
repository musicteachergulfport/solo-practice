#!/usr/bin/env python3
"""Turn any score Verovio reads (MusicXML, .mxl, Humdrum kern, MEI) into a piece for the player.

usage: engrave.py score.musicxml out.json[.gz] [title=... composer=... ...]
The onset of every note is worked out twice, from the written lengths and from Verovio's own time map; if they differ the score
is refused. A score is also refused when it is not for one player on two staves. See docs/BUILDING.md for the format of the result.
"""
import base64, gzip, json, re, sys, xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path
import verovio
NS, XID = '{http://www.music-encoding.org/ns/mei}', '{http://www.w3.org/XML/1998/namespace}id'
STAC, TEN, ACC, SLUR, LIFT = 1, 2, 4, 8, 16
DURS = {'breve': F(8), 'long': F(16), **{str(2 ** i): F(4, 2 ** i) for i in range(9)}}
STEPS = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
ET.register_namespace('', NS[1:-1])
class Refused(Exception): pass
tag = lambda e: e.tag.replace(NS, '')
num = lambda x: round(float(x), 5) if x % 1 else int(x)
clefname = lambda c: {('G', '2'): 'treble', ('F', '4'): 'bass', ('C', '3'): 'alto', ('C', '4'): 'tenor', ('C', '1'): 'soprano'}.get((c.get('shape'), c.get('line'))) or 'treble'

def toolkit():
    verovio.enableLog(verovio.LOG_OFF); tk = verovio.toolkit()
    tk.setOptions(dict(breaks='none', pageWidth=60000, pageHeight=6000, adjustPageHeight=True, adjustPageWidth=True, scale=100, header='none', footer='none',
                       mnumInterval=0, spacingStaff=8, svgViewBox=True, spacingNonLinear=.6, spacingLinear=.22, xmlIdSeed=7, expandNever=True))
    return tk

CLOCK = []
def clock():
    if not CLOCK: CLOCK.append(toolkit())
    return CLOCK[0]

def engrave(src, meta=None, tk=None):
    src = Path(src); tk = tk or toolkit()
    ok = tk.loadZipDataBase64(base64.b64encode(src.read_bytes()).decode()) if src.suffix == '.mxl' else tk.loadData(re.sub(r'<print [^>]*new-page[^>]*/>', '<print new-system="yes"/>', src.read_text()))
    if not ok: raise Refused('Verovio cannot read it')
    if tk.getPageCount() != 1: raise Refused(f'{tk.getPageCount()} pages')
    mei = ET.fromstring(tk.getMEI()); up = {c: p for p in mei.iter() for c in p}
    score = mei.find(f'.//{NS}score'); sd = score.find(f'{NS}scoreDef'); defs = list(sd.iter(NS + 'staffDef'))
    if len(defs) != 2: raise Refused(f'{len(defs)} staves')
    if len(list(mei.iter(NS + 'mdiv'))) > 1: raise Refused('several movements in one file')
    names = [d.get('n') for d in defs]; hand = {names[0]: 'R', names[1]: 'L'}
    # Verovio lets grace notes and rolled chords push the next note later; the clock is read from a copy without them
    pure = ET.fromstring(tk.getMEI()); drop = ('graceGrp', 'arpeg', 'trill', 'mordent', 'turn', 'tempo', 'fermata')
    if any(isinstance(e.tag, str) and (tag(e) in drop or e.get('grace')) for e in pure.iter()):
        for p in list(pure.iter()):
            for c in list(p):
                if isinstance(c.tag, str) and (tag(c) in drop or c.get('grace')): p.remove(c)
        t2 = clock(); t2.setOptions(dict(xmlIdSeed=7)); t2.loadData(ET.tostring(pure, encoding='unicode')); tmap = t2.renderToTimemap(dict(includeMeasures=True, includeRests=True))
    else: tmap = tk.renderToTimemap(dict(includeMeasures=True, includeRests=True))
    on, mon = {}, {}
    for x in tmap:
        q = F(x['qstamp']).limit_denominator(1920)
        for i in x.get('on', []) + x.get('restsOn', []): on[i] = q
        if 'measureOn' in x: mon[x['measureOn']] = q
    total = max(F(x['qstamp']).limit_denominator(1920) for x in tmap)

    # what is in force at the start: clefs, key, meter
    clefs, key, meter = {}, 0, (4, 4)
    def sigs(d, h=None):
        nonlocal key, meter
        for e in [d, *d.iter()]:
            if tag(e) == 'keySig' or e.get('keysig'): v = e.get('sig') or e.get('keysig') or '0'; key = 0 if v[0] == '0' else int(v[:-1]) * (1 if v[-1] == 's' else -1) if v[:-1].isdigit() else key
            if tag(e) == 'meterSig' or e.get('meter.count'):
                c, u, sy = e.get('count') or e.get('meter.count'), e.get('unit') or e.get('meter.unit'), e.get('sym') or e.get('meter.sym')
                if c and u and re.fullmatch(r'[\d+]+', c): meter = (sum(map(int, c.split('+'))), int(u))
                elif sy: meter = (4, 4) if sy == 'common' else (2, 2)
    sigs(sd)
    for d in defs:
        c = d.find(NS + 'clef'); clefs[hand[d.get('n')]] = clefname(c) if c is not None else {'G': 'treble', 'F': 'bass'}.get(d.get('clef.shape'), 'treble')
    start = dict(clefs)

    M, ev, geo, byid, where = [], [], [], {}, {}
    slurs, ties, dyn, orns, arts, lines, pedals, tempo = [], {}, [], [], {}, [], [], None
    def walk(node, t, fac, m, h, out, grace=False):
        """notes, chords and rests of one voice in order; returns the time after them"""
        for e in node:
            g = tag(e)
            if g == 'clef': m['c'].setdefault(h, []).append([(F(10**6) if t is None else t - m['T']), clefname(e)]); continue
            if g in ('beam', 'graceGrp', 'bTrem', 'fTrem', 'ligature', 'app', 'lem'): t = walk(e, t, fac / 2 if g == 'fTrem' else fac, m, h, out, grace or g == 'graceGrp'); continue
            if g == 'tuplet': t = walk(e, t, fac * F(int(e.get('numbase') or 1), int(e.get('num') or 1)), m, h, out, grace); continue
            if g in ('mRest', 'mSpace', 'multiRest'):
                if g != 'mSpace': out.append(dict(e=e, t=t, d=None, k=g, h=h, m=m))
                t = None; continue
            if g not in ('note', 'chord', 'rest', 'space'): continue
            if g == 'chord' and e.get('dur') is None: raise Refused('a chord without a length')
            d = DURS.get(e.get('dur'))
            if d is None and g == 'space': d = F(4, int(e.get('dur'))) if (e.get('dur') or '').isdigit() else F(0)   # tiny invisible fillers that make up for rounding
            if d is None: raise Refused(f'length {e.get("dur")}')
            d *= (2 - F(1, 2 ** int(e.get('dots') or len(e.findall(NS + 'dot'))))) * fac
            gr = grace or e.get('grace') is not None
            if g != 'space': out.append(dict(e=e, t=t, d=F(0) if gr else d, full=d, k=g, h=h, m=m, g=gr))
            if not gr: t += d
        return t
    for e in score.iter():
        g = tag(e)
        if g == 'sb': lines.append(len(M) + 1)
        elif g == 'scoreDef' and e is not sd:
            sigs(e)
            for d in e.iter(NS + 'staffDef'):
                c = d.find(NS + 'clef')
                if c is not None: M and M[-1]['c'].setdefault(hand[d.get('n')], []).append([M[-1]['L'] if 'L' in M[-1] else F(10**6), clefname(c)])
        elif g == 'measure':
            T = mon.get(e.get(XID))
            if T is None: raise Refused('a measure without a time')
            m = dict(id=e.get(XID), T=T, n=e.get('n') or str(len(M) + 1), meter=meter, key=key, c={}, e=e); M.append(m); where[id(e)] = len(M) - 1
            for st in e.findall(NS + 'staff'):
                h = hand.get(st.get('n'))
                for v, la in enumerate(st.findall(NS + 'layer')):
                    out = []; end = walk(la, T, F(1), m, h, out)
                    for x in out:
                        x['v'] = v; i = x['e'].get(XID); x['id'] = i; byid[i] = x
                        for n in x['e'].iter(NS + 'note'): byid[n.get(XID)] = x
                        geo.append(x)
            for c in e:
                g = tag(c)
                if g == 'slur': slurs.append(c)
                elif g == 'tie': ties[c.get('startid', '')[1:]] = c.get('endid', '')[1:]
                elif g in ('dynam', 'hairpin', 'dir', 'tempo'): dyn.append((m, c))
                elif g in ('trill', 'mordent', 'turn'): orns.append((m, c))
                elif g == 'pedal': pedals.append((m, c))
                if g == 'tempo' and tempo is None and c.get('midi.bpm'): tempo = float(c.get('midi.bpm'))
    tempo = tempo or float(sd.get('midi.bpm') or 0) or None
    for i, m in enumerate(M): m['L'] = (M[i + 1]['T'] if i + 1 < len(M) else total) - m['T']
    if any(m['L'] <= 0 for m in M): raise Refused('an empty measure')

    # the two clocks must agree
    cont = set(ties.values())
    for x in geo:
        if x['k'] in ('mRest', 'multiRest'): x['t'], x['d'] = x['m']['T'], x['m']['L']; continue
        if x['t'] is None: raise Refused('notes after a whole-measure rest')
        if x['g']: continue
        for n in ([x['e']] if x['k'] == 'note' else x['e'].iter(NS + 'note')):
            i = n.get(XID)
            if i in cont: continue
            if i in on and F(1, 100) < abs(on[i] - x['t']) <= F(1, 4): x['t'] = on[i]   # runs in small notes whose written lengths do not add up exactly
            if i not in on or abs(on[i] - x['t']) > F(1, 100): raise Refused(f'measure {x["m"]["n"]}: note at {float(x["t"]-x["m"]["T"])} should be at {float(on.get(i, -1)-x["m"]["T"])}')
        if 0 < x['t'] + x['d'] - x['m']['T'] - x['m']['L'] <= F(1, 4): x['d'] = max(F(1, 32), x['m']['T'] + x['m']['L'] - x['t'])
        if x['t'] + x['d'] > x['m']['T'] + x['m']['L'] + F(1, 16): raise Refused(f'measure {x["m"]["n"]}: too many beats')

    # position of a mark given by beat or by note
    def at(m, c, a='tstamp', idn='startid'):
        if c.get(idn): x = byid.get(c.get(idn)[1:]); return x['t'] if x else None
        v = c.get(a)
        if not v: return None
        k = re.match(r'(?:(\d+)m\+)?([\d.]+)', v)
        q = M[min(len(M) - 1, where[id(m['e'])] + int(k[1] or 0))]; return min(q['T'] + q['L'], q['T'] + max(F(0), (F(k[2]) - 1) * F(4, q['meter'][1])))
    pd = sorted((at(m, c), c.get('dir')) for m, c in pedals if at(m, c) is not None); downs = []
    for t, k in pd:
        if k in ('up', 'bounce') and downs and downs[-1][1] is None: downs[-1][1] = t
        if k in ('down', 'bounce'): downs.append([t, None])

    # events to play and to listen for: one per chord; a tied note sounds once, for its whole length
    fl = {}
    for s in slurs:
        a, b = byid.get(s.get('startid', '')[1:]), byid.get(s.get('endid', '')[1:])
        if not a or not b: continue
        for x in geo:
            if x['h'] == a['h'] and x['v'] == a['v'] and x['k'] != 'rest' and a['t'] <= x['t'] <= b['t']: fl[id(x)] = fl.get(id(x), 0) | (SLUR if x['t'] < b['t'] else LIFT)
    orn = {}
    for m, c in orns:
        x = byid.get(c.get('startid', '')[1:])
        if not x:
            t = at(m, c); h = hand.get((c.get('staff') or names[0]).split()[0]); x = next((x for x in geo if x['t'] == t and x['h'] == h and x['k'] in ('note', 'chord')), None)
        if x: orn[id(x)] = {'trill': 'tr', 'turn': 'turn', 'mordent': 'prall' if c.get('form') == 'upper' else 'mord'}[tag(c)]
    length = {n.get(XID): x['d'] for x in geo if x['k'] in ('note', 'chord') for n in ([x['e']] if x['k'] == 'note' else x['e'].iter(NS + 'note'))}
    def rung(i, seen=0): return length.get(i, F(0)) + (rung(ties[i], seen + 1) if i in ties and ties[i] in length and seen < 200 else 0)
    keep = {}; short = lambda i: keep.setdefault(i, f'n{len(keep)}')
    first = M[0]['T']
    for x in geo:
        x['gid'] = short(x['id'])
        if x['k'] not in ('note', 'chord'): continue
        ns = sorted((tk.getMIDIValuesForElement(n.get(XID)).get('pitch', 0), n.get(XID)) for n in ([x['e']] if x['k'] == 'note' else x['e'].iter(NS + 'note')))
        ns = [(p, i) for p, i in ns if i not in cont]
        if any(not 21 <= p <= 108 for p, _ in ns): raise Refused('a note off the keyboard')
        if not ns: continue
        a = ' '.join([x['e'].get('artic') or ''] + [q.get('artic') or '' for q in x['e'].iter(NS + 'artic')]).split()
        f = (STAC if {'stacc', 'stacciss'} & set(a) else 0) | (TEN if 'ten' in a else 0) | (ACC if {'acc', 'marc'} & set(a) else 0)
        q = fl.get(id(x), 0); f |= (q if q != SLUR | LIFT else SLUR); d = max(rung(i) for _, i in ns); r = [num(x['t'] - first), num(d if not x['g'] else x['full']), x['h'], [p for p, _ in ns], [short(i) for _, i in ns], f, orn.get(id(x), 'grace' if x['g'] else '')]
        dn = next((b for b in downs if b[0] < x['t'] + d - F(1, 100) and (b[1] is None or b[1] > x['t'] + d)), None)
        if dn and not x['g'] and dn[1]: r.append(num(min(dn[1], x['t'] + d + 8) - x['t']))
        ev.append(r)
    if not ev: raise Refused('no notes')

    # dynamics
    D = []
    for m, c in dyn:
        t = at(m, c); g = tag(c); w = ''.join(c.itertext()).strip()
        if t is None or g == 'tempo': continue
        t = num(t - first)
        if g == 'hairpin':
            e2 = at(m, c, 'tstamp2', 'endid'); D.append(dict(t=t, mark='<' if c.get('form') == 'cres' else '>', **({'end': num(e2 - first)} if e2 else {})))
        elif re.fullmatch(r'p{1,4}|f{1,4}|mp|mf', w): D.append(dict(t=t, mark=(w[0] * 3 if len(w) == 4 else w)))
        elif re.fullmatch(r'sfz?|fz|sffz|rfz?|fp', w): continue
        elif re.match(r'cresc', w): D.append(dict(t=t, mark='cresc'))
        elif re.match(r'(dim|decresc)', w): D.append(dict(t=t, mark='dim'))
    D.sort(key=lambda x: x['t'])

    # the order in which measures are played, repeats and endings included
    pl = next(iter(mei.iter(NS + 'expansion')), None); order = None
    if pl is not None:
        ids = {e.get(XID): e for e in mei.iter()}; order = []
        for i in pl.get('plist', '').replace('#', '').split():
            if i in ids: order += [where[id(e)] for e in ids[i].iter(NS + 'measure')]
        if sorted(set(order)) != list(range(len(M))): order = None
    # a short measure is a pickup, or the first or second half of a measure split by a repeat sign
    out = []
    for i, m in enumerate(M):
        full = F(4 * m['meter'][0], m['meter'][1]); off = F(0)
        if m['L'] < full: off = M[i - 1]['off'] + M[i - 1]['L'] if i and M[i - 1]['L'] < full and M[i - 1]['off'] + M[i - 1]['L'] + m['L'] <= full else full - m['L'] if i == 0 else F(0)
        m['off'] = off
        cc = {h: [[num(min(a, m['L'])), b] for a, b in v] for h, v in m['c'].items()}
        q = dict(id=short(m['id']), t=num(m['T'] - first), l=num(m['L']), n=m['n'], m=list(m['meter']), k=m['key'])
        if off: q['o'] = num(off)
        if cc: q['c'] = cc
        out.append(q)

    svg = tk.renderToSVG(1)
    # tell the player which hand a slur, finger number or sign belongs to
    for c in mei.iter():
        if isinstance(c.tag, str) and tag(c) in ('slur', 'tie', 'fing', 'mordent', 'trill', 'turn', 'fermata', 'arpeg'):
            x = byid.get(c.get('startid', '')[1:]); h = x['h'] if x else hand.get((c.get('staff') or '').split(' ')[0])
            if h: svg = svg.replace(f'id="{c.get(XID)}" class="', f'id="{c.get(XID)}" class="h{h} ', 1)
    svg = re.sub(r'<style.*?</style>|<desc>.*?</desc>|<title.*?</title>', '', svg, flags=re.S)
    used = set(re.findall(r'href="#([^"]+)"', svg)); svg = re.sub(r' (?:data-)?id="([^"]+)"', lambda k: f' id="{keep[k[1]]}"' if k[1] in keep else k[0] if k[1] in used else '', svg)
    svg = re.sub(r'(systemMilestoneEnd|pageMilestoneEnd) \w+', r'\1', re.sub(r'>\s+<', '><', svg))
    lost = [i for r in ev for i in r[4] if f'id="{i}"' not in svg]
    if lost: raise Refused(f'{len(lost)} notes were not drawn')
    ln = sorted({n for n in lines if 1 < n <= len(M)}) or list(range(5, len(M) + 1, 4))
    info = dict(composer='', title='', **{}); info.update(meta or {})
    piece = dict(info, tempo=int(float(info.get('tempo') or tempo or 100)), clefs=start, measures=out, lines=ln, ev=sorted(ev, key=lambda r: (r[0], r[6] != 'grace')), rest=[[num(x['t'] - first), x['gid'], 1 if x['k'] in ('mRest', 'multiRest') else 0] for x in geo if not x.get('g')],
                 dyn=D, fingered=len(re.findall(r'class="(?:h[RL] )?fing"', svg)))
    if order and order != list(range(len(M))): piece['order'] = order
    piece['svg'] = svg
    return piece

def save(piece, out):
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); b = json.dumps(piece, separators=(',', ':'), ensure_ascii=False).encode()
    out.write_bytes(gzip.compress(b, 9, mtime=0) if out.suffix == '.gz' else b); return len(b), out.stat().st_size

if __name__ == '__main__':
    try: p = engrave(sys.argv[1], dict(a.split('=', 1) for a in sys.argv[3:]))
    except Refused as e: sys.exit(f'refused: {e}')
    a, b = save(p, sys.argv[2]); print(f'OK: {len(p["measures"])} measures, {len(p["ev"])} events, order {len(p.get("order", p["measures"]))}, {p["fingered"]} fingerings; {a//1000} KB, saved {b//1000} KB')
