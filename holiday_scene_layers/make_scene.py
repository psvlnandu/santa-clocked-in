"""Generate a 200x120 pixel-art Christmas desk scene, split into layers and frames."""
import random
from PIL import Image, ImageDraw

W, H = 200, 120
OUT = "/home/claude/scene/out"

P = {
    "wall": (45, 59, 110), "wall_dk": (36, 47, 92),
    "sky": (169, 200, 234), "sky_lt": (196, 218, 242),
    "snow": (234, 242, 252), "far_tree": (127, 157, 198),
    "frame": (28, 39, 71), "sill": (233, 238, 247),
    "floor": (59, 47, 85), "floor_lt": (72, 58, 102),
    "tree1": (37, 107, 66), "tree2": (46, 125, 79), "tree3": (53, 138, 88),
    "trunk": (90, 58, 40), "star": (245, 197, 66), "garland": (242, 210, 122),
    "red": (216, 52, 74), "gold": (242, 182, 50), "blue": (74, 163, 223),
    "chair": (75, 59, 107), "desk": (138, 90, 60), "desk_dk": (107, 69, 48),
    "sweater": (200, 40, 60), "sweater_dk": (160, 30, 50), "knit": (232, 224, 216),
    "white": (244, 244, 244), "skin": (246, 211, 189), "skin_dk": (232, 184, 160),
    "hair": (42, 33, 64), "hair_lt": (70, 56, 100), "blush": (242, 154, 166),
    "mouth": (160, 80, 90), "laptop": (201, 206, 216), "laptop_dk": (154, 163, 181),
    "screen_glow": (190, 225, 255), "steam": (255, 255, 255),
    "light_y": (255, 227, 138), "light_p": (255, 138, 154), "light_off": (110, 90, 70),
}

def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def px(d, pts, c):
    for p in pts:
        d.point(p, fill=P[c])

def save(img, name):
    img.save(f"{OUT}/{name}.png")

# ---------- background layers ----------
def wall():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], fill=P["wall"])
    for x in range(0, W, 12):  # subtle wallpaper stripes
        d.line([x, 0, x, H], fill=P["wall_dk"])
    d.rectangle([0, 104, 66, H - 1], fill=P["floor"])
    for x in range(0, 66, 10):
        d.line([x, 104, x, H], fill=P["floor_lt"])
    d.line([0, 104, 66, 104], fill=P["floor_lt"])
    d.line([66, 2, 196, 2], fill=P["frame"])  # light string wire
    return im

def window_outside():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([72, 8, 192, 76], fill=P["sky"])
    d.rectangle([72, 8, 192, 24], fill=P["sky_lt"])
    for tx, ty, h in [(84, 64, 18), (98, 66, 12), (150, 62, 20), (165, 64, 14), (182, 63, 16), (118, 66, 10)]:
        d.polygon([(tx, ty - h), (tx - 5, ty), (tx + 5, ty)], fill=P["far_tree"])
    d.polygon([(72, 66), (100, 60), (130, 64), (160, 58), (192, 62), (192, 76), (72, 76)], fill=P["snow"])
    return im

def window_frame():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([70, 6, 194, 78], outline=P["frame"], width=3)
    d.rectangle([131, 6, 133, 78], fill=P["frame"])
    d.rectangle([70, 41, 194, 43], fill=P["frame"])
    d.rectangle([68, 77, 196, 80], fill=P["sill"])
    for x in (74, 136):  # snow on mullion ledges
        d.line([x, 40, x + 54, 40], fill=P["snow"])
    return im

def tree():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([31, 98, 37, 106], fill=P["trunk"])
    d.rectangle([26, 104, 42, 110], fill=P["red"])
    d.line([26, 106, 42, 106], fill=P["white"])
    d.polygon([(34, 54), (9, 100), (59, 100)], fill=P["tree1"])
    d.polygon([(34, 36), (13, 76), (55, 76)], fill=P["tree2"])
    d.polygon([(34, 20), (18, 52), (50, 52)], fill=P["tree3"])
    for y0, y1, x0, x1 in [(52, 54, 18, 50), (76, 78, 13, 55)]:  # shadow under tiers
        d.line([x0 + 4, y0 + 1, x1 - 4, y0 + 1], fill=P["tree1"])
    d.line([20, 44, 48, 40], fill=P["garland"])
    d.line([16, 66, 52, 60], fill=P["garland"])
    d.line([12, 92, 56, 84], fill=P["garland"])
    px(d, [(34, 15), (33, 16), (34, 16), (35, 16), (31, 17), (32, 17), (33, 17), (34, 17), (35, 17), (36, 17), (37, 17),
           (32, 18), (33, 18), (34, 18), (35, 18), (36, 18), (33, 19), (35, 19), (32, 20), (36, 20)], "star")
    for (x, y, c) in [(28, 47, "red"), (40, 49, "blue"), (24, 70, "gold"), (44, 72, "red"), (34, 64, "blue"),
                      (20, 95, "red"), (32, 90, "gold"), (48, 95, "blue"), (38, 80, "red"), (26, 82, "blue"), (36, 34, "gold")]:
        d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=P[c])
        d.point((x - 1, y - 1), fill=P["white"])  # highlight
    return im

