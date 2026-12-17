"""Draw the extra poses (looking at the snow, sipping) as sprite sheets.

    python tools/make_poses.py        (needs Pillow)

Heads are derived from the existing head sheet. Running this overwrites sheets
10-12, so skip it if you have edited those by hand.
"""
from pathlib import Path

from PIL import Image, ImageDraw

ART = Path(__file__).resolve().parent.parent / "holiday_scene_layers"
W, H = 200, 120

RED, WHITE, RIM = (216, 52, 74), (244, 244, 244), (160, 80, 90)
SLEEVE, SLEEVE_EDGE = (200, 40, 60), (130, 22, 42)
SKIN, SKIN_DK, BLUSH = (246, 211, 189), (232, 184, 160), (242, 154, 166)
HAIR, HAIR_LT = (42, 33, 64), (70, 56, 100)


def canvas():
    im = Image.new("RGBA", (W, H))
    return im, ImageDraw.Draw(im)


def save(frames, name):
    sheet = Image.new("RGBA", (W * len(frames), H))
    for i, f in enumerate(frames):
        sheet.paste(f, (i * W, 0))
    sheet.save(ART / f"{name}.png")


def shifted(im, dx, dy):
    out = Image.new("RGBA", (W, H))
    out.paste(im, (dx, dy))
    return out


HEAD = Image.open(ART / "07_girl_head_sheet_4frames.png").convert("RGBA").crop((0, 0, W, H))


# ---------- looking out of the window ----------
def head_turning():
    """Halfway: hair sweeps over the near part of the face."""
    im = HEAD.copy(); d = ImageDraw.Draw(im)
    d.polygon([(88, 52), (95, 51), (97, 56), (96, 63), (92, 67), (87, 67)], fill=HAIR)
    d.rectangle([97, 54, 101, 62], fill=SKIN)
    d.line([101, 55, 101, 57], fill=HAIR)
    d.point((100, 61), fill=BLUSH)
    return im


def head_back():
    """Facing the window: only hair and hat are visible."""
    im, d = canvas()
    d.ellipse([81, 46, 102, 66], fill=HAIR)
    d.polygon([(81, 56), (80, 70), (84, 73), (91, 74), (98, 73), (102, 70), (102, 56)], fill=HAIR)
    for pts in ([(85, 55), (84, 60), (85, 66)], [(91, 56), (91, 62), (90, 69)], [(97, 55), (98, 60), (97, 66)]):
        d.line(pts, fill=HAIR_LT)
    hat = HEAD.load(); px = im.load()
    for y in range(H):  # keep the hat from the normal head
        for x in range(W):
            if hat[x, y][3] and (hat[x, y][:3] == RED or (hat[x, y][:3] == WHITE and y < 53)):
                px[x, y] = hat[x, y]
    return im


# ---------- sipping ----------
# Sheet 11 is: eyes closed, leaning a little, leaning far (to reach the mug).
def head_sip():
    """Eyes closed."""
    im = HEAD.copy(); d = ImageDraw.Draw(im)
    d.rectangle([99, 55, 101, 57], fill=SKIN)
    d.line([98, 57, 101, 57], fill=HAIR)
    return im


def arm(d, pts):
    """Near sleeve through pts (shoulder..wrist) with a dark outline and white cuff."""
    def limb(width, color):
        d.line(pts, fill=color, width=width, joint="curve")
        for x, y in pts[:-1]:
            r = width // 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)
    limb(8, SLEEVE_EDGE)
    limb(6, SLEEVE)
    x, y = pts[0]
    d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=SLEEVE)  # blend the shoulder into the body


def mug(d, x, y):
    d.rectangle([x, y, x + 7, y + 8], fill=RED)
    d.line([x, y + 3, x + 7, y + 3], fill=WHITE)
    d.line([x, y, x + 7, y], fill=RIM)
    d.point([(x + 8, y + 2), (x + 9, y + 3), (x + 9, y + 4), (x + 9, y + 5), (x + 8, y + 6)], fill=RED)


def resting_hand(d):
    d.rectangle([128, 85, 131, 86], fill=SKIN)
    d.point((131, 86), fill=SKIN_DK)


def arm_frames():
    frames = []
    for pts, cuff, hand, mug_at in [
        ([(93, 76), (111, 82), (133, 77)], [132, 73, 135, 80], [136, 74, 140, 78], None),
        ([(99, 77), (126, 81), (157, 81)], [156, 77, 159, 84], [160, 79, 166, 83], None),
        ([(91, 76), (108, 84), (126, 76)], [125, 72, 128, 79], [129, 73, 133, 77], (131, 69)),
        ([(91, 76), (104, 84), (110, 73)], [107, 70, 114, 73], [107, 66, 112, 69], (104, 60)),
    ]:
        im, d = canvas()
        resting_hand(d)
        arm(d, pts)
        d.rectangle([0, 88, W, H], fill=(0, 0, 0, 0))  # stay behind the desk edge
        d.rectangle(cuff, fill=WHITE)
        if mug_at:
            mug(d, *mug_at)
        d.rectangle(hand, fill=SKIN)
        d.line([hand[0], hand[3], hand[2], hand[3]], fill=SKIN_DK)
        frames.append(im)
    return frames


if __name__ == "__main__":
    back = head_back()
    save([head_turning(), back, shifted(back, 0, 1)], "10_head_look_sheet_3frames")
    save([head_sip(), shifted(HEAD, 2, 0), shifted(HEAD, 5, 2)], "11_head_sip_sheet_3frames")
    save(arm_frames(), "12_sip_arm_sheet_4frames")
    print("wrote sheets 10-12")
