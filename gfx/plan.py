"""What tools/gfx.py draws: plan(disc) -> {archive: {picture number: function(Pic)}}. Boxes are x0, y0, x1, y1 in the
picture. Survey of the originals: docs/re/graphics.md. Kept Japanese: the title logo (docs/decisions.md D5) with its
small copies on the memory card and config backgrounds, and the brush crest on the shop's tablecloth."""
import names
import numpy as np

import tim

WHITE, BLACK = (255, 255, 255), (0, 0, 0)
GREY = (74, 74, 65)


def lum(rgb):
    return rgb @ np.array([0.3, 0.59, 0.11])


# ---- strips: one name on a flat or transparent strip ----

def strip(text, x0=0, size=12, align="l", y=(0, None), **kw):
    """Clear the strip from x0 on and write text in the strip's own ink."""
    def draw(p):
        ink = p.ink(0.008)
        box = (x0, y[0], p.w - 1, y[1] or p.h)
        p.erase((x0, 0, p.w, p.h))
        p.text(box, text, ink, size, align, **kw)
    return draw


def plate(text, box, size, fill=WHITE, align="c", clear=None, **kw):
    """Clear a flat plate and write on it."""
    def draw(p):
        p.erase(clear or box)
        p.text(box, text, fill, size, align, **kw)
    return draw


def outlined(text, size, fill, outline, box=None, **kw):
    """Free-standing lettering on a transparent picture."""
    def draw(p):
        p.idx[:] = p.empty if p.empty is not None else p.common((0, 0, p.w, p.h))
        p.text(box or (0, 0, p.w, p.h), text, fill, size, outline=outline, **kw)
    return draw


def many(*steps):
    def draw(p):
        for step in steps:
            step(p)
    return draw


SH_SHADOW = dict(shadow=((0, 24, 0), 1, 1))


def race_title(grade, text):
    if grade == 1:
        return outlined(text, 30, ((215, 215, 215), (8, 8, 8)), [((255, 238, 0), 4)], weight=700, dy=-1)
    rim = ((230, 139, 16), (139, 82, 16)) if grade == 2 else ((230, 98, 0), (180, 74, 0))
    return outlined(text, 28, WHITE, [((16, 16, 16), 2), (rim[0], 3), (rim[1], 4)], weight=600, dy=-1)


def race_ceremony(p, text):
    ink = p.ink()
    p.idx[:] = p.empty
    p.text((0, 0, p.w, p.h), text, ink, 21, outline=[((16, 12, 0), 2)], weight=600, dy=-1)


def race_sets(out):
    races = names.RACES
    sh = {n if n < 89 else 92: strip(races[r][2], 17, **SH_SHADOW) for n, r in enumerate(names.SH_ORDER)}
    sh[92] = strip(races[52][2], 17, **SH_SHADOW)
    sh[90] = plate("Races Won", (62, 18, 258, 37), 19, clear=(62, 18, 258, 40), **SH_SHADOW)
    sh[91] = strip("Left/Right: turn page", 2, **SH_SHADOW)
    out["D/S/SH.AMI"] = sh

    def menu(text):
        def draw(p):
            p.erase((28, 0, p.w, p.h), p.empty)
            p.text((30, 0, p.w, p.h), text, (255, 0, 0), 12, "l", outline=[((246, 230, 213), 1)], weight=500)
        return draw
    out["D/MAP/BARN03.AMI"] = {n: menu(races[r][2]) for n, r in enumerate(names.BARN03_ORDER) if r != names.OPEN}
    out["D/TIM/RACE_TIT.AMI"] = {n: race_title(g, en) for n, (g, _, en) in enumerate(races)}
    for n, (_, _, en) in enumerate(races[:90]):
        out["D/MAP/CERE_02.AMI"][52 + n] = lambda p, en=en: race_ceremony(p, en)


# ---- barn ----

def sign_wardrobe(p):
    p.erase((60, 101, 109, 117))
    dark = p.w and lum(p.rgb).max() < 170  # the ending's dimmed copy
    fill, rim = ((255, 255, 160), (150, 80, 0)) if not dark else ((120, 118, 74), (74, 41, 0))
    p.text((56, 100, 113, 118), "Wardrobe", fill, 12, outline=[(rim, 1)], weight=600)


def crate_apples(p):
    p.erase_ink((265, 161, 296, 177), lambda c: lum(c) < 110)
    p.text((264, 162, 296, 177), "Apples", tuple(p.rgb[163:175, 268:294].reshape(-1, 3).min(0) * 0) and BLACK, 10, weight=700,
           min_size=8)