def desk():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([66, 66, 74, 102], fill=P["chair"])
    d.rectangle([64, 88, W - 1, 92], fill=P["desk"])
    d.rectangle([64, 93, W - 1, H - 1], fill=P["desk_dk"])
    d.line([64, 93, W - 1, 93], fill=P["frame"])
    for x in range(72, W, 26):
        d.line([x, 98, x + 14, 98], fill=P["desk"])
    # laptop
    d.rectangle([118, 86, 152, 87], fill=P["laptop"])
    d.line([118, 88, 152, 88], fill=P["laptop_dk"])
    d.polygon([(148, 87), (151, 87), (161, 64), (158, 63)], fill=P["laptop_dk"])
    d.line([157, 64, 147, 86], fill=P["screen_glow"])
    # mug
    d.rectangle([166, 79, 173, 87], fill=P["red"])
    d.line([166, 82, 173, 82], fill=P["white"])
    d.line([166, 79, 173, 79], fill=P["mouth"])
    px(d, [(174, 81), (175, 82), (175, 83), (175, 84), (174, 85)], "red")
    return im

def girl_body():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rectangle([91, 63, 95, 69], fill=P["skin_dk"])
    d.polygon([(76, 100), (75, 80), (81, 71), (90, 67), (100, 69), (106, 76), (109, 88), (110, 92), (76, 92)], fill=P["sweater"])
    d.polygon([(76, 92), (75, 82), (80, 76), (82, 92)], fill=P["sweater_dk"])
    for y in (78, 84, 90):  # knit pattern rows
        for x in range(79, 108, 3):
            d.point((x, y), fill=P["knit"])
    d.polygon([(87, 68), (96, 68), (99, 70), (86, 71)], fill=P["white"])  # collar
    # arm reaching to keyboard
    d.polygon([(99, 74), (106, 78), (114, 82), (127, 84), (127, 88), (112, 88), (102, 84), (97, 79)], fill=P["sweater_dk"])
    d.rectangle([124, 84, 127, 88], fill=P["white"])
    return im

# ---------- animated layers (4-frame loop) ----------
HEAD_OFF = [(0, 0), (1, 0), (1, 1), (1, 0)]

def girl_head(f):
    im = canvas(); d = ImageDraw.Draw(im)
    ox, oy = HEAD_OFF[f]
    def P_(pts): return [(x + ox, y + oy) for x, y in pts]
    d.polygon(P_([(81, 54), (79, 70), (84, 74), (89, 66), (88, 58)]), fill=P["hair"])
    d.ellipse([80 + ox, 46 + oy, 98 + ox, 64 + oy], fill=P["hair"])
    d.ellipse([88 + ox, 49 + oy, 103 + ox, 66 + oy], fill=P["skin"])
    d.polygon(P_([(87, 50), (94, 46), (101, 49), (104, 54), (100, 53), (96, 54), (92, 52), (89, 57)]), fill=P["hair"])
    px(d, P_([(85, 52), (84, 55), (85, 58)]), "hair_lt")
    px(d, P_([(99, 56), (99, 57), (100, 56), (100, 57), (101, 55)]), "hair")
    px(d, P_([(99, 56)]), "white")
    px(d, P_([(97, 61), (98, 61)]), "blush")
    px(d, P_([(102, 63), (101, 64)]), "mouth")
    px(d, P_([(104, 59), (104, 60)]), "skin"); px(d, P_([(103, 61)]), "skin_dk")
    # santa hat
    d.polygon(P_([(82, 49), (86, 40), (94, 37), (101, 47)]), fill=P["red"])
    d.polygon(P_([(89, 39), (81, 37), (77, 43), (80, 44), (83, 40), (91, 41)]), fill=P["red"])
    d.polygon(P_([(81, 48), (101, 45), (102, 49), (82, 52)]), fill=P["white"])
    d.ellipse([74 + ox, 42 + oy, 79 + ox, 47 + oy], fill=P["white"])
    return im

