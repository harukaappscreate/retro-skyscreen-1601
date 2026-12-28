# Writes the schematic (KiCad 7 format), one sheet per block. The first page is the block diagram
#   - a short wire from each pin with a label at its end (global label when it goes to another sheet)
#   - GND is the GND symbol
import uuid, copy, json
from sexp import *
import libinfo, design

PROJ = design.NAME; TI = design.TITLE
OUT = '../'
G = 2.54
import random as _r; _R=_r.Random(1601)
def U(): return str(uuid.UUID(int=_R.getrandbits(128),version=4))   # the same numbers every time
def snap(v, g=1.27): return round(v / g) * g
def S(x): return Sym(x)
def font(sz=1.27, extra=None, bold=False):
    f = [S('font'), [S('size'), sz, sz]]
    if bold: f.append(S('bold'))
    e = [S('effects'), f]
    if extra: e += extra
    return e

_nl = parse(open(OUT + 'lib/SkyParts.kicad_sym').read())[0]
def get_sym(libname, name):
    if libname == 'SkyParts': return copy.deepcopy(next(s for s in find(_nl, 'symbol') if s[1] == name))
    return copy.deepcopy(libinfo.resolve(libname, name))

def sym_extent(sym):
    ps = libinfo.pins(sym); xs = [p['x'] for p in ps]; ys = [p['y'] for p in ps]
    def walk(x):
        for e in x:
            if isinstance(e, list) and e:
                if e[0] == 'rectangle':
                    for k in ('start', 'end'): q = find1(e, k); xs.append(float(q[1])); ys.append(float(q[2]))
                elif e[0] == 'polyline':
                    for q in find(find1(e, 'pts'), 'xy'): xs.append(float(q[1])); ys.append(float(q[2]))
                elif e[0] == 'symbol': walk(e)
    walk(sym)
    if not xs: return (-2.54, -2.54, 2.54, 2.54)
    return (min(xs), min(ys), max(xs), max(ys))

# ---------- sheets ----------
SHEETS = [
    ('POWER', 'Power', 'power', 'LAMP BOARD: power and gold fingers', (226, 244, 226)),
    ('BRAIN', 'Brain', 'brain', 'LAMP BOARD: STM32F042, touch, sockets for the skin', (255, 244, 214)),
    ('FACE1', 'Face Japan', 'face1', 'LAMP BOARD: face 1', (222, 236, 255)),
    ('FACE2', 'Face Spain', 'face2', 'LAMP BOARD: face 2', (222, 236, 255)),
    ('FACE3', 'Face Brazil', 'face3', 'LAMP BOARD: face 3', (222, 236, 255)),
    ('FACE4', 'Face New Zealand', 'face4', 'LAMP BOARD: face 4', (222, 236, 255)),
    ('SKIN', 'Skin', 'globe', 'SKIN: the globe', (255, 230, 226)),
    ('STAND', 'Stand', 'arm', 'STAND: the power arm', (240, 232, 250)),
]
root_uuid = U()
sheet_uuid = {b: U() for b, *_ in SHEETS}

# which net appears on which sheet
net_sheets = {}
for Pt in design.PARTS:
    for n in Pt['pins'].values():
        if n: net_sheets.setdefault(n, set()).add(Pt['block'])
FLAG_SHEET = lambda n: 'SKIN' if n.endswith('_SKIN') else 'STAND' if n.endswith('_ST') else 'POWER'
for n in design.PWR_FLAGS: net_sheets.setdefault(n, set()).add(FLAG_SHEET(n))

ANG_VEC = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}  # direction on the page (90 = up)
records = {}

