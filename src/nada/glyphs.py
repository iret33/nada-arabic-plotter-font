"""The drawings.

Arabic is written from the right, so letters are drawn here in the same sense:
u = distance LEFT of the glyph's right edge, y = height above the baseline.
glyph() turns that into ordinary x coordinates. Every letter that joins on the
right starts at u=0, y=0; every letter that joins on the left ends at u=adv,
y=0. That is the whole joining contract, and tests/ checks it.

Order of the strokes is the order the pen draws them: the body that carries the
baseline first, then teeth and stems, then dots. Dots are stored as positions,
so their shape (small square, dash) can be chosen when the font is built.
"""

from .geometry import RADIUS, rounded, transform

R = RADIUS
ASC = 740      # alef, lam, tah
TOOTH = 230    # beh, seen, yeh teeth
LOOP = 300     # waw, feh, qaf
DESC = -190    # noon, seen, lam bowls
DEEP = -300    # ain, hah bowls, meem tail
SB = 65        # side bearing where a letter does not join
DOT = 50       # width of a dot
GAP = 112      # distance between the centres of two dots

GLYPHS = {}


class Glyph:
    def __init__(self, name, adv, strokes, dots, top, bottom):
        self.name, self.adv = name, adv
        self.strokes, self.dots = strokes, dots
        self.top, self.bottom = top, bottom  # anchors for harakat, (x, y)


def glyph(name, adv, strokes, dots=(), top=None, bottom=None):
    """strokes: lists of (u, y[, r]); a trailing True closes the stroke."""
    paths = []
    for s in strokes:
        s = list(s)
        closed = s[-1] is True
        if closed:
            s.pop()
        paths.append(rounded([(adv - p[0], *p[1:]) for p in s], closed))
    ys = [p[1] for s in strokes for p in s if p is not True]
    for _, y in dots:
        ys += [y - DOT, y + DOT]
    mid = adv / 2
    tu, ty = top or (mid, None)
    bu, by = bottom or (mid, None)
    GLYPHS[name] = Glyph(
        name, adv, paths, [(adv - u, y) for u, y in dots],
        (adv - tu, max(ys + [TOOTH]) if ty is None else ty),
        (adv - bu, min(ys + [0]) if by is None else by),
    )


def dots(n, u, y, below=False):
    if n == 0:
        return []
    if n == 1:
        return [(u, y)]
    pair = [(u - GAP / 2, y), (u + GAP / 2, y)]
    if n == 2:
        return pair
    return pair + [(u, y - 105 if below else y + 105)]


ABOVE = 130    # from the top of a body to the centre of a dot
BELOW = 125


