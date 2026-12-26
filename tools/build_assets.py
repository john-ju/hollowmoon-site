"""Builds the site's art from the game's art pack: sprite crops, web fonts, share image.
Usage: python build_assets.py <path to Unity project's Assets/Resources/Art> <site folder>
Needs fonttools for the fonts (pip install fonttools)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio

ART, SITE = sys.argv[1], sys.argv[2]
OUT = os.path.join(SITE, 'assets')

def load(sheet):
    return pngio.read(os.path.join(ART, sheet + '.png'))

def crop(img, x, y, w, h):
    W, H, rows = img
    return w, h, [bytes(rows[y + j][(x * 4):(x + w) * 4]) for j in range(h)]

def save(name, img):
    w, h, rows = img
    pngio.write(os.path.join(OUT, name), w, h, rows)

# ---- sprites (native size; the page scales them with image-rendering: pixelated)
atlas = {}
for line in open(os.path.join(ART, 'atlas.txt')):
    p = line.split()
    if len(p) == 6:
        atlas[(p[0], p[3])] = (int(p[4]), int(p[5]), int(p[1]), int(p[2]))

SPRITES = {
    'rig': ('05/rig', 'active'), 'silo': ('05/outpost', 'silo_medium'), 'pad': ('05/outpost', 'pad'),
    'supply': ('05/outpost', 'supply'), 'gun': ('05/turrets', 'gun_2'), 'rail': ('05/turrets', 'siege_rail'),
    'dome': ('05/turrets', 'dome_2'), 'seeker': ('05/turrets', 'hunter_pack'),
    'kestrel': ('01/suits', 'kestrel'), 'mule': ('01/suits', 'mule'), 'forge': ('01/suits', 'forge'), 'vesper': ('01/suits', 'vesper'),
    'flint': ('01/suits', 'flint'), 'wasp': ('01/suits', 'wasp'), 'bastion': ('01/suits', 'bastion'), 'cairn': ('01/suits', 'cairn'),
    'brine': ('01/suits', 'brine'), 'coil': ('01/suits', 'coil'), 'wick': ('01/suits', 'wick'), 'spindle': ('01/suits', 'spindle'),
    'lance': ('01/suits', 'lance'), 'bloom': ('01/suits', 'bloom'), 'null': ('01/suits', 'null'), 'vigil': ('01/suits', 'vigil'),
    'mite': ('02/stalker', 'lit_1'), 'brood': ('02/brood', 'lit_1'), 'spitter': ('02/spitter', 'lit_1'),
    'charger': ('02/charger', 'lit_1'), 'nest': ('02/nest', 'lit_3'), 'elite': ('02/elite', 'lit_1'), 'queen': ('02/queen', 'lit_1'),
    'meteor_small': ('07/small', '1'), 'meteor_medium': ('07/medium', '1'), 'meteor_large': ('07/large', '1'),
    'streaker': ('07/streaker', '1'),
    'moon': ('06/planets', 'hollow_moon'), 'cinder': ('06/planets', 'cinder'),
    'rime': ('06/planets', 'rime'), 'tempest': ('06/planets', 'tempest'),
}
sheets = {}
for name, (sheet, fid) in SPRITES.items():
    if sheet not in sheets: sheets[sheet] = load(sheet)
    x, y, w, h = atlas[(sheet, fid)]
    save('sprites/%s.png' % name, crop(sheets[sheet], x, y, w, h))
# the sky art has the moon's surface painted along the bottom: keep only the rows above it
sw, sh, srows = load('06/hollow_moon_sky')
def busy(row): return sum(1 for x in range(sw) if row[x * 4 + 3] > 127 and row[x * 4] > 0x60) > sw // 6
cut = next((y for y in range(sh) if busy(srows[y])), sh)
print('sky rows kept:', cut, 'of', sh)
save('sprites/stars.png', (sw, cut, srows[:cut]))
for name, sheet in (('ground', '06/hollow_moon_ground'), ('logo', '09/logo')):
    save('sprites/%s.png' % name, load(sheet))

# ---- share image, 1200x630: logo over a starfield with the moon surface along the bottom
BG, GROUND, BONE, DIM = (0x16, 0x13, 0x20), (0x2B, 0x26, 0x38), (0xF2, 0xE8, 0xD1), (0x6B, 0x63, 0x80)
W, H = 1200, 630
px = [[BG] * W for _ in range(H)]
rnd = random.Random(7)
for _ in range(90):
    x, y, c = rnd.randrange(W // 6) * 6, rnd.randrange((H - 120) // 6) * 6, rnd.choice((DIM, DIM, BONE))
    for j in range(6):
        for i in range(6): px[y + j][x + i] = c

def blit(img, ox, oy, k):
    w, h, rows = img
    for y in range(h):
        for x in range(w):
            r, g, b, a = rows[y][x * 4:x * 4 + 4]
            if a < 128: continue
            for j in range(k):
                yy = oy + y * k + j
                if 0 <= yy < H:
                    for i in range(k):
                        xx = ox + x * k + i
                        if 0 <= xx < W: px[yy][xx] = (r, g, b)

ground = load('06/hollow_moon_ground')
for gx in range(0, W, ground[0] * 6): blit(ground, gx, H - ground[1] * 6, 6)
logo = load('09/logo')
blit(logo, (W - logo[0] * 6) // 2, 110, 6)
x, y, w, h = atlas[('05/rig', 'active')]
blit(crop(sheets['05/rig'], x, y, w, h), (W - w * 3) // 2, H - ground[1] * 6 - h * 3 + 18, 3)
pngio.write(os.path.join(OUT, 'og.png'), W, H, [bytes(v for p in row for v in p) + b'' for row in
            [[(r, g, b, 255) for (r, g, b) in row] for row in px]] if False else
            [bytes(v for (r, g, b) in row for v in (r, g, b, 255)) for row in px])

# ---- fonts: every lit pixel of the game's bitmap fonts becomes a square in a real font
try:
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
except ImportError:
    print('fonttools missing: fonts not rebuilt'); sys.exit(0)

DOLLAR = ["..X..", ".XXXX", "X.X..", ".XXX.", "..X.X", "XXXX.", "..X.."]

def build(sheet, cw, ch, cols, chars, family, fname, space, extra=None):
    w, h, rows = load(sheet)
    unit = 100
    glyphs, advance, cmap, order = {}, {}, {}, ['.notdef', 'space']
    def bitmap(i):
        cx, cy = i % cols * cw, i // cols * ch
        return [[rows[cy + y][(cx + x) * 4 + 3] > 127 for x in range(cw)] for y in range(ch)]
    def make(bits):
        pen = TTGlyphPen(None)
        width = 0
        for y, row in enumerate(bits):
            x = 0
            while x < len(row):
                if row[x]:
                    x0 = x
                    while x < len(row) and row[x]: x += 1
                    top, bot = (ch - y) * unit, (ch - y - 1) * unit
                    pen.moveTo((x0 * unit, bot)); pen.lineTo((x0 * unit, top))
                    pen.lineTo((x * unit, top)); pen.lineTo((x * unit, bot)); pen.closePath()
                    width = max(width, x)
                else: x += 1
        return pen.glyph(), width
    empty = TTGlyphPen(None).glyph()
    glyphs['.notdef'], advance['.notdef'] = empty, space * unit
    glyphs['space'], advance['space'] = TTGlyphPen(None).glyph(), space * unit
    cmap[32] = 'space'; cmap[0xA0] = 'space'
    items = [(c, bitmap(i)) for i, c in enumerate(chars)]
    for c, art in (extra or {}).items():
        items.append((c, [[ch_ == 'X' for ch_ in r.ljust(cw, '.')] for r in art] + [[False] * cw] * (ch - len(art))))
    for c, bits in items:
        name = 'g%04X' % ord(c)
        g, width = make(bits)
        glyphs[name], advance[name] = g, (width + 1) * unit
        order.append(name)
        cmap[ord(c)] = name
        if c.isalpha() and c != 'x': cmap[ord(c.lower())] = name   # the fonts are capitals only
        if c == 'x': cmap[0xD7] = name                             # the multiplication sign
    if 'x' in chars and 'X' in chars: pass
    fb = FontBuilder(ch * unit, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({n: (advance[n], 0) for n in order})
    fb.setupHorizontalHeader(ascent=ch * unit, descent=0)
    fb.setupNameTable({'familyName': family, 'styleName': 'Regular'})
    fb.setupOS2(sTypoAscender=ch * unit, sTypoDescender=0, usWinAscent=ch * unit, usWinDescent=0)
    fb.setupPost()
    fb.font.flavor = 'woff'
    fb.save(os.path.join(OUT, 'fonts', fname))

SMALL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,:;!?+-x/%()'\""
build('09/font', 6, 8, 13, SMALL, 'Hollow Moon Text', 'hm-text.woff', 4, {'$': DOLLAR})
build('09/title_font', 10, 14, 12, "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 'Hollow Moon Title', 'hm-title.woff', 5)
print('assets built')
