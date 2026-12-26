"""The drawings.

Arabic is written from the right, so letters are drawn here in the same sense:
u = distance LEFT of the glyph's right edge, y = height above the baseline.
glyph() turns that into ordinary x coordinates. Every letter that joins on the
right starts at u=0, y=0; every letter that joins on the left ends at u=adv,
y=0. That is the whole joining contract, and tests/ checks it.

Order of the strokes is the order the pen draws them: the body that carries the
baseline first, then teeth and stems, then dots. Dots are stored as positions,
so their shape (pen, square, dash) can be chosen when the font is built.
"""

from .geometry import rounded, transform

ASC = 586      # height of isolated alef
TOOTH = 230    # beh, seen, yeh teeth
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
    pair = [(u - GAP / 2, y - 11), (u + GAP / 2, y + 11)]
    if n == 2:
        return pair
    return pair + [(u, y - 105 if below else y + 105)]




# Each pair after the starting point is a line, each sextuple a cubic.
# Coordinates increase to the left. The slant belongs to each stroke.
def ink(families, form, width, body, *details, dot=(0,0)):
    # Lift the entry and let the finishing stroke fall. A medial glyph
    # must meet its neighbours at both ends, so it has its own drawn dip.
    def point(u, y):
        if form == 'init':
            y += round((width - u) * .20)
        elif form == 'fina':
            y -= round(u * .16)
        elif form == 'isol' and not families.startswith('alef'):
            y += round((width / 2 - u) * .13)
        upright = families.startswith(("lam", "article", "alef", "kaf", "tah"))
        lean = .05 if upright and y > 0 else .115
        return width - u + round(lean * y), y

    paths = []
    for stroke in (body, *details):
        path = []
        for segment in stroke.split('/'):
            pts = list(map(int, segment.split()))
            assert len(pts) in (2, 6)
            cmd = ['M' if not path else 'C' if len(pts)==6 else 'L']
            for u,y in zip(pts[::2],pts[1::2]):
                cmd.extend(point(u, y))
            path.append(tuple(cmd))
        paths.append(path)
    for key in families.split():
        family, _, count = key.partition(':')
        n = int(count or 0)
        u,y = dot
        if n < 0:
            y = -145 if y >= 0 else y
        spots = dots(abs(n),*point(u,y),n<0)
        heights = [v for p in paths for c in p for v in c[2::2]]
        heights.extend(b+offset for a,b in spots for offset in (-35,35))
        name = family + ('.'+form if form else '')
        GLYPHS[name] = Glyph(name,width,paths,spots,(width//2,max(heights)),(width//2,min(heights)))

# The hand changes direction at the tops of the teeth. Keep the turns
# asymmetric and let the baseline dip under the weight of each bowl.
for family, h in [('alef', ASC), ('aleftall', ASC), ('alefshort', 462)]:
    ink(family, 'isol', 179, f'59 {h}/108 413 103 103 131 0')
    ink(family, 'fina', 205, f'0 0/133 -9 110 79 110 246/110 362 105 {h-49} 66 {h-12}')

b = 'beh:-1 teh:2 theh:3 peh:-3 behDotless'
teeth = b + ' noon:1 yeh:-2'
ink(teeth, 'init', 232, '67 190/49 34 105 -22 232 0', dot=(93,320))
ink(teeth, 'medi', 216, '0 0/70 5 91 53 110 120/119 19 145 -9 216 0', dot=(101,253))
ink('high_'+teeth.replace(' ', ' high_'), 'medi', 253,
    '0 0/111 11 111 105 119 198/154 66 121 -10 253 0', dot=(114,322))
ink('lam', 'init', 261, '58 595/109 271 65 42 152 10/181 -1 224 -3 261 0')
ink('article_lam', 'init', 218, '75 485/111 317 92 69 136 22/157 0 184 -3 218 0')
ink('lam', 'medi', 213, '0 0/43 3 81 12 105 42/116 7 147 -9 213 0',
    '58 575/101 305 118 141 105 42')
ink('lam', 'isol', 536, '55 613/89 341 66 76 171 -68/290 -230 532 -114 462 90')
ink('lam', 'fina', 518, '0 0/36 2 74 25 101 52/151 -241 512 -149 444 80',
    '47 550/97 264 86 143 101 52')

for linked in (False, True):
    f = 'medi' if linked else 'init'
    end = 'fina' if linked else 'isol'
    start = '0 0/60 6 79 40 106 113/' if linked else '74 179/'
    ink(b, end, 671, start+'96 -105 535 -36 607 125', dot=(323,169))
    ink('noon:1 noonghunna', end, 512, start+'101 -237 462 -118 439 70', dot=(285,124))
    ya = ('0 0/103 10 276 142 319 68/358 -1 73 -5 77 -94/' if linked else
          '76 205/144 354 379 213 265 140/168 76 22 49 92 -96/')
    ink('yeh:-2 alefmaksura', end, 646, ya+'181 -281 540 -120 580 50', dot=(311,-302))
    tail = ('0 0/54 5 96 22 113 63/147 -126 310 -197 425 -128' if linked else
            '67 141/85 -62 245 -195 386 -123')
    ink('reh zain:1 jeh:3', end, 463 if linked else 426, tail, dot=(126,226 if linked else 286))
    if linked:
        ink('dal thal:1', end, 417, '0 0/65 5 96 32 125 66/141 -47 305 -9 363 64',
            '85 281/109 181 119 126 125 66', dot=(169,377))
    else:
        ink('dal thal:1', end, 387, '189 303/7 120 -30 -53 328 48', dot=(202,415))

    # Start at the foot of the loop and carry the fall straight into the tail.
    lead = '0 0/40 4 65 14 76 30/' if linked else '76 30/'
    loop = lead+'294 53 233 284 125 191/87 158 78 85 76 30/'
    ink('waw', end, 478, loop+'109 -111 293 -178 417 -132')
    ink('qaf:2', end, 603, loop+'141 -201 512 -177 540 78', dot=(166,320))
    ink('feh:1 veh:3', end, 696, loop+'157 -61 557 -6 636 123', dot=(162,326))
    ink('feh:1 veh:3 qaf:2', f, 307, loop+'113 -10 217 -8 307 0', dot=(156,328))

    seen = start+'111 0 190 12 232 102/248 -3 326 -9 368 148/'
    oval = start+'107 -79 301 292 459 195/557 135 401 6 167 32/241 -4 449 1 514 69/'
    for family, base, x, dx, dy in [('seen sheen:3',seen,368,215,268), ('sad dad:1',oval,514,340,337)]:
        ink(family, f, x+127, base+f'{x+17} 29 {x+48} -9 {x+127} 0', dot=(dx,dy))
        ink(family, end, x+466, base+f'{x+10} -188 {x+353} -205 {x+408} 49', dot=(dx,dy))

    stem = '90 545/139 316 153 168 145 59'
    tah = ('0 0/64 6 99 22 145 59/' if linked else '145 59/')+'275 207 407 286 472 191/531 104 336 13 90 21/'
    ink('tah zah:1', f, 550, tah+'184 -9 441 -12 550 0', stem, dot=(349,349))
    ink('tah zah:1', end, 596, tah+'185 -16 424 -11 544 41', stem, dot=(349,349))
    crest = '66 181/144 265 268 145 411 159'
    hook = '0 0/123 9 277 125 411 159/' if linked else crest+'/'
    detail = [crest] if linked else []
    ink('hah khah:1 jeem:-1 tcheh:-3', f, 466, hook+'268 129 156 60 197 21/226 -6 341 -12 466 0',
        *detail, dot=(198,338))
    ink('hah khah:1 jeem:-1 tcheh:-3', end, 607, hook+'-137 63 66 -386 570 -162',
        *detail, dot=(217,338))
    eye = ('0 0/131 12 361 192 277 212/206 226 107 189 69 155/112 80 206 42 284 29/' if linked else
           '91 231/176 346 351 100 128 93/208 83 226 130 336 158/')
    ink('ain ghain:1', f, 397, eye+('325 5 358 -4 397 0' if linked else '187 93 111 -24 397 0'), dot=(196,356))
    ink('ain ghain:1', end, 615, eye+('37 -74 102 -339 580 -161' if linked else '16 66 5 -362 580 -161'),
        dot=(195,360))

    crossed = '0 0/52 4 73 -2 90 -8/' if linked else '90 -8/'
    ink('lamalef', end, 483, crossed+'169 -26 365 5 373 58/383 125 182 303 67 502',
        '360 590/375 378 347 126 90 -8')
    kaf = '0 0/57 7 116 111 108 218/' if linked else '108 218/'
    arm = '456 464/264 378 164 269 108 218'
    foot = '198 162 290 60 288 41/323 8 413 -7 487 0'
    ink('kaf', f, 487, kaf+foot if linked else arm+'/'+foot, *([arm] if linked else []))
    ink('keheh', end, 542, kaf+foot, arm)
    ink('gaf', f, 487, kaf+foot, arm, '275 480/455 568')
    ink('gaf', end, 542, kaf+foot, arm, '275 480/455 568')
    upright = '70 559/105 365 89 144 120 37'
    entry = '0 0/56 4 87 21 120 37' if linked else upright
    ink('kaf', end, 581, entry+'/175 -59 487 0 518 133', *([upright] if linked else []),
        '234 283/372 213 362 211 277 185/236 171 301 128 394 166')

    # The loop of meem tucks below the writing line before the pen lifts.
    head = '0 0/51 3 86 28 98 56/' if linked else '98 56/'
    m = head+'142 136 243 151 241 46/242 -59 53 -29 98 56'
    ink('meem', f, 332, m, '241 46/244 6 269 -5 332 0')
    ink('meem', end, 401, m, '241 46/309 132 351 90 320 -49/300 -167 297 -240 354 -338')
    eh = ('0 0/111 10 129 154 109 268/367 155 312 -32 154 25/119 40 109 79 116 123' if linked else
          '130 244/50 156 26 -11 147 9/311 35 286 176 130 244')
    ink('heh tehmarbuta:2', end, 339, eh, dot=(170,378))

ink('heh', 'init', 456, '137 305/417 172 398 24 202 45/44 62 56 230 183 183/345 123 27 -34 456 0')
ink('heh', 'medi', 357, '0 0/127 12 289 270 283 125/278 3 146 -199 101 -100/74 -41 199 -14 357 0')
ink('small_meem', 'medi', 293, '0 0/86 10 118 145 180 88/231 41 128 -82 82 -10/56 32 119 94 180 88/190 3 206 -14 293 0')
ink('loop_heh', 'fina', 349, '0 0/129 12 113 268 201 208/325 123 240 -18 152 25/94 56 104 198 123 281')
ink('short_reh', 'fina', 388, '0 0/48 3 79 27 95 72/94 -108 234 -135 362 -72')
ink('hamza', '', 305, '88 240/219 329 298 134 141 143/189 101 220 85 278 79')
ink('tatweel', '', 200, '0 0/200 0')

# ---------------------------------------------------------------- figures
FIG = 500


def fig(name, strokes, d=(), adv=350):
    glyph(name, adv, strokes, d)


ink('zero.ar', '', 265, '109 268/107 219 145 198 163 236/180 271 141 310 109 268')
ink('one.ar', '', 241, '92 486/90 329 148 103 148 5')
ink('two.ar', '', 345, '233 12/245 213 272 379 294 476/244 357 53 307 86 500')
ink('three.ar', '', 408, '318 7/337 215 344 358 370 469/320 339 242 355 227 465/206 322 72 344 84 491')
ink('four.ar', '', 357, '153 497/307 381 324 282 122 278/344 190 351 6 73 60')
ink('five.ar', '', 380, '166 429/318 335 393 33 182 46/6 54 90 382 166 429')
ink('six.ar', '', 343, '299 425/221 418 132 448 87 469/74 340 120 120 91 16')
ink('seven.ar', '', 371, '354 466/285 280 224 109 169 8/123 142 103 302 79 490')
ink('eight.ar', '', 369, '303 8/237 176 213 362 183 475/112 331 101 157 62 11')
ink('nine.ar', '', 354, '102 322/211 211 378 430 207 474/97 501 100 368 102 322/106 244 119 102 83 8')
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
glyph("space", 293, [])
glyph("period", 170, [], [(85, LOW)])
ink('comma.ar', '', 192, '64 162/157 119 158 -8 69 24')
glyph("semicolon.ar", 200, [[(65, 330), (130, 270, 40), (130, 165, 30), (70, 165)]], [(105, LOW)])
ink('question.ar:1', '', 348, '58 401/67 578 332 531 283 378/251 278 138 283 155 142', dot=(155,36))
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


mark("fatha", [(-75, 0), (75, 45)])
mark("fathatan", [(-75, 0), (75, 45)], [(-73, 71), (68, 125)])
damma = [('M', 39, 62), ('C', -67, 38, -18, 159, 23, 139),
         ('C', 64, 119, 35, 17, -69, 0)]
MARKS['damma'] = Mark('damma', [damma], False)
MARKS['dammatan'] = Mark('dammatan', [transform(damma,e=x) for x in (70,-70)], False)
MARKS['sukun'] = Mark('sukun', [[('M', 13, 100), ('C', 68, 72, 43, 1, -6, 0),
                                  ('C', -82, 14, -24, 90, 13, 100)]], False)
MARKS['shadda'] = Mark('shadda', [[('M', 81, 103), ('C', 84, 17, 27, 8, 7, 80),
                                    ('C', -6, 2, -86, 0, -76, 90)]], False)
mark("alefabove", [(0, 0), (0, 160)])
mark("maddah", [(-120, 5), (-85, 60, 40), (75, 5, 40), (120, 60)])
hamza = [('M', 42, 101), ('C', -32, 155, -116, 39, 9, 34), ('C', 38, 36, 53, 48, 63, 55), ('L', -81, 0)]
MARKS['hamzaabove'] = Mark('hamzaabove', [hamza], False)
mark("wasla", [(-25, 0), (75, 0), (75, 90), (-25, 90), (-25, 0, 0), (-95, 0), (-95, 60)])
mark("kasra", [(-75, -45), (75, 0)], below=True)
mark("kasratan", [(-75, -45), (75, 0)], [(-75, -120), (75, -75)], below=True)
MARKS['hamzabelow'] = Mark('hamzabelow', [transform(hamza, f=-155)], True)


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