def build_sheet(block, title, sheetname, fname, page):
    items = []; lib_symbols = [S('lib_symbols')]; seen = set(); pwr_n = [0]
    def add_lib(lib_id, sym):
        if lib_id not in seen:
            s = copy.deepcopy(sym); s[1] = lib_id; lib_symbols.append(s); seen.add(lib_id)
    path = '/' + root_uuid + '/' + sheet_uuid[block]
    def wire(x1, y1, x2, y2):
        items.append([S('wire'), [S('pts'), [S('xy'), x1, y1], [S('xy'), x2, y2]], [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), U()]])
    def label(net, x, y, ang):
        just = S('left') if ang in (0, 90) else S('right')
        if net == 'GND':
            sym = get_sym('power', 'GND'); add_lib('power:GND', sym)
            rot = {270: 0, 0: 90, 90: 180, 180: 270}[ang]
            pwr_n[0] += 1
            ref = f'#PWR_{block}_{pwr_n[0]:02d}'
            items.append([S('symbol'), [S('lib_id'), 'power:GND'], [S('at'), x, y, rot], [S('unit'), 1], [S('in_bom'), S('no')], [S('on_board'), S('no')], [S('dnp'), S('no')],
                          [S('uuid'), U()],
                          [S('property'), 'Reference', ref, [S('at'), x, y + 6, 0], font(extra=[S('hide')])],
                          [S('property'), 'Value', 'GND', [S('at'), x, y + 3.8, 0], font(1.0, extra=[S('hide')])],
                          [S('property'), 'Footprint', '', [S('at'), x, y, 0], font(extra=[S('hide')])],
                          [S('property'), 'Datasheet', '', [S('at'), x, y, 0], font(extra=[S('hide')])],
                          [S('pin'), '1', [S('uuid'), U()]],
                          [S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]]])
        elif len(net_sheets.get(net, ())) > 1:
            items.append([S('global_label'), net, [S('shape'), S('bidirectional')], [S('at'), x, y, ang], [S('fields_autoplaced')],
                          font(extra=[[S('justify'), just]]), [S('uuid'), U()],
                          [S('property'), 'Intersheetrefs', '${INTERSHEET_REFS}', [S('at'), x, y, 0], font(extra=[[S('justify'), just], S('hide')])]])
        else:
            items.append([S('label'), net, [S('at'), x, y, ang], [S('fields_autoplaced')], font(extra=[[S('justify'), just, S('bottom')]]), [S('uuid'), U()]])
    def place(Pt, X, Y, sym, show_val=True, grid=False, rot=0, rp0=None, vp0=None):
        lib_id = f"{Pt['lib']}:{Pt['sym']}"
        add_lib(lib_id, sym)
        ex = sym_extent(sym); sid = U()
        sides = {int((p['rot'] + 180) % 360) for p in libinfo.pins(sym)}
        if 0 in sides and Pt['pins']:
            h2 = 90 in sides; b2 = 270 in sides
            rp = (X + (ex[0] + 2.54 if ex[2] - ex[0] > 8 else 0), Y - ex[3] - (2.5 if ex[3] - ex[1] < 1 else 3.6)); vp = (rp[0], Y - ex[1] + (3.0 if ex[3] - ex[1] < 1 else 4.6))
            if h2: rp = (X + ex[0] + 2.54, Y - ex[3] + 1.0)
            if h2 or b2: vp = (X + 5, Y - ex[1] + 0.5) if b2 else (X + 5, Y - ex[1] + 3)
        else: rp = (X + ex[2] + 1.27, Y - ex[3] - 1.27); vp = (X + ex[2] + 1.27, Y - ex[1] + 2.54)
        if grid: rp = (X - 3.0, Y - 2.6)
        if rp0: rp = (X + rp0[0], Y + rp0[1]); vp = (X + vp0[0], Y + vp0[1])
        ta = 90 if rot % 180 else 0
        inst = [S('symbol'), [S('lib_id'), lib_id], [S('at'), X, Y, rot], [S('unit'), 1],
                [S('in_bom'), S('no' if Pt.get('nobom') else 'yes')], [S('on_board'), S('yes')], [S('dnp'), S('no')], [S('uuid'), sid],
                [S('property'), 'Reference', Pt['ref'], [S('at'), *rp, ta], font(1.0 if rp0 else 1.27, extra=[[S('justify'), S('left')]])],
                [S('property'), 'Value', Pt['value'], [S('at'), *vp, ta], font(1.0 if rp0 else 1.27, extra=[[S('justify'), S('left')]] + ([S('hide')] if grid and not vp0 else []))],
                [S('property'), 'Footprint', Pt['fp'], [S('at'), X, Y, 0], font(extra=[S('hide')])],
                [S('property'), 'Datasheet', '~', [S('at'), X, Y, 0], font(extra=[S('hide')])]]
        if Pt.get('mpn'): inst.append([S('property'), 'MPN', Pt['mpn'], [S('at'), X, Y, 0], font(extra=[S('hide')])])
        pins = libinfo.pins(sym)
        for p in pins: inst.append([S('pin'), p['num'], [S('uuid'), U()]])
        inst.append([S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), Pt['ref']], [S('unit'), 1]]]])
        items.append(inst)
        done = set()
        for p in ([] if grid else pins):
            px, py = X + p['x'], Y - p['y']
            key = (round(px, 2), round(py, 2))
            net = Pt['pins'].get(p['num'])
            if key in done: continue
            done.add(key)
            ang = int((p['rot'] + 180) % 360)
            dx, dy = ANG_VEC[ang]
            if net:
                L = 2.54
                ex_, ey_ = px + dx * L, py + dy * L
                wire(px, py, ex_, ey_)
                label(net, ex_, ey_, ang)
            elif p['type'] != 'no_connect':
                items.append([S('no_connect'), [S('at'), px, py], [S('uuid'), U()]])
        records[Pt['ref']] = dict(sheet=sheet_uuid[block], sym=sid, sheetname=sheetname, sheetfile=fname)
    PAPER = {'A3': (420, 297), 'A2': (594, 420), 'A1': (841, 594)}; flags = [n for n in design.PWR_FLAGS if FLAG_SHEET(n) == block]
    todo = [p for p in design.PARTS if p['block'] == block]
    groups = []
    for p in todo:
        if not groups or groups[-1][0] != p['grp']: groups.append((p['grp'], []))
        groups[-1][1].append(p)
    CW, RH = 22.86, 13.97
    def junction(x, y): items.append([S('junction'), [S('at'), x, y], [S('diameter'), 0], [S('color'), 0, 0, 0, 0], [S('uuid'), U()]])
    def block_of(title_, ps_, bw):      # one frame: its parts in rows, everything relative to its upper left corner
        out = []; cy = 9; cx = 0; wmax = 0; row = []
        def flush():
            nonlocal row
            mu = max([r[5] for r in row] + [0])
            for r in row: out.append((r[0], r[1], r[2], cy + mu + r[4]))
            hh = mu + max([r[6] for r in row] + [0]); row = []; return hh
        for Pt in ps_:
            sym = get_sym(Pt['lib'], Pt['sym']); ex = sym_extent(sym); ps = libinfo.pins(sym)
            ln = lambda s: max([(len(Pt['pins'].get(p['num']) or '') if Pt['pins'].get(p['num']) != 'GND' else 2) for p in ps if int((p['rot'] + 180) % 360) == s] + [0])
            sides = {int((p['rot'] + 180) % 360) for p in ps}
            lm = 5 + 1.3 * ln(180) + (4 if ln(180) else 0); txt = 1.2 * max(len(Pt['ref']), len(Pt['value'])) + 3
            rm = 5 + 1.3 * ln(0) + 4 if 0 in sides else txt
            up = 5 + 1.3 * ln(90) + (4 if ln(90) else 0); dn = 6 + 1.3 * ln(270) + (4 if ln(270) else 0)
            w = max(ex[2] - ex[0] + lm + rm, (lm + txt + 6) if 0 in sides else 0) + 3
            if cx + w > bw - 6 and cx > 0: cy += flush(); cx = 0
            row.append((Pt, sym, cx + 3 + lm - ex[0], None, ex[3], up, ex[3] - ex[1] + dn)); cx += w; wmax = max(wmax, cx)
        cy += flush(); return out, max(wmax + 6, len(title_) * 1.75 + 8), cy + 1
    def pack(pw_, ph_):                 # columns from left to right; the lower right corner belongs to the title block
        out = []; frames = []; cx = cy = cw = 0
        H_ = lambda x, w: ph_ - 13 - 33 - (36 if x + w + 23 > pw_ - 118 else 0)
        for title_, ps_ in groups:
            bw = 470 if len(ps_) > 100 else 250 if len(ps_) > 30 else 170 if len(ps_) > 6 else 190; o, w, h = block_of(title_, ps_, bw)
            if cy and cy + h > H_(cx, w): cx += cw + 6; cy = cw = 0
            if h > H_(cx, w) or cx + w > pw_ - 40: return None
            out += [(p_, s_, X + cx, Y + cy) for p_, s_, X, Y in o]; frames.append((title_, cy, cy + h, w, cx)); cy += h + 5; cw = max(cw, w)
        if flags and max(f[2] for f in frames) + 26 > ph_ - 46: return None
        return out, frames, max(f[2] for f in frames)
    for paper, (pw_, ph_) in PAPER.items():
        r_ = pack(pw_, ph_)
        if r_: plan, frames, tall = r_; break
    x0, y0 = 22.86, 30.48
    for title_, t, b_, w_, fx_ in frames:
        items.append([S('text'), title_, [S('at'), x0 + fx_ + 2, y0 + t + 5, 0], font(1.6, [[S('justify'), S('left'), S('bottom')]], bold=True), [S('uuid'), U()]])
        items.append([S('polyline'), [S('pts')] + [[S('xy'), a_, c_] for a_, c_ in ((x0 + fx_, y0 + t), (x0 + fx_ + w_, y0 + t), (x0 + fx_ + w_, y0 + b_), (x0 + fx_, y0 + b_), (x0 + fx_, y0 + t))], [S('stroke'), [S('width'), 0.15], [S('type'), S('dash')]], [S('uuid'), U()]])
    for Pt, sym, X, Y in plan:
        place(Pt, snap(x0 + X, 1.27), snap(y0 + Y, 1.27), sym)
    cy, rh = tall, 0
    if flags:
        fy = snap(y0 + cy + rh + 8, 2.54)
        for i, net in enumerate(flags):
            sym = get_sym('power', 'PWR_FLAG'); add_lib('power:PWR_FLAG', sym)
            X = snap(32 + i * 27, 2.54); ref = f'#FLG_{block}_{i+1}'
            items.append([S('symbol'), [S('lib_id'), 'power:PWR_FLAG'], [S('at'), X, fy, 0], [S('unit'), 1], [S('in_bom'), S('no')], [S('on_board'), S('no')], [S('dnp'), S('no')],
                          [S('uuid'), U()],
                          [S('property'), 'Reference', ref, [S('at'), X, fy - 5, 0], font(extra=[S('hide')])],
                          [S('property'), 'Value', 'PWR_FLAG', [S('at'), X, fy - 3.8, 0], font(1.0)],
                          [S('property'), 'Footprint', '', [S('at'), X, fy, 0], font(extra=[S('hide')])],
                          [S('property'), 'Datasheet', '~', [S('at'), X, fy, 0], font(extra=[S('hide')])],
                          [S('pin'), '1', [S('uuid'), U()]],
                          [S('instances'), [S('project'), PROJ, [S('path'), path, [S('reference'), ref], [S('unit'), 1]]]]])
            wire(X, fy, X, fy + 2.54); label(net, X, fy + 2.54, 270)
    items.append([S('text'), title, [S('at'), 22.86, 22.86, 0], font(2.2, [[S('justify'), S('left'), S('bottom')]], bold=True), [S('uuid'), U()]])
    sch = [S('kicad_sch'), [S('version'), S('20230121')], [S('generator'), S('eeschema')], [S('uuid'), U()], [S('paper'), paper],
           [S('title_block'), [S('title'), TI + ' - ' + sheetname], [S('date'), design.DATE], [S('rev'), design.REV],
            [S('company'), 'haruka_apps'], [S('comment'), 1, 'Not built, not tested'], [S('comment'), 2, 'License: ' + design.LICENSE + ' (c) 2026 haruka_apps']],
           lib_symbols] + items
    open(OUT + fname, 'w').write(dump(sch) + '\n')