barn_room = many(sign_wardrobe, crate_apples)

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def calendar(m):
    def draw(p):
        paper = p.common((58, 18, 260, 48))
        p.erase((50, 16, 215, 48), paper)  # the numerals of 9月 to 12月 start at x 52
        p.text((60, 20, 230, 46), MONTHS[m], BLACK, 25, "l", weight=500)
        p.erase((56, 48, 268, 68), paper)
        for d, x in enumerate((64, 96, 128, 160, 192, 224, 257)):
            p.text((x - 15, 48, x + 15, 68), DAYS[d], (238, 0, 0) if d == 0 else BLACK, 13, weight=500)
        for ox, k in ((16, m - 1), (226, m + 1)):
            if 0 <= k < 12:
                paper = p.common((ox + 3, 170, ox + 74, 178))
                p.erase((ox + 1, 170, ox + 76, 187), paper)
                p.text((ox + 2, 169, ox + 76, 179), MONTHS[k], BLACK, 9, weight=600)
                for d, x in enumerate((5, 16, 28, 39, 50, 61, 72)):
                    p.text((ox + x - 5, 178, ox + x + 5, 187), DAYS[d][0], (238, 0, 0) if d == 0 else BLACK, 8, weight=600)
    return draw


def month_corner(p):
    """The page-a-day calendar in the barn: the game draws the month's digits left of 月."""
    p.erase_ink((36, 5, 52, 22), lambda c: lum(c) < 150, grow=2)


def stat_sheet(rows, w):
    """rows: one label per 24 px; 'up!' and 'down!' stay."""
    def draw(p):
        for n, text in enumerate(rows):
            y = n * 24
            p.erase((0, y, p.w, y + 24), p.empty)
            p.text((1, y, w, y + 24), text, (255, 230, 32), 21, "l", outline=[((41, 24, 16), 2)], weight=500, dy=-1)
    return draw


STATS = ["Bone", "Guts", "Speed", "Stamina", "Max Stamina", "Fullness"]
stats_minigame = stat_sheet(STATS, 128)
stats_barn = stat_sheet(["Temper", *STATS[:5], "Weight", "Fullness"], 128)


def glow(text, fill, *rims):
    return outlined(text, 28, fill, [(c, 2 * n + 2) for n, c in enumerate(rims)], weight=700, dy=-1)


def lines(rows, x0, x1, size, fill=BLACK, align="l", clear=None, weight=500, half=7, **kw):
    """rows: [(centre y, text)] on one flat plate."""
    def draw(p):
        for y, text in rows:
            p.erase((*(clear or (x0, x1)), 0, 0)[:1] + (y - half,) + (clear or (x0, x1))[1:] + (y + half + 1,))
            if text:
                p.text((x0, y - half, x1, y + half), text, fill, size, align, weight=weight, **kw)
    return draw


def wood_label(items, size, light=170):
    """White lettering on wood: [(box, text)]."""
    def draw(p):
        for box, text in items:
            p.erase_ink(box, lambda c: lum(c) > light)
            p.text(box, text, WHITE, size, outline=[((57, 32, 16), 1)], weight=600)
    return draw


def two_buttons(p):
    for box, text in (((3, 4, 44, 28), "Go"), ((49, 4, 94, 28), "Stay")):
        p.erase(box)
        p.text(box, text, WHITE, 17, shadow=((90, 60, 40), 1, 1))


def barn01():
    out = {**{n: barn_room for n in range(4)}, **{n: month_corner for n in range(4, 8)},
           8: wood_label([((1, 2, 38, 20), "Money")], 12),
           17: plate("Select", (22, 7, 61, 26), 13, (115, 98, 98)),
           18: two_buttons,
           19: outlined("Male", 19, WHITE, [((0, 0, 255), 2)], dy=-1),
           20: outlined("Female", 19, WHITE, [((230, 90, 200), 2)], dy=-1),
           40: stats_barn,
           42: lines([(9, "Calendar"), (24, "Race Record"), (39, "Course Records"), (54, "Races Won")], 5, 122, 14),
           80: glow("Not Racing", WHITE, (140, 140, 140), (74, 74, 74)),
           81: glow("Super Lousy", WHITE, (230, 0, 40), (255, 0, 255)),
           82: glow("Lousy", WHITE, (230, 0, 0), (255, 0, 140)),
           83: glow("Decent", WHITE, (24, 180, 131), (0, 98, 65)),
           84: glow("Great", WHITE, (0, 213, 255), (0, 82, 255)),
           85: glow("Super Great", WHITE, (0, 213, 255), (0, 82, 255)),
           146: wood_label([((4, 2, 56, 17), "Name"), ((229, 2, 285, 17), "All OK")], 13)}
    for n, text in enumerate([*names.TEMPERS, "Hates You", "Dislikes You", "Friends", "In Love", "My Honey"]):
        def _clear_strip(p, text=text):
            ink = p.ink(0.008)
            p.idx[:] = p.empty
            p.text((0, 0, p.w - 1, p.h), text, ink, 17, "c", weight=500)
        out[21 + n] = _clear_strip
    for n, (_, en) in enumerate(names.FEEDS):
        out[116 + n] = feed_plate(en)
    return out


def feed_plate(text):
    return plate(text, (4, 2, 116, 14), 12, clear=(4, 1, 116, 14), weight=500)