# Each pair after the starting point is a line, each sextuple a cubic.
# Coordinates increase to the left. Lean the nib without moving the joins.
def ink(families, form, width, body, *details, dot=(0,0)):
    paths = []
    for stroke in (body, *details):
        path = []
        for segment in stroke.split('/'):
            pts = list(map(int, segment.split()))
            assert len(pts) in (2, 6)
            cmd = ['M' if not path else 'C' if len(pts)==6 else 'L']
            for u,y in zip(pts[::2],pts[1::2]):
                cmd.extend((width-u+round(.14*y), y))
            path.append(tuple(cmd))
        paths.append(path)
    for key in families.split():
        family, _, count = key.partition(':')
        n = int(count or 0)
        u,y = dot
        if n < 0:
            y = -145 if y >= 0 else y
        spots = dots(abs(n),width-u+round(.14*y),y,n<0)
        heights = [v for p in paths for c in p for v in c[2::2]]
        heights.extend(b+offset for a,b in spots for offset in (-35,35))
        name = family + ('.'+form if form else '')
        GLYPHS[name] = Glyph(name,width,paths,spots,(width//2,max(heights)),(width//2,min(heights)))

for family,h in [('alef',740),('aleftall',740),('alefshort',600)]:
    ink(family,'isol',193,f'126 {h}/103 475 73 161 91 0')
    ink(family,'fina',200,f'0 0/156 -5 72 251 145 {h}')

b = 'beh:-1 teh:2 theh:3 peh:-3 behDotless'
for linked in (False, True):
    f = 'medi' if linked else 'init'
    end = 'fina' if linked else 'isol'
    start = '0 0/86 0 102 84 110 168/' if linked else '104 207/'
    ink(b+' noon:1 yeh:-2',f,246,start+'98 25 128 -4 246 0',dot=(115,303))
    ink(b,end,665,start+'86 -88 562 -41 600 160',dot=(340,177))
    bowl = '78 -258 558 -256 477 92'
    ink('noon:1 noonghunna',end,565,start+bowl,dot=(305,125))
    ya = ('0 0/170 8 347 172 351 70/355 8 81 16 93 -92/' if linked else
          '107 205/204 346 396 189 282 119/208 75 60 37 91 -87/')
    ink('yeh:-2 alefmaksura',end,628,ya+'137 -277 583 -188 545 84',dot=(338,-324))
    tail = '0 0/53 0 88 6 119 45/155 -94 246 -171 401 -187' if linked else '109 225/53 55 130 -120 360 -209'
    ink('reh zain:1 jeh:3',end,454,tail,dot=(148,349 if not linked else 203))
    dal = '0 0/86 0 122 30 151 93/175 -17 258 -19 390 48' if linked else '120 348/46 89 50 -58 372 38'
    ink('dal thal:1',end,451,dal,*(['119 332/141 218 147 153 151 93'] if linked else []),dot=(216,438))
    ring = '88 25/309 -7 279 297 158 240/78 204 70 100 88 25/'
    lead = '0 0/42 0 68 9 88 25/' if linked else '88 25/'
    loop = lead+ring.split('/',1)[1]
    ink('waw',end,428,loop+'110 -86 222 -167 375 -193')
    ink('qaf:2',end,610,loop+'147 -251 612 -192 529 110',dot=(182,364))
    ink('feh:1 veh:3',end,723,loop+'159 -48 622 -25 657 163',dot=(185,364))
    ink('feh:1 veh:3 qaf:2',f,357,loop+'146 -9 270 0 357 0',dot=(185,364))
    teeth = start+'148 7 199 4 248 151/270 4 339 -4 390 182/'
    oval = start+'95 -61 328 345 477 256/603 181 433 -12 174 26/231 1 443 4 539 60/'
    for family,base,x,dx in [('seen sheen:3',teeth,390,253),('sad dad:1',oval,539,370)]:
        ink(family,f,x+122,base+f'{x} 36 {x+45} 0 {x+122} 0',dot=(dx,385))
        ink(family,end,x+470,base+f'{x-12} -256 {x+445} -253 {x+393} 84',dot=(dx,385))
    # Tall stroke added after the oval.
    stem = '197 657/174 447 175 149 157 48'
    tah = ('0 0/72 0 121 28 157 48/' if linked else '157 48/')+'233 157 408 331 499 246/593 121 320 38 93 12/'
    ink('tah zah:1',f,613,tah+'228 -24 477 0 613 0',stem,dot=(398,412))
    ink('tah zah:1',end,614,tah+'228 -24 466 3 556 30',stem,dot=(398,412))
    hook = ('0 0/122 0 278 136 404 187/' if linked else '404 187/')
    crest = '404 187/270 166 199 316 77 218'
    ink('hah khah:1 jeem:-1 tcheh:-3',f,494,hook+'297 154 165 67 204 26/238 -10 382 0 494 0',crest,dot=(239,394))
    ink('hah khah:1 jeem:-1 tcheh:-3',end,636,hook+'-98 77 12 -404 574 -222',crest,dot=(267,398))
    eye = ('0 0/154 6 367 225 277 244/217 257 113 220 76 174/116 90 212 34 278 24/' if linked else
           '117 302/253 389 419 94 151 94/194 122 273 165 338 199/')
    ink('ain ghain:1',f,421,eye+'211 126 154 -1 421 0' if not linked else eye+'329 4 370 0 421 0',dot=(217,443))
    ink('ain ghain:1',end,606,eye+'56 160 -86 -388 554 -241',dot=(211,443))
    shaft = '151 740/119 462 93 157 110 0'
    entry = '0 0/55 0 85 10 110 0' if linked else shaft
    extra = [shaft] if linked else []
    ink('lam',f,275,entry+'/136 -8 219 0 275 0',*extra)
    ink('lam',end,562,entry+'/'+bowl,*extra)
    ink('lamalef',end,501,('0 0/40 0 63 -8 95 -11/226 -10 340 16 395 65/' if linked else '95 -11/226 -10 340 16 395 65/')+
        '291 249 188 457 108 639','416 710/393 420 372 106 95 -11')
    kaf = ('0 0/104 2 143 115 207 218/' if linked else '207 218/')+'292 350 450 475 526 524'
    foot = '207 218/6 7 136 -7 575 0'
    ink('kaf',f,575,kaf,foot)
    ink('keheh',end,636,kaf,foot)
    ink('gaf',f,575,kaf,foot,'323 459/518 608')
    ink('gaf',end,636,kaf,foot,'323 459/518 608')
    ink('kaf',end,650,entry+'/161 -50 558 -18 581 141',*extra,
        '265 315/400 231 372 240 292 212/257 171 362 140 414 170')
    m = ('0 0/111 0 143 186 225 144/' if linked else '225 144/')+'310 103 243 -53 151 -27/33 6 153 191 225 144/'
    ink('meem',f,373,m+'259 110 230 -1 373 0')
    ink('meem',end,431,m+'256 -20 335 -134 364 -329')
    eh = ('0 0/130 0 111 210 130 316/365 137 375 -14 184 31/141 51 124 95 117 139' if linked else
          '173 311/49 175 32 3 173 8/362 16 285 207 173 311')
    ink('heh tehmarbuta:2',end,374,eh,dot=(193,430))

ink('heh','init',478,'160 352/425 220 468 26 244 39/44 50 63 271 194 204/355 121 21 -3 478 0')
ink('heh','medi',373,'0 0/129 0 279 329 289 154/299 -15 138 -225 105 -120/76 -33 232 0 373 0')
ink('hamza','',335,'98 301/261 365 319 158 148 158/206 172 260 148 285 111')
ink('tatweel','',200,'0 0/200 0')

# ---------------------------------------------------------------- figures
FIG = 500


def fig(name, strokes, d=(), adv=350):
    glyph(name, adv, strokes, d)


fig("zero.ar", [[(175, 185, 35), (225, 185, 35), (225, 285, 35), (125, 285, 35), (125, 185, 35), True]], adv=350)
fig("one.ar", [[(175, FIG), (175, 0)]])
fig("two.ar", [[(75, FIG), (75, 350), (270, 350)], [(270, FIG), (270, 0)]])
fig("three.ar", [[(65, FIG), (65, 350), (285, 350)], [(175, FIG), (175, 350)], [(285, FIG), (285, 0)]])
fig("four.ar", [[(80, FIG), (265, FIG), (265, 0), (70, 0)], [(115, 260), (265, 260)]])
fig("five.ar", [[(175, 60, 90), (280, 60, 90), (280, 420, 90), (70, 420, 90), (70, 60, 90), True]])
fig("six.ar", [[(275, FIG), (90, FIG), (90, 0)]])
fig("seven.ar", [[(290, FIG), (175, 0, 40), (60, FIG)]])
fig("eight.ar", [[(290, 0), (175, FIG, 40), (60, 0)]])
fig("nine.ar", [[(85, 260), (270, 260), (270, FIG), (85, FIG), (85, 0)]])
fig("four.fa", [[(80, FIG), (265, FIG), (265, 0)], [(80, 320), (265, 320)]])
fig("five.fa", [[(240, 435), (300, 300), (300, 0), (175, 80, 30), (50, 0), (50, 300), (175, FIG, 60), True]])
fig("six.fa", [[(95, FIG), (265, FIG), (265, 290), (85, 290, 20), (250, 0)]])


def ltr(name, adv, strokes, d=()):
    """Same, but drawn left to right: x measured from the left edge."""
    glyph(name, adv, [[p if p is True else (adv - p[0], *p[1:]) for p in s] for s in strokes], [(adv - x, y) for x, y in d])


ltr("zero", 360, [[(180, 0), (290, 0), (290, FIG), (70, FIG), (70, 0), True]])
ltr("one", 360, [[(110, 420), (200, FIG, 30), (200, 0)]])
ltr("two", 360, [[(70, FIG), (290, FIG), (290, 260), (70, 260), (70, 0, 0), (290, 0)]])
ltr("three", 360, [[(70, FIG), (290, FIG), (290, 0), (70, 0)], [(110, 260), (290, 260)]])
ltr("four", 360, [[(80, FIG), (80, 160), (310, 160)], [(240, 330), (240, 0)]])
ltr("five", 360, [[(290, FIG), (70, FIG, 0), (70, 280, 0), (290, 280), (290, 0), (70, 0)]])
ltr("six", 360, [[(280, FIG), (70, FIG), (70, 0), (290, 0), (290, 270), (70, 270)]])
ltr("seven", 360, [[(70, FIG), (290, FIG), (150, 0)]])
ltr("eight", 360, [[(180, 0), (290, 0), (290, FIG), (70, FIG), (70, 0), True], [(70, 260), (290, 260)]])
ltr("nine", 360, [[(290, 230), (70, 230), (70, FIG), (290, FIG), (290, 0), (80, 0)]])

# ---------------------------------------------------------------- punctuation
LOW = DOT / 2
glyph("space", 230, [])
glyph("period", 170, [], [(85, LOW)])
glyph("comma.ar", 200, [[(65, 170), (130, 110, 40), (130, 5, 30), (70, 5)]])
glyph("semicolon.ar", 200, [[(65, 330), (130, 270, 40), (130, 165, 30), (70, 165)]], [(105, LOW)])
glyph("question.ar", 340, [[(70, 390), (70, FIG), (270, FIG), (270, 270), (170, 270), (170, 140)]], [(170, LOW)])
glyph("exclam", 170, [[(85, ASC - 100), (85, 140)]], [(85, LOW)])
glyph("colon", 170, [], [(85, LOW), (85, 250)])
glyph("ellipsis", 410, [], [(85, LOW), (205, LOW), (325, LOW)])
glyph("hyphen", 320, [[(60, 200), (260, 200)]])
glyph("endash", 480, [[(60, 200), (420, 200)]])
glyph("underscore", 400, [[(0, -120), (400, -120)]])
ltr("comma", 170, [[(100, 40, 20), (100, -30, 20), (55, -90)]])
ltr("semicolon", 170, [[(100, 40, 20), (100, -30, 20), (55, -90)]], [(90, 250)])
ltr("question", 340, [[(70, 390), (70, FIG), (270, FIG), (270, 270), (170, 270), (170, 140)]], [(170, LOW)])
ltr("parenleft", 220, [[(165, 700), (70, 600), (70, -20), (165, -120)]])
ltr("parenright", 220, [[(55, 700), (150, 600), (150, -20), (55, -120)]])
ltr("bracketleft", 220, [[(165, 700), (70, 700), (70, -120), (165, -120)]])
ltr("bracketright", 220, [[(55, 700), (150, 700), (150, -120), (55, -120)]])
ltr("guillemotleft", 360, [[(170, 360), (60, 200, 20), (170, 40)], [(300, 360), (190, 200, 20), (300, 40)]])
ltr("guillemotright", 360, [[(60, 360), (170, 200, 20), (60, 40)], [(190, 360), (300, 200, 20), (190, 40)]])
ltr("quotedbl", 230, [[(70, ASC), (70, 580)], [(160, ASC), (160, 580)]])
ltr("quotesingle", 140, [[(70, ASC), (70, 580)]])
ltr("slash", 340, [[(50, -80), (290, ASC)]])
ltr("backslash", 340, [[(50, ASC), (290, -80)]])
ltr("plus", 380, [[(70, 230), (310, 230)], [(190, 350), (190, 110)]])
ltr("minus", 380, [[(70, 230), (310, 230)]])
ltr("multiply", 380, [[(95, 325), (285, 135)], [(285, 325), (95, 135)]])
ltr("equal", 380, [[(70, 290), (310, 290)], [(70, 170), (310, 170)]])
ltr("asterisk", 320, [[(160, 660), (160, 440)], [(65, 605), (255, 495)], [(255, 605), (65, 495)]])
ltr("percent", 480, [[(90, 0), (390, FIG)], [(120, 400, 40), (170, 400, 40), (170, FIG, 40), (70, FIG, 40), (70, 400, 40), True],
                     [(360, 0, 40), (410, 0, 40), (410, 100, 40), (310, 100, 40), (310, 0, 40), True]])
glyph("percent.ar", 480, [[(390, 0), (90, FIG)]], [(355, 420), (125, 80)])
glyph("decimal.ar", 200, [[(60, 130), (130, -60)]])
glyph("thousands.ar", 170, [[(65, 620), (110, 560, 30), (75, 490)]])

# ---------------------------------------------------------------- harakat
# Marks are drawn around x=0. Marks above sit on y=0, marks below hang from it.
CLEAR = 65     # from the letter to its mark, and between stacked marks
MARKS = {}


class Mark:
    def __init__(self, name, strokes, below):
        self.name, self.strokes, self.below = name, strokes, below
        ys = [v for p in strokes for c in p for v in c[2::2]]
        xs = [v for p in strokes for c in p for v in c[1::2]]
        self.height = max(ys) - min(ys)
        self.width = max(xs) - min(xs)


def mark(name, *strokes, below=False):
    out = []
    for s in strokes:
        s = list(s)
        closed = s[-1] is True
        if closed:
            s.pop()
        out.append(rounded(s, closed, 28))
    MARKS[name] = Mark(name, out, below)


def _damma(dx):
    return [(50 + dx, 55), (-30 + dx, 55), (-30 + dx, 145), (50 + dx, 145), (50 + dx, 0, 40), (-45 + dx, 0)]


mark("fatha", [(-75, 0), (75, 45)])
mark("fathatan", [(-75, 0), (75, 45)], [(-75, 75), (75, 120)])
mark("damma", _damma(0))
mark("dammatan", _damma(75), _damma(-75))
mark("sukun", [(0, 0), (45, 0), (45, 90), (-45, 90), (-45, 0), True])
mark("shadda", [(-74, 105), (-74, 0), (74, 0), (74, 105)], [(0, 90), (0, 0)])
mark("alefabove", [(0, 0), (0, 160)])
mark("maddah", [(-120, 5), (-85, 60, 40), (75, 5, 40), (120, 60)])
mark("hamzaabove", [(45, 120), (-40, 120), (-40, 0)], [(70, 0), (-75, 0)])
mark("wasla", [(-25, 0), (75, 0), (75, 90), (-25, 90), (-25, 0, 0), (-95, 0), (-95, 60)])
mark("kasra", [(-75, -45), (75, 0)], below=True)
mark("kasratan", [(-75, -45), (75, 0)], [(-75, -120), (75, -75)], below=True)
mark("hamzabelow", [(45, 0), (-40, 0), (-40, -120)], [(70, -120), (-75, -120)], below=True)


def composite(name, base, mk, height=None):
    """Bake a mark into a letter: alef with hamza, waw with hamza..."""
    g, m = GLYPHS[base], MARKS[mk]
    x, y = g.bottom if m.below else g.top
    if name.startswith("lamalef"):
        x = g.adv - 350
    y += -CLEAR if m.below else CLEAR
    n = Glyph(name, g.adv, g.strokes + [transform(p, e=x, f=y) for p in m.strokes], list(g.dots), g.top, g.bottom)
    if m.below:
        n.bottom = (g.bottom[0], y - m.height)
    else:
        n.top = (g.top[0], y + m.height)
    GLYPHS[name] = n


for f, src in (("isol", "alefmaksura"), ("fina", "alefmaksura"), ("init", "behDotless"), ("medi", "behDotless")):
    composite(f"yehhamza.{f}", f"{src}.{f}", "hamzaabove")
for f in ("isol", "fina"):
    composite(f"alefhamza.{f}", f"alefshort.{f}", "hamzaabove")
    composite(f"alefmadda.{f}", f"alefshort.{f}", "maddah")
    composite(f"alefwasla.{f}", f"alefshort.{f}", "wasla")
    composite(f"alefhamzabelow.{f}", f"aleftall.{f}", "hamzabelow")
    composite(f"wawhamza.{f}", f"waw.{f}", "hamzaabove")
    composite(f"lamalefhamza.{f}", f"lamalef.{f}", "hamzaabove")
    composite(f"lamalefmadda.{f}", f"lamalef.{f}", "maddah")
    composite(f"lamalefwasla.{f}", f"lamalef.{f}", "wasla")
    composite(f"lamalefhamzabelow.{f}", f"lamalef.{f}", "hamzabelow")

for g in GLYPHS.values():
    # (lam, alef) positions for marks above and below the ligature; None elsewhere
    g.arms = g.feet = None
for n in [n for n in GLYPHS if n.startswith("lamalef")]:
    g = GLYPHS[n]
    lam = (g.adv - (85 if n.endswith("fina") else 80), ASC)
    g.arms = (lam, (g.adv - 350, g.top[1]))
    g.feet = ((g.adv - 80, 0), (g.adv - 350, g.bottom[1]))
del GLYPHS["alefshort.isol"], GLYPHS["alefshort.fina"], GLYPHS["aleftall.isol"], GLYPHS["aleftall.fina"]