for page, (block, sheetname, short, title, color) in enumerate(SHEETS, start=2):
    build_sheet(block, title, sheetname, f'{PROJ}-{short}.kicad_sch', page)

# ---------- first page: block diagram ----------
items = []
def text(t, x, y, sz=1.8, bold=False, just='left'):
    items.append([S('text'), t, [S('at'), x, y, 0], font(sz, [[S('justify'), S(just), S('bottom')]], bold=bold), [S('uuid'), U()]])
def line(pts, w=0.4):
    items.append([S('polyline'), [S('pts')] + [[S('xy'), x, y] for x, y in pts], [S('stroke'), [S('width'), w], [S('type'), S('default')]], [S('uuid'), U()]])
def arrow(x1, y1, x2, y2, lab=None, both=False):
    line([(x1, y1), (x2, y2)])
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for (px, py, aa) in ([(x2, y2, a)] + ([(x1, y1, a + math.pi)] if both else [])):
        l = 2.5
        line([(px - l * math.cos(aa - 0.45), py - l * math.sin(aa - 0.45)), (px, py), (px - l * math.cos(aa + 0.45), py - l * math.sin(aa + 0.45))])
    if lab: text(lab, (x1 + x2) / 2 + 1.5, (y1 + y2) / 2 - 1.0, 1.6)