def record_card(p):
    white = dict(shadow=((8, 24, 8), 1, 1), weight=500)
    for n in range(5):
        y = 58 + 15 * n
        for x0, x1, s in ((239, 255, "W"), (276, 291, "L")):
            p.erase((x0, y - 7, x1, y + 8))
            p.text((x0, y - 7, x1, y + 7), s, WHITE, 13, **white)
    for y, s, x1 in ((103, "Open", 206), (118, "Total", 206), (133, "vs. Rivals", 218), (148, "Winnings", 206)):
        p.erase((154, y - 7, x1, y + 8))
        p.text((155, y - 7, x1, y + 7), s, WHITE, 13, "l", **white)
    p.erase((252, 126, 268, 141))
    p.erase((288, 126, 303, 141))
    p.text((288, 126, 303, 140), "%", WHITE, 13, **white)
    p.erase((279, 141, 303, 156))
    p.text((278, 141, 303, 155), "Boo", WHITE, 13, "r", **white)


def status_screen(p):
    left = [(60, "Sex"), (87, "Temper"), (114, "Weight"), (141, "Fullness"), (167, "Bone")]
    right = [(87, "Guts"), (114, "Speed"), (141, "Stamina")]
    for x0, rows in ((17, left), (161, right)):
        for y, text in rows:
            green = p.common((18, 51, 85, 70))
            p.erase((x0, y - 11, x0 + 69, y + 12), green)
            p.erase((x0 - 1, y - 8, x0 + 71, y + 9), green)  # 満腹度 touches both ends, inside the round corners
            p.text((x0, y - 11, x0 + 69, y + 10), text, WHITE, 18, outline=[(BLACK, 1)], weight=500)


game_over = outlined("GAME OVER", 42, ((255, 24, 24), (115, 90, 172)), [((48, 40, 48), 2), ((82, 90, 98), 6), ((49, 57, 65), 8)],
                     weight=600)


def intensity(p):
    for y, text in ((12, "Easy"), (36, "Normal"), (60, "All-Out")):
        p.erase((3, y - 8, 61, y + 9))
        p.text((3, y - 8, 61, y + 8), text, (255, 238, 98), 13, outline=[((205, 115, 0), 1)])


def training_menu(p):
    items = ["Swimming", "Dash", "Heavy Kondara", "Bench Press", "Tile Breaking", "Frisbee", "Hurdles", "Boxing",
             "Bungee Jump"]
    p.erase((4, 2, 69, 15))
    p.erase((69, 6, 73, 15), p.common((4, 2, 69, 15)))
    p.text((4, 2, 69, 15), "Training Menu", (115, 98, 98), 11, "l")
    lines([(28 + 14 * n, s) for n, s in enumerate(items)], 5, 92, 12, half=6, clear=(3, 92))(p)


# ---- system screens ----

def key_config(p):
    rows = [(32, "Confirm", 63), (48, "Cancel", 63), (64, "Menu", 63), (80, "Page 1", 63), (96, "Page 2", 63),
            (112, "Default", 81), (127, "Quit", 81), (143, "All set!", 81)]
    for y, text, x1 in rows:
        p.erase((3, y - 7, x1, y + 7))
        p.text((4, y - 7, x1, y + 7), text, WHITE, 13, "l", weight=500)
    for y, text in ((114, "Press the"), (128, "button to"), (142, "use!")):
        p.erase((85, y - 7, 141, y + 7))
        p.text((86, y - 7, 140, y + 7), text, WHITE, 11, weight=500)


EMPTY = """
### #   # ##  ### # #
#   ## ## # #  #  # #
#   # # # # #  #  # #
##  # # # ##   #   #
#   #   # #    #   #
#   #   # #    #   #
### #   # #    #   #"""  # the outline font blurs at 24 px a word


def empty_slot(p):
    for x in (0, 24):
        p.erase_ink((x, 0, x + 24, 24), lambda c: c[..., 0] < 200, grow=1)
        for y, row in enumerate(EMPTY.split("\n")[1:]):
            for dx, c in enumerate(row):
                if c == "#":
                    p.idx[8 + y, x + 1 + dx] = p.nearest(np.array([BLACK], float))[0]


def wood_frame(p):
    """The password headers' kana run over their thin wooden frame."""
    for y0, y1 in ((0, 2), (14, p.h)):
        p.erase_ink((3, y0, p.w - 3, y1), lambda c: c[..., 2] > 0.55 * c[..., 0] + 8)


UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!?#$%&+=@*"
LOWER = "abcdefghijklmnopqrstuvwxyz/<>()[]{}~^:;\"£¥€§¿÷"


def keyboard(chars):
    """The password kana. The game copies these 16 px cells to draw a password, so any 46 distinct signs work: white
    capitals, digits and signs for the hiragana, pink small letters and signs for the katakana."""
    cells = [(x, 0) for x in range(15)] + [(x, 1) for x in range(15)]
    cells += [(x, 2) for x in range(15) if x not in (6, 8)] + [(x, 3) for x in (0, 2, 4)]
    assert len(cells) == len(set(chars)) == 46

    def draw(p):
        is_pink = p.pal[p.opaque, 2].mean() > 180 and p.pal[p.opaque, 1].mean() < 160
        ink = (255, 115, 255) if is_pink else p.ink(0.08)
        sz, dy = (12, -2) if is_pink else (13, -1)
        p.idx[:] = p.empty
        for (cx, cy), ch in zip(cells, chars):
            x, y = cx * 16, cy * 16
            p.text((x, y, x + 16, y + 14), ch, ink, sz, weight=500, dy=dy)
            if ch == "0":  # slashed, unlike the letter O
                for k in range(6):
                    p.idx[y + 9 - k, x + 5 + k] = p.nearest(np.array([ink], float))[0]
    return draw