def girl_hands(f):
    im = canvas(); d = ImageDraw.Draw(im)
    l_up, r_up = [(1, 0), (0, 1), (0, 0), (1, 1)][f]
    d.rectangle([128, 85 - l_up, 131, 86 - l_up], fill=P["skin"])
    d.rectangle([133, 85 - r_up, 136, 86 - r_up], fill=P["skin"])
    d.point((131, 86 - l_up), fill=P["skin_dk"]); d.point((136, 86 - r_up), fill=P["skin_dk"])
    return im

def steam(f):
    im = canvas(); d = ImageDraw.Draw(im)
    wisp = [(0, 0), (-1, -1), (-1, -2), (0, -3), (1, -4), (1, -5), (0, -6)]
    for i, bx in enumerate((168, 171)):
        rise = (f + i * 2) % 4
        for k, (dx, dy) in enumerate(wisp):
            y = 77 + dy - rise * 2
            if y < 66 or k > 6 - rise:  # fade out at top
                continue
            a = 255 - rise * 40
            d.point((bx + dx, y), fill=(*P["steam"], a))
    return im

# ---------- procedural layers (drawn by the ESP32 in code) ----------
STRING_LIGHTS = [(x, 3 + (i % 2)) for i, x in enumerate(range(70, 196, 8))]
TREE_LIGHTS = [(24, 44), (31, 43), (44, 41), (20, 66), (30, 64), (40, 62), (49, 61), (16, 91), (26, 89), (37, 87), (46, 86), (54, 84)]

def lights_layer(t):
    im = canvas(); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(STRING_LIGHTS + TREE_LIGHTS):
        on = ((t // 3) + i) % 3 != 0
        col = P["light_y"] if i % 2 == 0 else P["light_p"]
        d.point((x, y), fill=col if on else P["light_off"])
        if on and i < len(STRING_LIGHTS):
            d.point((x, y + 1), fill=col)
    return im

random.seed(7)
FLAKES = [[random.uniform(73, 191), random.uniform(9, 75), random.uniform(0.3, 0.9), random.random() < 0.3] for _ in range(34)]

def snow_layer():
    im = canvas(); d = ImageDraw.Draw(im)
    for fl in FLAKES:
        x, y, v, big = fl
        fl[1] += v; fl[0] += 0.15
        if fl[1] > 75: fl[1] = 9; fl[0] = random.uniform(73, 191)
        if fl[0] > 191: fl[0] = 73
        xi, yi = int(fl[0]), int(fl[1])
        if 72 <= xi <= 192 and 8 <= yi <= 76 and not (130 <= xi <= 134) and not (40 <= yi <= 44):
            d.point((xi, yi), fill=P["white"])
            if big and xi + 1 <= 192:
                d.point((xi + 1, yi), fill=P["white"])
    return im

# ---------- build ----------
static = [("01_wall", wall()), ("02_window_outside", window_outside()), ("03_window_frame", window_frame()),
          ("04_tree", tree()), ("05_girl_body", girl_body()), ("06_desk_laptop_mug", desk())]
for n, im in static:
    save(im, n)

bg = canvas()
for _, im in static:
    bg = Image.alpha_composite(bg, im)
save(bg, "background_flat")

anims = {"07_girl_head": girl_head, "08_girl_hands": girl_hands, "09_steam": steam}
for n, fn in anims.items():
    sheet = Image.new("RGBA", (W * 4, H), (0, 0, 0, 0))
    for f in range(4):
        fr = fn(f)
        sheet.paste(fr, (f * W, 0))
    save(sheet, f"{n}_sheet_4frames")

# preview: background + snow behind frame order handled by drawing snow between outside & frame
outside_stack = Image.alpha_composite(wall(), window_outside())
front_static = canvas()
for _, im in static[2:]:
    front_static = Image.alpha_composite(front_static, im)

frames = []
for t in range(96):
    im = Image.alpha_composite(outside_stack, snow_layer())
    im = Image.alpha_composite(im, front_static)
    im = Image.alpha_composite(im, lights_layer(t))
    im = Image.alpha_composite(im, girl_head((t // 6) % 4))
    im = Image.alpha_composite(im, girl_hands(t % 4))
    im = Image.alpha_composite(im, steam((t // 3) % 4))
    frames.append(im.convert("RGB").resize((W * 4, H * 4), Image.NEAREST))

frames[0].save(f"{OUT}/preview_800x480.png")
frames[0].save(f"{OUT}/preview_800x480.gif", save_all=True, append_images=frames[1:], duration=80, loop=0)

full = Image.alpha_composite(outside_stack, front_static)
for f in (lights_layer(0), girl_head(0), girl_hands(0), steam(0)):
    full = Image.alpha_composite(full, f)
save(full, "scene_200x120_frame0")
print("done")