POS = {  # x, y, w, h
'STAND': (30, 60, 72, 46), 'POWER': (130, 60, 72, 46), 'BRAIN': (230, 60, 72, 58), 'SKIN': (330, 60, 64, 46),
'FACE1': (30, 150, 84, 34), 'FACE2': (124, 150, 84, 34), 'FACE3': (218, 150, 84, 34), 'FACE4': (312, 150, 84, 34)}
for page, (block, sheetname, short, title, color) in enumerate(SHEETS, start=2):
    x, y, w, h = POS[block]
    items.append([S('sheet'), [S('at'), x, y], [S('size'), w, h], [S('fields_autoplaced')],
                  [S('stroke'), [S('width'), 0.3], [S('type'), S('solid')]],
                  [S('fill'), [S('color'), color[0], color[1], color[2], 1.0]],
                  [S('uuid'), sheet_uuid[block]],
                  [S('property'), 'Sheetname', sheetname, [S('at'), x, y - 0.7, 0], font(2.0, [[S('justify'), S('left'), S('bottom')]])],
                  [S('property'), 'Sheetfile', f'{PROJ}-{short}.kicad_sch', [S('at'), x, y + h + 0.6, 0], font(1.27, [[S('justify'), S('left'), S('top')]])],
                  [S('instances'), [S('project'), PROJ, [S('path'), '/' + root_uuid, [S('page'), str(page)]]]]])