def vs_title(text, size, fill, rims):
    def draw(p):
        paper = p.common((9, 13, p.w - 9, p.h - 9))
        p.erase((9, 9 if p.h < 60 else 13, p.w - 9, p.h - 9), paper)
        sat = p.rgb.max(2) - p.rgb.min(2)
        p.idx[(sat > 40) & (p.idx != paper)] = paper  # the glow near the grey frame
        p.text((9, 0, p.w - 9, p.h), text, fill, size, outline=[(c, n + 1) for n, c in enumerate(rims)], weight=600)
    return draw


def strategy(p):
    white = dict(weight=500)
    for y0, y1, x0 in ((3, 33, 3), (35, 102, 66), (103, 133, 3)):
        p.erase((x0, y0, 153, y1), p.common((3, 35, 40, 102)))
    p.text((5, 3, 151, 19), "Choose your race", WHITE, 14, "l", **white)
    p.text((5, 17, 151, 33), "strategy!", WHITE, 14, "l", **white)
    for y, s in zip((43, 59, 76, 93), STYLES):
        p.text((68, y - 8, 152, y + 8), s, WHITE, 14, "l", **white)
    p.text((5, 103, 151, 119), "SELECT: leave it all", WHITE, 14, "l", **white)
    p.text((5, 117, 151, 133), "up to the pig!", WHITE, 14, "l", **white)


STYLES = ["Front Runner", "Stalker", "Closer", "Deep Closer"]


# ---- race day ----

def two_colours(p, box):
    """Background, lettering and shadow colour of a sign: its three most common colours, the background the lightest."""
    x0, y0, x1, y1 = box
    v, n = np.unique(p.idx[y0:y1, x0:x1], return_counts=True)
    order = [int(i) for i in v[np.argsort(-n)]]
    paper = max(order[:3], key=lambda i: lum(p.pal[i]))
    rest = [i for i in order[1:] if np.abs(p.pal[i] - p.pal[paper]).sum() > 120]
    main = rest[0]
    shade = next((i for i in rest[1:] if lum(p.pal[i]) < lum(p.pal[main]) - 15), main)
    return paper, p.pal[main], p.pal[shade]


def hub(course):
    def draw(p):
        box = (93, 24, 231, 53) if course == "東" else (87, 24, 238, 53)
        paper, main, shade = two_colours(p, box)
        c = p.rgb
        welcome = np.zeros((p.h, p.w), bool)  # the W of WELCOME stands in front of the sign
        welcome[48:53, 104:124] = ((c[..., 2] > c[..., 0] + 25) & (c[..., 0] > c[..., 1]))[48:53, 104:124]
        p.idx[23:53, box[0]:box[2]][~welcome[23:53, box[0]:box[2]]] = paper
        p.text(box, names.COURSES[course] + " Racecourse", tuple(main), 21, shadow=(tuple(shade), 1, 1), weight=700, dy=1,
               keep=welcome)
        # betting office
        x0, y0, x1, y1 = 12, 118, 53, 152
        c = p.rgb[y0:y1, x0:x1]
        pink = c[..., 0] - c[..., 1] > 40
        board = p.idx[y0:y1, x0:x1][(lum(c) > 170) & ~pink]
        grey = int(np.bincount(board).argmax())
        near = [pink]
        for _ in range(4):
            q = np.pad(near[-1], 1)
            near.append(q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
        ink = near[2] | near[4] & (lum(c) < 195)
        fill = p.pal[np.bincount(p.idx[y0:y1, x0:x1][pink]).argmax()]
        p.idx[y0:y1, x0:x1][ink] = grey
        for y, s in ((128, "Pig"), (142, "Tickets")):
            p.text((14, y - 7, 50, y + 7), s, tuple(fill), 14, outline=[(BLACK, 1)], weight=600, min_size=8)
        # paddock gate
        left, right = 241, 310
        body = p.idx[132:192, left:right]
        c = p.rgb[132:192, left:right]
        inside = p.quad(((left, 134), (right, 154)), ((left, 160), (right, 188)))[132:192, left:right]
        paper = int(np.bincount(body[inside]).argmax())
        sat = c.max(2) - c.min(2)
        strong = inside & (sat > 90)
        colour = p.pal[np.bincount(body[strong]).argmax()]
        body[inside] = paper
        p.idx[138:160, 240] = paper  # the p's stem touches the frame
        p.text((left, 133, right, 188), "Paddock", tuple(colour), 21, outline=[(BLACK, 1)], weight=600, slope=0.34)
    return draw


def betting_hall(p):
    p.erase((50, 39, 250, 61))
    p.text((48, 37, 252, 62), "Please form a single line", BLACK, 18, weight=500)
    for x, words in ((41, ("GO", "GO!")), (145, ("GUTS", "GUTS")), (249, ("NO", "CIGS"))):
        dy = 2 if x == 249 else 0
        orange = p.common((x - 8, 94, x + 9, 128))
        p.erase((x - 8, 94 + dy, x + 9, 127 + dy), orange)
        for y, s in ((103 + dy, words[0]), (118 + dy, words[1])):
            rim = [] if s == "CIGS" else [(BLACK, 1)]  # an outline closes the C at this size
            p.text((x - 10, y - 7, x + 10, y + 7), s, (255, 0, 0), 12, outline=rim, weight=700, min_size=6)
    # graffiti かねかえせ, half of it under the darkened panel
    for x0, x1 in ((0, 29), (32, 51)):
        for y in range(172, 189):
            row = p.idx[y, x0:x1]
            row[:] = np.bincount(row).argmax()
    dark = np.zeros((p.h, p.w), bool)
    dark[:, 29:] = True
    for keep, grey in ((dark, 131), (~dark, 74)):
        p.text((1, 172, 51, 189), "Refund!", (grey,) * 3, 14, keep=keep, weight=400)
    for y, s in ((181, "Tickets"), (198, "Total"), (216, "Funds")):
        p.erase_ink((122, y - 9, 173, y + 9), lambda c: (lum(c) > 90) | (lum(c) < 24), grow=1)
        p.text((122, y - 8, 171, y + 8), s, WHITE, 16, "l", outline=[(BLACK, 1)], weight=500)


def log_button(p):
    """The bet list's sort button: 豚連 (by pair) rolls over to 人気 (by popularity) in five 48 px frames."""
    red = dict(outline=[(BLACK, 1)], weight=700, clip=True)
    for frame, words in enumerate([[(12, "Pairs")], [(19, "Pairs")], [(4, "Faves"), (22, "Pairs")], [(7, "Faves")],
                                   [(12, "Faves")]]):
        x = frame * 48
        p.erase_ink((x + 3, 1, x + 40, 23), lambda c: (c[..., 0] > 130) & (c[..., 1] < 50) | (lum(c) < 22))
        for y, s in words:
            p.text((x + 2, y - 8, x + 41, y + 8), s, (255, 0, 0), 14, **red)


def podium(p):
    paper = np.zeros((p.h, p.w), bool)  # the number sheets taped over the boxes
    paper[94:118, 143:166] = paper[116:141, 208:232] = True
    box_ink = lambda c: (lum(c) < 70) | (c[..., 0] > 190) & (c[..., 1] < 60)
    red, rim = (222, 32, 41), (57, 16, 16)
    for y0, y1 in ((96, 120), (125, 148)):
        p.erase_ink((125, y0, 145, y0 + 9), box_ink, region=~paper)
        p.erase_ink((125, y0 + 9, 167, y1), box_ink, region=~paper)
    p.text((125, 97, 145, 105), "Sweet!!", red, 7, "l", weight=600, min_size=6, keep=paper)
    p.text((125, 105, 166, 119), "Mandarins", red, 11, "l", weight=700, outline=[(rim, 1)], keep=paper, min_size=8)
    p.text((125, 126, 149, 134), "Sweet!!", red, 7, "l", weight=600, min_size=6)
    p.text((125, 134, 166, 148), "Mandarins", red, 11, "l", weight=700, outline=[(rim, 1)], min_size=8)
    green = lambda c: (c[..., 1] > c[..., 0] + 15) & (lum(c) < 110)
    p.erase_ink((189, 129, 251, 143), green, region=~paper)
    p.text((189, 130, 251, 144), "Aomori Apples", (16, 106, 65), 11, weight=600, keep=paper)


# ---- on the track ----

def gauge(p):
    red = (255, 0, 0)
    p.erase((50, 26, 143, 46), p.empty)
    for box, s in (((51, 27, 88, 45), "Danger!"), ((88, 27, 142, 45), "Hands off!")):
        p.text(box, s, (57, 0, 0), 13, outline=[(red, 2)], weight=600, min_size=8)
    p.erase((163, 26, 208, 48), p.empty)
    p.text((164, 26, 200, 37), "Stamina", WHITE, 10, "l", outline=[(GREY, 1)], weight=600)
    p.text((164, 37, 205, 48), "Guts", red, 11, "l", outline=[(GREY, 1)], weight=600)


def cameras(p):
    for y, s, fill, rim in ((2, "Camera 1", (16, 165, 82), (0, 74, 33)), (19, "Camera 2", (255, 214, 41), (180, 98, 24))):
        p.erase((17, y - 1, 64, y + 15), p.empty)
        p.text((17, y, 64, y + 14), s, fill, 12, "l", outline=[(rim, 1)], weight=600)


def level(text, top, bottom):
    def draw(p):
        p.erase((5, 0, 59, 16), p.empty)
        p.text((5, 0, 59, 15), text, (top, bottom), 13, outline=[((57, 49, 57), 1)], weight=600)
    return draw


def record_plate(p):
    p.erase((4, 5, 70, 20))
    p.text((5, 5, 69, 20), "Course Record", WHITE, 12, "l", weight=500)


def prizes(p):
    rim = dict(outline=[(GREY, 1)], weight=500)
    p.erase((36, 16, 75, 33), p.empty)
    p.text((34, 16, 74, 32), "Prize", WHITE, 15, **rim)
    for n, s in enumerate(("1st", "2nd", "3rd")):
        y = 16 * n
        p.erase((78, y, 113, y + 16), p.empty)
        p.text((78, y, 113, y + 16), s, WHITE, 15, **rim)
        p.erase((192, y, 226, y + 16), p.empty)
        p.text((192, y, 226, y + 16), "Boo", WHITE, 15, **rim)


def stacked(p, text, cells, fill, size, **kw):
    """Vertical lettering: one capital on each (x, y) centre."""
    for s, (x, y) in zip(text, cells):
        p.text((x - 9, y - 6, x + 9, y + 6), s, fill, size, **kw)


def banners(p):
    ink = (24, 24, 24)
    p.erase((8, 19, 22, 56))
    stacked(p, "START", [(15, 23 + 7.3 * n) for n in range(5)], ink, 9, weight=700)
    p.idx[p.quad(((49, 9), (60, 12)), ((42, 45), (52, 46)))] = p.common((8, 19, 22, 56))
    stacked(p, "GOAL", [(54, 15), (52, 23), (50, 31), (48, 39)], ink, 10, weight=700)


def curtains(p):
    red = p.common((0, 9, 4, 23))
    p.idx[:] = p.empty
    p.idx[8:24] = p.idx[40:56] = red
    for y, s in ((16, "OPENING"), (48, "FINALE")):
        p.text((0, y - 12, 64, y + 12), s, WHITE, 18, outline=[((33, 33, 33), 2)], weight=600)


def chalkboards(p):
    for x, s, y0, step in ((15, "START", 12, 9.5), (47, "GOAL", 14, 11)):
        p.erase((x - 8, 6, x + 9, 55))
        stacked(p, s, [(x + 1, y0 + step * n) for n in range(len(s))], WHITE, 12, weight=500)


def track():
    """D/TIM/COURSE.AMI repeats these for every course and season: the number is where each first appears."""
    return {15: gauge, 17: cameras, 75: record_plate, 77: prizes, 97: game_over,
            16: outlined("LAST", 30, ((74, 130, 255), (57, 90, 205)), [((57, 65, 98), 1)], weight=700),
            65: outlined("TOP", 32, ((255, 189, 33), (238, 65, 0)), [((74, 65, 98), 1)], weight=700),
            24: level("Easy", (82, 189, 82), (82, 106, 41)),
            25: level("Normal", (165, 189, 230), (57, 115, 222)),
            26: level("You're a Pig", (246, 41, 8), (205, 32, 8)),
            2428: banners, 3337: banners, 2432: curtains, 6064: chalkboards,
            **{79 + n: strip(s, 0, 14, weight=500) for n, s in enumerate(names.PIGS)}}


def every_copy(data, first):
    """{number: draw} for all pictures with the same pixels as the ones in first."""
    found = tim.scan(data)
    pixels = [bytes(data[t.pix:t.pix + t.size]) for t in found]
    draws = {pixels[n]: draw for n, draw in first.items()}
    return {n: draws[raw] for n, raw in enumerate(pixels) if raw in draws}


# ---- shop ----

def snowy(p):
    """In the winter pictures: True where snow covers the art."""
    c = p.rgb
    return (lum(c) > 205) & (c.max(2) - c.min(2) < 45)


def shop_sign(p):
    snow = snowy(p)
    face = p.quad(((79, 4), (275, 20)), ((82, 56), (283, 68))) & ~snow
    ink = lambda c: (lum(c) < 52) | (c[..., 0] > 175) & (c[..., 1] < 200) & (c[..., 2] < 200)
    p.erase_ink((85, 5, 112, 54), ink, region=face)
    p.erase_ink((112, 9, 232, 56), ink, region=face)
    p.erase_ink((222, 43, 236, 62), ink, region=face)
    p.erase_ink((267, 19, 281, 60), lambda c: (c[..., 0] > 130) & (c[..., 0] - c[..., 2] > 70), region=face)
    for y, s in zip((27, 35, 43, 51), "WOW!"):
        p.text((267, y - 5, 281, y + 5), s, (255, 230, 32), 9, weight=700, keep=snow)
    for y, s in ((19, "PIG"), (37, "SHOP")):
        p.text((82, y - 9, 109, y + 9), s, (41, 32, 24), 12, weight=700, slope=0.06, keep=snow, min_size=9)
    p.text((110, 8, 226, 56), "Tonton", (246, 123, 131), 40, weight=600, outline=[((41, 32, 24), 2)], slope=0.05, keep=snow)


def shop(p):
    shop_sign(p)
    snow = snowy(p)
    wood = lambda c: lum(c) < 62
    p.erase_ink((299, 168, 316, 202), wood, region=~snow)
    p.text((297, 176, 319, 192), "EXIT", BLACK, 11, weight=700, min_size=8, keep=snow)
    plank = p.quad(((160, 210), (256, 202)), ((162, 234), (262, 224))) & ~snow
    p.erase_ink((160, 200, 262, 236), wood, region=plank)
    p.text((165, 205, 259, 231), "No sneak snacking!", (24, 16, 16), 14, weight=600, slope=-0.09, keep=~plank, min_size=9)
    p.erase_ink((95, 71, 118, 104), lambda c: lum(c) < 130)
    for n, s in enumerate(("Poor", "pigs'", "pal!", "331")):
        p.text((95, 72 + 8 * n, 118, 80 + 8 * n), s, (24, 24, 24), 8, weight=600, min_size=7)
    dark = lambda c: lum(c) < 100
    p.erase_ink((284, 82, 296, 109), dark, grow=2)
    p.erase_ink((254, 90, 266, 107), dark)
    p.text((251, 80, 290, 90), "Healthy", (24, 24, 41), 9, weight=600, min_size=7)
    p.text((250, 89, 270, 98), "girl", (24, 24, 41), 9, weight=600, min_size=7)


# ---- ending ----

def rows16(texts, x0=0, x1=192, size=13, align="c", first=0):
    def draw(p):
        for n, s in enumerate(texts):
            y = 16 * (n + first)
            if s is not None:
                p.erase((x0, y, x1, y + 16), p.empty)
                p.text((x0 + 1, y, x1 - 1, y + 15), s, WHITE, size, align, weight=500, min_size=9)
    return draw


def ending_record(p):
    y = 14 * 16
    p.erase((0, y, 192, y + 16), p.empty)
    for x0, x1, s in ((26, 70, "Record"), (97, 112, "W"), (144, 159, "L")):
        p.text((x0, y, x1, y + 15), s, WHITE, 13, "l", weight=500)


def save_prompt(p):
    for y in (0, 50):
        for box, s in (((22, 6, 170, 23), "Save for VS Mode?"), ((30, 26, 77, 44), "Yes"), ((121, 26, 166, 44), "No")):
            box = (box[0], box[1] + y, box[2], box[3] + y)
            p.erase(box)
            p.text(box, s, WHITE, 15, weight=500)


def ending():
    races = [r[2] for r in names.RACES]
    crowns = [f"{names.CROWNS[c]} Triple Crown" for c in names.END_CROWNS]
    return {16: many(rows16(names.ROLES), ending_record),
            17: rows16(races[:16]),
            18: rows16(races[16:20] + crowns + names.THANKS_1),
            19: many(rows16([a for a, _ in names.CAST], 2, 100, align="l"),
                     rows16([b for _, b in names.CAST], 100, 192, align="l")),
            20: rows16(names.STAFF_1),
            21: rows16(names.STAFF_2),
            22: many(rows16(["Max Stamina", "Stamina", "Speed", "Temper", "Fullness", "Guts", "Bone", "Weight"], 3, 130,
                            align="l", first=1),
                     rows16(names.TEMPERS, 30, 97, align="r", first=9)),
            23: rows16(names.PIGS[:11]),
            25: save_prompt,
            27: barn_room}


def plan(disc):
    out = {"D/MAP/CERE_02.AMI": {}}
    race_sets(out)

    block, count = barn01(), 150
    total = len(tim.scan((disc / "D/MAP/BARN01.AMI").read_bytes()))
    assert total == 11 * count, total
    out["D/MAP/BARN01.AMI"] = {b * count + n: draw for b in range(11) for n, draw in block.items()}
    out["D/MAP/BARN02.AMI"] = {**{n: barn_room for n in range(4)}, **{4 + m: calendar(m) for m in range(12)}}
    out["D/MAP/BARN07.AMI"] = {**{n: barn_room for n in range(4)}, **{n: month_corner for n in range(4, 8)}}
    out["D/MAP/BARN04.AMI"] = {0: status_screen, 1: record_card, 5: game_over, 6: training_menu, 7: intensity}

    for code, title in names.MINIGAMES.items():
        for level in range(3):
            ami = f"D/E/{code}_{level}.AMI"
            found = tim.scan((disc / ami).read_bytes())
            banner = [n for n, t in enumerate(found) if (t.w, t.h, t.vram) == (256, 32, (896, 448))]
            sheet = [n for n, t in enumerate(found) if (t.w, t.h, t.vram) == (128, 192, (768, 256))]
            assert len(banner) == len(sheet) == 1, ami
            out[ami] = {banner[0]: outlined(title, 26, WHITE, [((148, 139, 205), 1)], weight=700), sheet[0]: stats_minigame}

    out["D/MAP/BUTACONF.AMI"] = {6: key_config}
    out["D/MAP/MCGRAPH.AMI"] = {13: empty_slot}
    out["D/E/TLE.AMI"] = {23: key_config, 25: empty_slot}  # the title screen's own copies
    out["D/MAP/BUTASHOP.AMI"] = {**{n: shop for n in range(4)}, **{n: shop_sign for n in range(4, 8)},
                                 **{52 + n: feed_plate(en) for n, (_, en) in enumerate(names.FEEDS)},
                                 83: wood_label([((2, 2, 60, 18), "Your Boo"), ((119, 2, 155, 18), "Total"),
                                                 ((217, 2, 285, 18), "All OK")], 13)}
    out["D/MAP/OZZ.AMI"] = {0: betting_hall, 7: log_button,
                            **{9 + n: outlined(en, 14, BLACK, [((222, 222, 222), 1)], weight=500, dy=-1)
                               for n, (_, en) in enumerate(names.FEEDS)}}
    out["D/MAP/CERE_01.AMI"] = {n: podium for n in range(4)}

    c2 = out["D/MAP/CERE_02.AMI"]
    for n, (s, size, fill, rim) in enumerate([("WIN!", 60, (255, 238, 115), (238, 131, 0)),
                                              ("2nd", 68, (238, 246, 246), (123, 123, 123)),
                                              ("3rd", 68, (189, 115, 115), (131, 115, 41)),
                                              ("Unplaced", 40, (255, 0, 0), (238, 41, 57))], 1):
        c2[n] = outlined(s, size, fill, [(GREY, 6), (rim, 8)], weight=600)
    for n, s in enumerate(("1st", "2nd", "3rd", "Unplaced"), 5):
        c2[n] = outlined(s, 22, (255, 238, 0), [(GREY, 2), ((123, 106, 106), 3)], weight=600, min_size=10, dy=-1)
    feeds = [names.FEEDS[i][1] for i in names.CERE_FEEDS] + [names.NO_BONUS]
    for n, s in enumerate(feeds, 9):
        c2[n] = outlined(s, 14, WHITE, [((57, 57, 57), 1), ((16, 0, 8), 2)], weight=500, dy=-1)

    out["D/K/CEREM.AMI"] = {8 * b + n: outlined(f"{names.CROWNS[c]} Triple Crown!", 30, (255, 189, 57), [(GREY, 5)], weight=700)
                            for b in range(11) for n, c in enumerate(names.CEREM_CROWNS)}

    courses = [names.COURSES[c] + " Racecourse" for c in names.HUB_COURSES]
    out["D/Z/K_MEM.AMI"] = {
        2: vs_title("Course Select", 30, (230, 255, 238), ((131, 238, 139), (57, 180, 82), (24, 115, 57))),
        4: vs_title("VS Mode", 34, (255, 238, 246), ((255, 131, 148), (246, 57, 74), (180, 16, 32))),
        6: vs_title("Grade Select", 34, (238, 246, 255), ((148, 189, 255), (82, 131, 246), (32, 74, 180))),
        9: vs_title("Total Points", 32, (255, 246, 255), ((246, 172, 246), (213, 115, 213), (139, 57, 148))),
        19: empty_slot, 39: strategy,
        **{23 + n: strip(s, 0, 14, "c", weight=500) for n, s in enumerate(courses)}}
    out["D/Z/K_RACE.AMI"] = {
        12: lines([(20, STYLES[0]), (36, STYLES[1]), (52, STYLES[2]), (68, STYLES[3])], 8, 91, 14),
        13: lines([(11, "Choose a race"), (137, "Leave the racecourse")], 40, 215, 14, align="c"),
        18: lines([(8, "Sprint"), (24, "Middle"), (40, "Long")], 1, 47, 14, fill=(16, 41, 222), align="c", weight=600),
        19: many(lines([(11, "OK")], 5, 37, 14), lines([(11, "Back")], 54, 90, 14))}
    # The name over the pig you pick: white with a blue glow that fades out (the glow's colours blend with the barn).
    out["D/E/SLE.AMI"] = {n: outlined(names.PIGS[i], 23, WHITE, [((0, 32, 148), 1), ((0, 16, 90), 2), ((0, 0, 32), 3)], dy=-2)
                          for n, i in names.SLE_PIGS.items()}
    for season in ("HARU", "NATU", "AKI", "FUYU"):
        out[f"D/Z/K_{season}.AMI"] = {n: hub(c) for n, c in enumerate(names.HUB_COURSES)}

    out["D/S/CR.AMI"] = {**{2 + n: strip(names.PIGS[i], 0, 14, dy=0, **SH_SHADOW) for n, i in enumerate(names.CR_PIGS)},
                         **{38 + n: strip(names.COURSES[c] + " Racecourse", 0, 14, "c", **SH_SHADOW)
                            for n, c in enumerate(names.CR_COURSES)},
                         44: plate("Course Records", (62, 20, 258, 38), 19, **SH_SHADOW)}
    out["D/S/SO.AMI"] = {15: game_over, 17: plate("Not enough money.", (4, 3, 212, 21), 19, (255, 172, 24), weight=500,
                                   clear=(3, 1, 212, 23)),
                         19: many(plate("Buy it back?", (6, 5, 122, 20), 14, weight=500),
                                  plate("(  Yes   /   No  )", (6, 21, 122, 37), 14, weight=500))}
    out["D/S/PS.AMI"] = {0: many(wood_frame, plate("Enter the password!", (5, 2, 243, 14), 13, weight=500)),
                         1: keyboard(LOWER), 8: keyboard(UPPER),
                         5: lines([(29, "Wrong password!"), (46, "Please enter it again.")], 6, 194, 15, WHITE, "c"),
                         6: many(wood_frame, plate("Your VS Mode password!", (5, 2, 215, 14), 13, weight=500)),
                         11: lines([(12, "Stop entering?"), (32, "Stop  /  Keep going")], 2, 126, 14, WHITE, "c", half=10)}
    out["D/S/ENDING.AMI"] = ending()
    out["D/TIM/COURSE.AMI"] = every_copy((disc / "D/TIM/COURSE.AMI").read_bytes(), track())
    return out