DESC = {
    'STAND': ['USB-C, fuse, four spring pins', 'The rest of the stand is plain board'],
    'POWER': ['Gold fingers on all faces, both ends', 'The face that gets 5 V lies below:', 'so the chip knows the country on top'],
    'BRAIN': ['STM32F042K6U6: games, touch, USB', 'Two sockets for the tongues of the skin', 'Surge protection, pads for a programmer'],
    'SKIN': ['8 touch areas, both layers', '1,601 plated star holes'],
    **{f'FACE{k+1}': [f'25 LEDs, 5 x 5, 0.8 mm apart', f'LP5036, address 0x{0x30+k:02X}', f'shines up when {design.CITY[f]} is on top'] for k, f in enumerate(design.FACES)},
}
for b, lines in DESC.items():
    x, y, w, h = POS[b]
    for i, t in enumerate(lines): text(t, x + 3, y + 7.5 + i * 5.2, 1.6)
arrow(102, 80, 130, 80, both=True); text('spring pins', 104, 78, 1.4); text('on gold', 107, 85, 1.4)
arrow(202, 80, 230, 80, both=True); text('5 V, USB', 206, 78, 1.4)
arrow(302, 80, 330, 80, both=True); text('tongues', 307, 78, 1.4)
line([(266, 118), (266, 134)]); line([(72, 134), (354, 134)])
for x_ in (72, 166, 260, 354): arrow(x_, 134, x_, 150)
text('I2C, LED_EN, 5 V, 3.3 V', 176, 132, 1.5)
text(TI, 35, 30, 4.0, bold=True)
text(f'A globe of circuit boards. Touch it, and every star on the ceiling becomes the same small game.  (rev {design.REV}, {design.DATE})', 35, 37, 2.0)
notes = [
    'Not built, not tested. No warranty.',
    'Three boards: retro-skyscreen-1601 (lamp, flexible, round a steel bar), -skin (flexible, on the ball), -stand (1.6 mm, nine pieces).',
    'Nets that end in _SKIN are on the skin, nets that end in _ST on the stand. They meet in the sockets J1, J2 and at the spring pins J4.',
    'A pinhole turns the picture round: LED (i,j) shows the cell (4-i, 4-j) of the ceiling.',
]
for i, t in enumerate(notes): text(t, 35, 216 + i * 5.5, 1.6)
root = [S('kicad_sch'), [S('version'), S('20230121')], [S('generator'), S('eeschema')], [S('uuid'), root_uuid], [S('paper'), 'A3'],
        [S('title_block'), [S('title'), TI], [S('date'), design.DATE], [S('rev'), design.REV],
         [S('company'), 'haruka_apps'], [S('comment'), 1, 'Retro Board Jam 2026 entry - not built, not tested'], [S('comment'), 2, 'License: ' + design.LICENSE + ' (c) 2026 haruka_apps']],
        [S('lib_symbols')]] + items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]]]
open(OUT + PROJ + '.kicad_sch', 'w').write(dump(root) + '\n')
json.dump(records, open(OUT + 'symbol_records.json', 'w'), indent=1)
json.dump({'root': root_uuid}, open(OUT + 'root_uuid.json', 'w'))
print('sheets', len(SHEETS), 'symbols', len(records))
