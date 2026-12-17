#!/usr/bin/env python3
"""《赤峡邮路》示教图。只需 Pillow；所有坐标都是逻辑像素。不会改游戏素材。"""

from math import sin, cos, pi, tau
from pathlib import Path
from random import Random
from PIL import Image, ImageChops, ImageDraw, ImageColor

HERE = Path(__file__).resolve().parent
OUT = HERE / "img"
SIZE = (96, 88)
SCENE = (320, 152)
ORIGIN = (41, 34)  # 轮胎底部 (48,83) 落在场景 (89,117)
INK = "#211e38"
# 从暗到亮；颜色的名字是材质，不是色相，换主题时不必改形状。
JADE = ["#15304a", "#14536a", "#127783", "#15a397", "#50cfaf", "#baf5cc"]
BRASS = ["#773443", "#b34f32", "#e78633", "#ffbd46", "#ffe986", "#fffee0"]
CLOTH = ["#7c2142", "#ae2642", "#e64037", "#ff6940", "#ffa05a"]
PAPER = ["#a66455", "#e7a565", "#ffdb92", "#fff2c2", "#ffffe9"]
IRON = ["#353352", "#4a4d6b", "#627791", "#a3c0c6", "#d7ede3"]
DIODE = "#9affdc"


def pixels(im):
    if hasattr(im, "get_flattened_data"):
        return im.get_flattened_data()
    return im.getdata()


def blank(size=SIZE):
    return Image.new("RGBA", size)


class Pen:
    """盒子用宽高；椭圆用半径。Pillow 矩形两端都计入。"""

    def __init__(self, image):
        self.d = ImageDraw.Draw(image)

    def box(self, x, y, w, h, color):
        if w > 0 and h > 0:
            self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=color)

    def oval(self, x, y, rx, ry, color):
        self.d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=color)

    def poly(self, points, color):
        self.d.polygon(points, fill=color)

    def line(self, points, color, w=1):
        self.d.line(points, fill=color, width=w)

    def dot(self, x, y, color):
        self.d.point((x, y), fill=color)


def shift(mask, dx, dy):
    """剪裁平移，越界补零。不要把右边的像素卷回左边。"""
    result = Image.new("L", mask.size)
    result.paste(mask, (dx, dy))
    return result


def rim(image, color=INK, diagonal=False):
    """先合并部件再对轮廓扩一像素，避免在每个基本形之间拉黑线。"""
    a = image.getchannel("A")
    mask = a.copy()
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if abs(x) + abs(y) == 1 or (diagonal and x * y):
                mask = ImageChops.lighter(mask, shift(a, x, y))
    result = Image.new("RGBA", image.size, color)
    result.putalpha(mask)
    result.alpha_composite(image)
    return result


def wheel(detail):
    im = blank()
    p = Pen(im)
    # 固定接地点。轮毂的高光只画在上弧，别把轮胎也画成金属。
    for x, y, r, c in [
        (48, 71, 11, INK),
        (48, 70, 10, IRON[0]),
        (49, 71, 9, INK),
        (49, 71, 7, IRON[1]),
        (49, 71, 6, BRASS[1]),
        (49, 70, 5, BRASS[3]),
        (49, 70, 3, INK),
        (49, 70, 2, IRON[2]),
    ]:
        p.oval(x, y, r, r, c)
    if detail:
        p.line([(38, 68), (39, 65), (42, 62)], IRON[2])
        p.box(43, 68, 2, 3, BRASS[4])
        p.box(48, 68, 2, 1, IRON[4])
        p.box(57, 71, 2, 3, IRON[1])
        p.dot(55, 77, IRON[2])
    return im


def ribbon(phase, detail):
    """两条布尾。u=0 是固定端；次级波的振幅随距离增加。"""
    im = blank()
    p = Pen(im)
    for j, length in [(1, 25), (0, 33)]:
        top, bottom = [], []
        for i in range(length + 1):
            u = i / length
            y = 49 + (6 if j else -5) * u + (3 + j) * u * sin(tau * (1.18 * u - phase) - 0.6 * j)
            x, y = 39 - i, round(y)
            half = round((3.1 if j else 4.5) * (1 - 0.35 * u))
            top.append((x, y - half))
            bottom.append((x, y + half))
        notch = (top[-1][0] + 3, (top[-1][1] + bottom[-1][1]) // 2)
        p.poly(top + [notch] + bottom[::-1], CLOTH[1 - j])
        p.poly(top + [notch] + [(x, y - 2) for x, y in bottom[::-1]], CLOTH[2 - j])
        p.line(top, CLOTH[4 - j])
        p.line(bottom, CLOTH[0])
        if detail:
            p.line([(x, y + 1) for x, y in top[14:21]], CLOTH[3 - j])
            for n in (-7, -9):
                x, y = top[n]
                p.line([(x, y + 1), (x - 2, bottom[n][1] - 2)], BRASS[4 - j])
    return im


def chassis(detail):
    im = blank()
    p = Pen(im)
    # 后置邮包、主机箱、车轴叉、围领。先后顺序表示遮挡，不用透视线解释。
    p.poly([(21, 47), (36, 46), (41, 62), (37, 69), (24, 69), (21, 65)], BRASS[0])
    p.box(22, 48, 13, 16, BRASS[2])
    p.box(22, 48, 12, 5, BRASS[3])
    p.box(22, 54, 12, 2, BRASS[1])
    p.box(25, 47, 3, 19, BRASS[0])
    p.box(25, 54, 4, 4, INK)
    p.box(26, 55, 2, 2, BRASS[4])
    p.poly([(33, 45), (59, 45), (67, 55), (64, 66), (58, 70), (35, 70), (30, 65), (29, 55)], INK)
    p.poly([(34, 47), (58, 47), (65, 55), (63, 65), (57, 68), (35, 68), (31, 63), (31, 54)], JADE[1])
    p.poly([(34, 48), (59, 48), (62, 60), (58, 64), (35, 64), (31, 60), (31, 54)], JADE[3])
    p.line([(31, 58), (33, 52), (40, 51)], JADE[4], 2)
    p.box(35, 65, 22, 2, JADE[2])
    p.poly([(36, 66), (41, 62), (55, 62), (60, 68), (58, 71), (55, 68), (42, 68), (37, 71)], INK)
    p.line([(37, 68), (42, 64), (54, 64), (59, 68)], BRASS[2], 2)
    p.line([(37, 67), (42, 63), (53, 63)], BRASS[4])
    p.box(42, 65, 10, 1, BRASS[3])
    p.poly([(31, 43), (66, 42), (65, 49), (50, 54), (34, 51), (30, 48)], CLOTH[0])
    p.poly([(32, 44), (65, 43), (62, 48), (50, 51), (34, 49)], CLOTH[2])
    p.line([(34, 46), (48, 49), (58, 48)], CLOTH[3], 2)
    if detail:
        p.box(24, 49, 7, 1, BRASS[4])
        p.box(23, 60, 1, 3, BRASS[3])
        p.box(32, 59, 2, 1, JADE[5])
        for i in range(3):
            p.box(34 + i * 3, 55, 2, 5, JADE[1])
        p.box(46, 48, 5, 1, CLOTH[4])
        p.dot(57, 67, BRASS[5])
    return im


def helmet(detail, blink=False, happy=False):
    im = blank()
    p = Pen(im)
    # 信标与薄翼在壳后；头壳的亮面偏左上，内嵌屏的下沿接反光。
    p.line([(47, 17), (43, 8)], INK, 3)
    p.line([(46, 15), (43, 8)], BRASS[3])
    for x, y, r, c in [(42, 8, 4, BRASS[1]), (42, 7, 3, BRASS[3]), (41, 6, 2, BRASS[4])]:
        p.oval(x, y, r, r, c)
    p.oval(73, 34, 5, 8, BRASS[1])
    p.oval(74, 33, 4, 6, BRASS[3])
    p.poly(
        [
            (27, 27),
            (30, 21),
            (36, 16),
            (45, 13),
            (59, 13),
            (67, 16),
            (73, 22),
            (76, 29),
            (76, 39),
            (72, 45),
            (63, 48),
            (40, 48),
            (31, 44),
            (27, 39),
        ],
        JADE[0],
    )
    p.poly(
        [
            (28, 27),
            (31, 21),
            (37, 16),
            (46, 13),
            (58, 13),
            (67, 16),
            (72, 22),
            (75, 29),
            (73, 41),
            (66, 45),
            (39, 45),
            (28, 38),
        ],
        JADE[2],
    )
    p.poly(
        [
            (29, 27),
            (34, 19),
            (41, 15),
            (49, 13),
            (58, 13),
            (66, 16),
            (71, 21),
            (73, 26),
            (63, 24),
            (40, 30),
            (29, 35),
        ],
        JADE[3],
    )
    p.poly([(29, 27), (35, 18), (44, 14), (58, 13), (65, 16), (47, 16), (39, 20), (34, 26)], JADE[4])
    p.line([(34, 20), (38, 17), (45, 14), (56, 13)], JADE[5])
    # 黄铜包边上的折射断点比再加一圈同心椭圆更有金属感。
    p.poly(
        [
            (36, 30),
            (43, 25),
            (55, 23),
            (69, 23),
            (75, 27),
            (76, 38),
            (71, 44),
            (64, 46),
            (44, 46),
            (37, 42),
        ],
        INK,
    )
    p.poly(
        [
            (37, 30),
            (44, 26),
            (55, 24),
            (69, 24),
            (74, 27),
            (75, 38),
            (70, 43),
            (64, 45),
            (44, 45),
            (38, 41),
        ],
        BRASS[1],
    )
    p.poly(
        [(37, 30), (44, 26), (55, 24), (69, 24), (74, 27), (75, 36), (69, 41), (46, 43), (38, 39)], BRASS[3]
    )
    p.line([(38, 30), (44, 26), (56, 24), (69, 24), (73, 26)], BRASS[4])
    p.poly(
        [
            (40, 31),
            (45, 28),
            (56, 26),
            (68, 26),
            (72, 29),
            (73, 37),
            (69, 41),
            (63, 43),
            (47, 43),
            (41, 40),
        ],
        INK,
    )
    p.poly(
        [(42, 35), (46, 31), (54, 30), (71, 31), (71, 37), (67, 40), (63, 41), (48, 41), (43, 39)], JADE[0]
    )
    p.line([(45, 39), (49, 41), (64, 41), (68, 40)], JADE[1])
    for x, y in [(52, 35), (66, 34)]:
        if blink:
            p.box(x - 2, y + 1, 5, 1, DIODE)
        elif happy:
            p.line([(x - 3, y + 1), (x - 1, y - 2), (x + 1, y - 2), (x + 3, y + 1)], DIODE, 2)
        else:
            p.box(x - 2, y - 2, 5, 5, JADE[2])
            p.box(x - 1, y - 3, 3, 7, DIODE)
            p.box(x - 1, y - 3, 2, 3, PAPER[4])
    # 短翼压在圆形耳轴后面。三个羽尖长度不同，负形比羽毛纹理重要。
    p.poly(
        [
            (34, 29),
            (23, 23),
            (13, 21),
            (14, 26),
            (19, 30),
            (17, 30),
            (20, 34),
            (24, 35),
            (22, 36),
            (26, 39),
            (35, 38),
        ],
        BRASS[0],
    )
    for pts in [
        [(14, 22), (23, 24), (33, 30), (29, 32), (21, 29), (16, 26)],
        [(18, 30), (23, 30), (33, 33), (29, 35), (22, 33)],
        [(23, 36), (32, 35), (32, 38), (27, 38)],
    ]:
        p.poly(pts, PAPER[2])
        p.line(pts[:3], PAPER[4])
    for x, y, r, c in [
        (34, 34, 9, INK),
        (34, 34, 8, BRASS[1]),
        (34, 33, 7, BRASS[3]),
        (34, 33, 5, BRASS[0]),
        (34, 33, 4, JADE[2]),
        (33, 32, 3, JADE[4]),
    ]:
        p.oval(x, y, r, r, c)
    if detail:
        p.box(40, 5, 2, 2, PAPER[4])
        p.box(41, 8, 4, 1, CLOTH[3])
        p.box(42, 9, 3, 1, CLOTH[1])
        p.line([(50, 14), (46, 17), (44, 22), (44, 24)], JADE[2])
        p.box(45, 19, 1, 4, JADE[4])
        p.box(36, 21, 5, 1, JADE[5])
        p.box(38, 20, 4, 1, JADE[5])
        p.box(42, 18, 2, 1, JADE[5])
        p.box(54, 18, 11, 1, JADE[2])
        p.box(56, 19, 9, 1, JADE[4])
        p.box(59, 16, 2, 6, BRASS[3])
        p.box(57, 18, 6, 2, BRASS[4])
        p.box(59, 18, 2, 2, PAPER[4])
        p.box(51, 25, 6, 1, PAPER[4])
        p.box(46, 26, 3, 1, PAPER[4])
        p.box(43, 29, 4, 1, JADE[2])
        p.box(47, 28, 5, 1, JADE[1])
        p.box(47, 38, 3, 1, CLOTH[3])
        p.box(68, 37, 2, 1, CLOTH[3])
        p.box(57, 38, 2, 1, DIODE)
        p.box(59, 39, 2, 1, DIODE)
        p.dot(61, 38, DIODE)
        p.box(32, 31, 2, 2, JADE[5])
        p.line([(28, 31), (31, 27), (35, 26)], BRASS[4], 2)
        p.box(32, 26, 4, 1, PAPER[4])
        p.box(33, 40, 4, 1, BRASS[2])
        p.box(56, 44, 6, 1, BRASS[4])
        # 局部随机流：无论画第几帧，铜锈都留在相同的局部坐标。
        rng = Random(817)
        for _ in range(6):
            p.dot(rng.randint(49, 55), rng.randint(18, 22), JADE[2])
    return im


def parcel(detail):
    im = blank()
    p = Pen(im)
    # 纸张的大平面保持干净，体积靠一条折边、一粒封蜡和手套造成。
    p.poly([(45, 52), (72, 48), (75, 64), (48, 68)], BRASS[0])
    p.poly([(46, 52), (72, 49), (74, 63), (48, 67)], PAPER[2])
    p.poly([(48, 66), (59, 56), (73, 63)], PAPER[3])
    p.line([(48, 65), (58, 55), (73, 62)], PAPER[1])
    p.line([(46, 53), (60, 60), (72, 50)], PAPER[0], 2)
    p.poly([(46, 52), (72, 49), (60, 58)], PAPER[3])
    p.line([(46, 52), (72, 49)], PAPER[4])
    for x, y, r, c in [(60, 58, 3, CLOTH[0]), (60, 57, 3, CLOTH[2]), (59, 56, 1, CLOTH[4])]:
        p.oval(x, y, r, r, c)
    for x, y, r, c in [
        (44, 61, 7, INK),
        (44, 61, 6, BRASS[1]),
        (43, 60, 5, BRASS[3]),
        (42, 59, 3, BRASS[4]),
        (47, 60, 4, INK),
        (48, 60, 3, JADE[2]),
        (48, 59, 2, JADE[4]),
    ]:
        p.oval(x, y, r, r, c)
    if detail:
        p.box(41, 57, 3, 1, PAPER[4])
        p.box(47, 58, 2, 1, JADE[5])
        p.box(59, 56, 2, 1, BRASS[4])
        p.box(65, 61, 5, 1, PAPER[1])
        p.box(68, 60, 3, 1, PAPER[1])
        p.dot(50, 54, PAPER[4])
    return im


# 24 格待机、8 格递信。偏移表按屏幕 y 记，负值向上；主动作与跟随错峰。
HEAD = [0] * 3 + [-1] * 6 + [0] * 6 + [1] * 6 + [0] * 3 + [1, 2, 1, -1, -2, -1, 0, 0]
HAND = [0] * 5 + [-1] * 6 + [0] * 13 + [1, 2, -1, -4, -4, -2, 0, 0]
REACH = [0] * 24 + [-1, -1, 3, 8, 9, 7, 3, 0]


def courier(frame=0, stage=3, blink=None):
    detail = stage >= 3
    closed = frame == 14 if blink is None else blink
    image = blank()
    phase = frame / 24 if frame < 24 else frame / 8
    parts = [
        (wheel(detail), 0, 0),
        (ribbon(phase, detail), 0, 0),
        (chassis(detail), 0, 0),
        (helmet(detail, closed, 27 <= frame <= 29), 0, HEAD[frame]),
        (parcel(detail), REACH[frame], HAND[frame]),
    ]
    for part, dx, dy in parts:
        if dx > 2:  # 伸手时补画连接袖管；长信封运动不靠拉伸 PNG。
            pen = Pen(image)
            pen.line([(40, 61), (44 + dx, 61 + dy)], JADE[0], 9)
            pen.line([(40, 60), (44 + dx, 60 + dy)], JADE[3], 6)
            pen.line([(41, 58), (44 + dx, 58 + dy)], JADE[4], 1)
        image.alpha_composite(part, (dx, dy))
    if stage == 1:  # 材质索引：不根据明度猜哪块是金属。
        lut = {}
        for ramp in (JADE, BRASS, CLOTH, PAPER, IRON):
            for c in ramp:
                lut[ImageColor.getrgb(c) + (255,)] = ImageColor.getrgb(ramp[len(ramp) // 2]) + (255,)
        lut[ImageColor.getrgb(JADE[0]) + (255,)] = ImageColor.getrgb(INK) + (255,)
        image.putdata([lut.get(px, px) for px in pixels(image)])
    result = rim(image)
    if stage == 0:
        result.paste(INK, (0, 0, *SIZE), result.getchannel("A"))
    return result


def enlarged(im, factor=3):
    return im.resize((im.width * factor, im.height * factor), Image.Resampling.NEAREST)


# 每张场景两套材质表：不对最终画面统一压暗。索引越大越亮。
DAY = {
    "sky": ["#627bc1", "#aba1ce", "#ffb092", "#ffd186", "#ffe0a1"],
    "cloud": ["#e78f89", "#ffc491", "#ffe5ae", "#fff2cb"],
    "sun": ["#ffc187", "#ffda92", "#fff8c9"],
    "far": ["#d88382", "#e69683", "#f5af84", "#ffca8a"],
    "mid": ["#a15168", "#bc5e62", "#db6953", "#ed8c5e", "#ffb664"],
    "rock": ["#683f60", "#933e56", "#c54b43", "#ee6a38", "#fc9946", "#ffcc74"],
    "land": ["#9e4652", "#cc5d42", "#e97945", "#f99450", "#fdaa59", "#ffd27d"],
    "road": ["#d97143", "#ffb967", "#ffcf80", "#ffde94"],
    "leaf": ["#2a324c", "#165059", "#20706a", "#519272", "#b8bf64", "#efe080"],
    "post": ["#4b3046", "#a84038", "#ea4a29", "#fe943c", "#ffce7e", "#fff0b3", "#24727b"],
    "lit": ["#67404c", "#3c3c54", "#7bb6ad"],
    "near": ["#382941", "#5d324a", "#883948", "#ac4640", "#d86238", "#ff9951"],
    "shadow": ["#af534c", "#8d4454", "#653851"],
}
NIGHT = {
    "sky": ["#161942", "#303376", "#4356a3", "#567bc3", "#e58caa"],
    "cloud": ["#384181", "#5256a2", "#787cc1", "#a5a9db"],
    "sun": ["#5c6eb5", "#849bd3", "#fff4c7"],
    "far": ["#494988", "#5258a0", "#676bb4", "#8c8bc3"],
    "mid": ["#2d3167", "#3c407c", "#47487f", "#695f9d", "#9983b2"],
    "rock": ["#1d254c", "#2c2d5e", "#3b3a74", "#544889", "#7469af", "#b19dda"],
    "land": ["#303061", "#42427c", "#535092", "#685b97", "#8a73a7", "#ab92c4"],
    "road": ["#62538a", "#927ab2", "#a18ac3", "#bda4cf"],
    "leaf": ["#161c3d", "#182652", "#1a3d62", "#286688", "#5c91ad", "#8cc5cf"],
    "post": ["#201b43", "#542754", "#9b3f59", "#f27357", "#b68e99", "#ded1cc", "#28517c"],
    "lit": ["#e16a39", "#ffaf39", "#fff698"],
    "near": ["#100f2b", "#18183a", "#23204a", "#352a63", "#523d76", "#926091"],
    "shadow": ["#41356c", "#312958", "#201e45"],
}


def sky(im, colors, night):
    p = Pen(im)
    rng = Random(307)
    stops = [ImageColor.getrgb(c) for c in colors["sky"]]
    for y in range(98):
        u = y * 3.99 / 97
        i = int(u)
        c = tuple(round(a + (b - a) * (u - i)) for a, b in zip(stops[i], stops[i + 1]))
        p.box(0, y, 320, 1, c)
    if night:
        stars = Random(40)
        for _ in range(110):
            x, y = stars.randrange(320), stars.randrange(59)
            p.dot(x, y, stars.choice(["#7374bb", "#b7c6e9", "#fff0b8"]))
        for x, y in [(123, 16), (277, 33), (71, 29), (26, 9), (216, 22)]:
            p.box(x - 1, y, 3, 1, "#fff9b4")
            p.box(x, y - 1, 1, 3, "#fff9b4")
    for r, c in zip(([16, 14, 12] if night else [24, 21, 19]), colors["sun"]):
        p.oval(186, 40, r, r, c)
    if night:
        for x, y, w in [(180, 37, 3), (182, 39, 2), (190, 46, 4), (188, 34, 2)]:
            p.box(x, y, w, 2, "#ffdb9c")
    # 高原薄云：先定长短与留白，再求形体内侧亮边。
    c = colors["cloud"]
    for x, y, w, h in [
        (-10, 30, 67, 4),
        (3, 35, 30, 1),
        (35, 19, 50, 2),
        (108, 38, 61, 5),
        (125, 43, 32, 2),
        (190, 51, 50, 3),
        (243, 19, 84, 6),
        (276, 27, 37, 2),
        (-5, 55, 56, 4),
    ]:
        cloud = blank(SCENE)
        q = Pen(cloud)
        q.box(x, y, w, 1, c[1])
        q.box(x + w // 6, y - h // 2, w * 3 // 4, h // 2 + 1, c[1])
        for j in range(6):
            rx = rng.randint(3, max(3, w // 5))
            ry = rng.randint(1, h)
            q.oval(x + w // 4 + j * w // 10, y, rx, ry, c[1])
        a = cloud.getchannel("A")
        a.paste(0, (0, y + 1, 320, 152))
        im.paste(c[1], (0, 0, *SCENE), a)
        light = ImageChops.subtract(a, shift(a, 1, 2))
        im.paste(c[3], (0, 0, *SCENE), light)
        p.box(x + w // 2, y + 1, w // 4, 1, c[0])
        p.box(x - 7, y, 5, 1, c[2])
    for _ in range(32):
        x, y = rng.randint(-10, 315), rng.randint(27, 66)
        p.box(x, y, rng.randint(3, 19), 1, rng.choice(c[:3]))
    if not night:
        for x, y, k in [(131, 22, 3), (142, 18, 4), (151, 24, 2)]:
            for side in (-1, 1):
                p.line([(x, y), (x + side * k, y - 2), (x + side * (k + 2), y - 2)], "#845574")


def mesa(p, x, y, w, h, ramp, rng):
    """先画平顶陡壁的负形；只在垂直裂面附近生成纹理。"""
    a, b, foot = x + w // 5, x + w * 4 // 5, y + h
    p.poly(
        [
            (x - 6, foot),
            (x + 2, foot - h // 5),
            (a - 3, foot - h // 3),
            (a, y + 4),
            (a + 3, y),
            (b - 2, y),
            (b, y + 3),
            (b + 3, foot - h // 3),
            (x + w + 8, foot),
        ],
        ramp[0],
    )
    p.poly(
        [
            (x - 4, foot),
            (a - 3, foot - h // 3),
            (a, y + 3),
            (a + 3, y),
            (x + w // 2, y),
            (x + w // 2 + 2, y + h // 2),
            (x + w // 2 - 4, foot),
        ],
        ramp[1],
    )
    p.poly(
        [
            (a - 3, foot - h // 3),
            (a, y + 3),
            (a + 3, y),
            (x + w * 2 // 5, y),
            (x + w * 2 // 5 - 1, y + h // 2),
        ],
        ramp[2],
    )
    for xx in range(a, b, 3):
        yy = y + rng.randint(0, 3)
        k = 2 if xx < a + w // 4 else 1
        p.box(xx, yy, rng.randint(1, 3), rng.randint(3, max(4, h * 2 // 3)), ramp[k])
        if rng.random() < 0.48:
            p.box(xx, yy, 1, rng.randint(2, max(3, h // 3)), ramp[k + 1])
    p.box(a - 1, y + 3, b - a + 2, 2, ramp[2])
    p.box(a + 2, y, b - a - 3, 2, ramp[2])
    p.box(a + 2, y, b - a - 4, 1, ramp[-1])
    p.box(a - 1, y + 3, (b - a) // 2, 1, ramp[-1])
    for j in range(3):
        p.box(a - 2, y + h // 2 + j * 3, rng.randint(3, max(4, w // 3)), 1, ramp[1])


def valley(im, colors):
    p = Pen(im)
    rng = Random(59)
    c = colors["far"]
    p.poly(
        [
            (0, 78),
            (53, 67),
            (109, 80),
            (136, 75),
            (148, 77),
            (178, 64),
            (211, 79),
            (246, 69),
            (273, 77),
            (310, 67),
            (320, 66),
            (320, 108),
            (0, 108),
        ],
        c[0],
    )
    for x, y, w in [
        (2, 57, 42),
        (80, 68, 20),
        (116, 61, 40),
        (154, 71, 26),
        (176, 66, 22),
        (207, 55, 36),
        (284, 57, 31),
    ]:
        mesa(p, x, y, w, 88 - y, c, rng)
    c = colors["mid"]
    for x, y, w in [(0, 49, 50), (45, 65, 24), (122, 69, 22), (196, 69, 40), (281, 49, 39)]:
        mesa(p, x, y, w, 94 - y, c, rng)
    p.poly(
        [(0, 73), (76, 89), (140, 80), (186, 92), (222, 82), (298, 73), (319, 77), (319, 107), (0, 107)],
        c[1],
    )
    # 高架桥是低对比的方向线，不能穿过面部。
    for x in range(133, 238, 12):
        p.box(x, 79, 2, 19, c[0])
        p.line([(x, 83), (x + 6, 80), (x + 12, 83)], c[0])
    p.box(129, 78, 110, 2, c[0])
    p.box(129, 77, 110, 1, c[3])
    c = colors["rock"]
    for x, y, w in [(-26, 34, 56), (-2, 57, 31), (302, 30, 45), (273, 60, 30)]:
        mesa(p, x, y, w, 101 - y, c, rng)
    p.poly(
        [
            (0, 70),
            (18, 69),
            (40, 83),
            (70, 89),
            (110, 87),
            (147, 92),
            (165, 89),
            (208, 91),
            (230, 80),
            (268, 80),
            (293, 75),
            (320, 60),
            (320, 108),
            (0, 108),
        ],
        c[1],
    )
    for x in range(0, 320, 3):
        y = round(92 - ((x - 164) / 39) ** 2 + sin(x * 0.12) * 2) + rng.randint(-1, 1)
        p.box(x, y, rng.randint(3, 9), 12, c[3])
        p.box(x, y, 4, 1, c[4])


def station(im, colors):
    p = Pen(im)
    post = colors["post"]
    glass = colors["lit"]
    # 小站把主角的侧翼、封蜡红和纸黄复述一次，细节密度比主角低。
    for x, y, w, h in [(220, 88, 15, 9), (249, 89, 27, 12), (269, 90, 13, 8)]:
        p.box(x, y - h, w, h, post[1])
        p.box(x, y - h, w * 2 // 3, h, post[4])
        p.box(x - 2, y - h - 1, w + 3, 2, post[0])
        p.box(x, y - h - 3, w - 1, 2, post[2])
        for u in range(x + 2, x + w - 3, 5):
            p.box(u, y - h + 3, 3, 4, glass[1])
            p.box(u, y - h + 3, 2, 2, glass[2])
    p.box(245, 37, 1, 20, post[0])
    p.box(244, 36, 3, 2, post[3])
    p.poly([(246, 38), (254, 40), (261, 39), (258, 42), (262, 44), (255, 45), (246, 43)], post[2])
    p.line([(246, 38), (254, 40), (261, 39)], post[3])
    p.box(246, 42, 5, 1, post[1])
    p.poly([(231, 63), (254, 63), (257, 88), (229, 88)], post[0])
    p.box(232, 64, 21, 23, post[4])
    p.box(232, 64, 12, 23, post[5])
    p.box(249, 64, 5, 23, post[1])
    p.box(231, 80, 23, 2, post[2])
    p.box(236, 77, 7, 11, post[0])
    p.box(237, 78, 5, 10, glass[1])
    p.box(237, 78, 2, 6, glass[2])
    p.oval(242, 61, 14, 13, post[0])
    p.oval(242, 61, 13, 12, post[2])
    p.oval(240, 60, 10, 11, post[3])
    p.line([(231, 58), (234, 53), (239, 50)], post[4], 2)
    p.poly([(246, 50), (252, 54), (255, 60), (248, 60)], post[1])
    p.box(242, 46, 6, 4, post[0])
    p.box(243, 46, 4, 2, post[3])
    p.box(225, 60, 34, 5, post[0])
    p.box(226, 60, 32, 2, post[2])
    p.box(227, 60, 17, 1, post[4])
    p.box(234, 68, 11, 7, post[0])
    p.box(235, 69, 9, 5, post[5])
    p.line([(235, 69), (239, 72), (243, 69)], post[2])
    for x in (230, 246, 251):
        p.box(x, 66, 2, 9, post[6])
        p.box(x, 66, 1, 7, glass[1])
    for x in (225, 226, 257, 258):
        p.box(x, 62, 1, 26, post[0])
    for x in range(206, 296, 7):
        p.box(x, 85, 1, 7, post[0])
        p.box(x - 1, 85, 2, 1, post[4])
        if x < 230 or x > 248:
            p.box(x, 86, 7, 1, post[1])
    p.box(220, 88, 47, 2, post[0])
    p.box(219, 88, 46, 1, post[4])
    p.box(229, 63, 28, 2, post[1])
    p.box(230, 64, 18, 1, post[3])
    p.box(226, 62, 32, 1, post[4])
    for x in [228, 233, 238, 243, 248, 253]:
        p.box(x, 60, 2, 2, post[5])
    p.line([(238, 51), (241, 50), (244, 50)], post[5])
    p.box(241, 44, 7, 2, post[0])
    p.box(243, 44, 4, 1, post[4])
    p.box(236, 76, 8, 1, post[1])
    p.box(238, 80, 4, 1, post[0])
    p.box(239, 78, 1, 6, post[0])
    p.box(240, 86, 3, 1, post[0])
    p.box(251, 66, 2, 11, post[1])
    p.box(228, 82, 3, 5, post[6])


def trail(im, colors):
    p = Pen(im)
    rng = Random(83)
    sand = colors["land"]
    path = colors["road"]
    p.poly([(0, 88), (63, 94), (135, 92), (176, 96), (237, 90), (320, 88), (320, 152), (0, 152)], sand[2])
    for _ in range(330):
        x, y = rng.randrange(320), rng.randrange(94, 150)
        p.box(x, y, rng.randint(1, 10), rng.choice([1, 1, 2]), rng.choice(sand[1:5]))
    # 道路不是平行线，倒推自消失点；局部色差留给前景石块。
    for y in range(90, 152):
        z = (y - 90) / 62
        m = round(239 - 182 * z - 32 * sin(3 * pi * z) * z**0.6)
        w = round(3 + 181 * z**1.5)
        p.box(m - w - 4, y, 2 * w + 8, 1, path[0])
        p.box(m - w, y, 2 * w, 1, path[1])
        p.box(m - w + 3, y, round(1.39 * w), 1, path[2])
        p.box(m - 1 + w, y, 5, 1, path[3])
        for i in range(4):
            p.box(m + rng.randint(-w, w), y, rng.randrange(2, 9), 1, rng.choice(path[1:]))
    for i in range(3):
        p.box(235 - 2 * i, 88 + i * 2, 10 + 2 * i, 2, sand[0])
        p.box(235 - 2 * i, 88 + i * 2, 10 + 2 * i, 1, path[3])
    for j in range(77):
        x = rng.randrange(5, 303)
        y = rng.randrange(95, 146)
        if (42 < x < 149 and y < 123) or (135 < x < 225 and y < 116):
            continue
        w = rng.randint(1, 4 if y < 116 else 8)
        p.box(x, y, w + 2, 1, sand[1])
        p.box(x, y - 1, w, 1, sand[4])
        p.box(x, y - 1, w // 2, 1, sand[5])
    # 投影是方向信息，接触影才是重量。
    for x, y, rx, ry, k in [(109, 118, 42, 3, 0), (97, 118, 24, 2, 1), (89, 118, 12, 1, 2)]:
        p.oval(x, y, rx, ry, colors["shadow"][k])


def cactus(p, x, y, h, colors, flip=1):
    c = colors["leaf"]
    r = max(1, h // 11)
    p.oval(x, y, h // 3, max(1, h // 22), colors["shadow"][1])
    if h < 13:
        p.box(x - 1, y - h, 3, h, c[1])
        p.box(x - 1, y - h, 1, h - 2, c[3])
        p.box(x - 3, y - h // 2, 6, 1, c[1])
        p.box(x - 3, y - h // 2 - 2, 1, 2, c[3])
        p.box(x + 2, y - h // 2 - 1, 1, 2, c[2])
        return
    for dx, scale in [(-1, 0.54), (1, 0.75), (0, 1)]:
        a = x + flip * dx * round(h * 0.26)
        b = y - round(h * scale)
        base = y - round(h * (0.26 if dx < 0 else 0.39)) if dx else y
        if dx:
            p.line([(x, base + 1), (a, base + 1), (a, b)], c[0], 2 * r + 1)
            p.line([(x, base), (a, base), (a, b)], c[2], 2 * r - 1)
            p.box(min(x, a), base - r, abs(x - a), r, c[3])
            p.box(min(x, a), base - r, abs(x - a), 1, c[4])
        for n, u in enumerate([0, 2, 3]):
            rad = max(0, r - n)
            p.oval(a - n // 2, b, rad, rad, c[u])
            p.box(a - r + n // 2, b, 2 * rad + 1, base - b + 1, c[u])
        if r > 1:
            p.box(a - r + 1, b, 1, max(1, base - b - 2), c[4])
            p.box(a - r + 1, b - r + 1, r, 1, c[5])
            for k in range(b + 3, base - 2, 5):
                p.box(a + 1, k, 1, 2, c[1])
        if r >= 2 and dx != 1:
            p.box(a - 2, b - r - 2, 5, 2, colors["post"][2])
            p.box(a - 1, b - r - 3, 2, 2, colors["post"][4])


def foreground(im, colors):
    p = Pen(im)
    rng = Random(209)
    c = colors["near"]
    leaf = colors["leaf"]
    for args in [
        (159, 97, 9),
        (199, 97, 6),
        (277, 97, 17),
        (42, 104, 19),
        (19, 112, 32),
        (271, 120, 32),
        (297, 118, 52),
    ]:
        cactus(p, *args, colors)
    for x, y, w, h in [
        (315, 128, 43, 19),
        (283, 140, 35, 25),
        (246, 141, 19, 13),
        (221, 153, 13, 9),
        (167, 158, 23, 9),
        (15, 135, 39, 24),
        (53, 153, 33, 17),
        (88, 156, 20, 9),
    ]:
        pts = [
            (x - w, y + 6),
            (x - w + 4, y - h // 2),
            (x - w // 2, y - h),
            (x + w // 3, y - h),
            (x + w, y - 2),
            (x + w + 6, y + 28),
            (x - w, y + 30),
        ]
        p.poly(pts, c[0])
        p.poly([pts[0], pts[1], pts[2], pts[3], (x + 3, y), (x - w // 2, y + 3)], c[2])
        p.poly([pts[1], pts[2], pts[3], (x + 3, y - h // 2), (x - w // 3, y - h // 2 + 2)], c[4])
        p.line(pts[1:4], c[5], 2)
        for i in range(11):
            xx, yy = x + rng.randint(-w // 2, w // 3), y - rng.randint(2, h // 2)
            p.box(xx, yy, rng.randint(2, 6), 1, rng.choice(c[1:4]))
        p.line([(x + 1, y - h // 2), (x - 2, y - 1), (x + 1, y + 2), (x - 2, y + 4)], c[1])
        p.line([(x - w // 3, y - h + 1), (x - w // 4, y - h // 2), (x - w // 4 - 3, y - 3)], c[3])
        p.box(x - w // 3 + 2, y - h + 2, w // 4, 1, c[5])
    for x, y, h in [
        (3, 130, 35),
        (40, 144, 23),
        (57, 155, 21),
        (113, 157, 12),
        (292, 142, 26),
        (231, 152, 18),
        (206, 154, 14),
        (311, 157, 43),
        (261, 141, 22),
    ]:
        for i in range(13):
            a = rng.uniform(-1.35, 1.35)
            r = rng.uniform(h * 0.48, h)
            u = x + round(sin(a) * r)
            v = y - round(cos(a) * r)
            m = ((x + u) // 2, (y + v) // 2)
            w = max(1, h // 7)
            p.poly([(x, y), (m[0] - w, m[1]), (u, v), (m[0] + w, m[1])], leaf[0])
            p.poly([(x, y), (m[0] - w, m[1]), (u, v), m], leaf[rng.choice([1, 2, 3])])
            p.line([(m[0] - w, m[1]), (u, v)], leaf[4])
        for i in range(5):
            u, v = x + rng.randrange(-h // 2, h // 2), y - rng.randint(2, h // 2)
            p.box(u, v, 3, 2, colors["post"][2])
            p.box(u + 1, v - 1, 2, 2, colors["post"][4])


def scene(night=False):
    im = blank(SCENE)
    colors = NIGHT if night else DAY
    sky(im, colors, night)
    valley(im, colors)
    station(im, colors)
    trail(im, colors)
    foreground(im, colors)
    assert im.getchannel("A").getextrema() == (255, 255), "场景漏底"
    return im


def moonlight(im):
    """材质级插值：保留屏幕、反光与剪影，纸张略冷，漆面多吃环境色。"""
    lut = {}
    for ramp, strength in [(BRASS, 0.37), (CLOTH, 0.32), (PAPER, 0.32), (JADE, 0.45), (IRON, 0.56)]:
        for i, c in enumerate(ramp):
            rgb = ImageColor.getrgb(c)
            k = i / (len(ramp) - 1)
            target = (38 + 96 * k, 31 + 134 * k, 95 + 146 * k)
            lut[rgb + (255,)] = tuple(
                round(a * (1 - strength) + b * strength) for a, b in zip(rgb, target)
            ) + (255,)
    out = blank(im.size)
    out.putdata([lut.get(px, px) for px in pixels(im)])
    return out


def compose(background, sprite):
    out = background.copy()
    out.alpha_composite(sprite, ORIGIN)
    return out


# 以下是教学图，不参与游戏打包。图板统一从左到右阅读。
def strip(images, bg="#f8e9c5", gutter=3):
    w, h = images[0].size
    out = Image.new("RGB", ((w + gutter) * len(images) - gutter, h), "#233048")
    for j, im in enumerate(images):
        x = j * (w + gutter)
        out.paste(bg, (x, 0, x + w, h))
        out.paste(im, (x, 0), im.getchannel("A"))
    return out


def sample(material):
    """同一个 3/4 视角切角方块。只改变亮暗分配、笔触方向和高光硬度。"""
    im = blank((56, 48))
    p = Pen(im)
    top = [(8, 12), (17, 6), (45, 6), (47, 8), (39, 15), (10, 15)]
    front = [(8, 12), (10, 14), (39, 14), (39, 40), (11, 40), (8, 37)]
    side = [(39, 15), (47, 8), (47, 33), (40, 40), (39, 40)]
    ramp = [
        ["#592c3b", "#853840", "#b75534", "#d87437", "#ef974a", "#ffcb71"],
        JADE,
        BRASS,
        ["#392942", "#51405c", "#76516c", "#98697b", "#be897c", "#efb891"],
    ][material]
    p.poly(side, ramp[1])
    p.poly(front, ramp[3])
    p.poly(top, ramp[4])
    p.line(top[:3], ramp[5])
    p.line([(10, 15), (38, 15), (46, 8)], ramp[5])
    p.box(9, 37, 30, 2, ramp[2])
    p.box(38, 16, 1, 22, ramp[2])
    p.box(10, 16, 2, 19, ramp[4])
    if material == 0:
        for y in (22, 31):
            p.line([(8, y), (39, y), (47, y - 7)], ramp[0])
            p.box(9, y + 1, 29, 1, ramp[5])
            p.box(40, y - 1, 2, 1, ramp[2])
        rand = Random(43)
        for _ in range(23):
            y = rand.choice([17, 18, 20, 24, 26, 27, 29, 34, 36])
            x = rand.randrange(11, 32)
            p.box(x, y, rand.randrange(2, 7), 1, rand.choice(ramp[2:5]))
        p.oval(25, 27, 6, 2, ramp[2])
        p.oval(25, 27, 4, 1, ramp[4])
        p.box(24, 27, 3, 1, ramp[1])
        for x in (17, 28, 40):
            p.line([(x, 7), (x - 8, 13)], ramp[3])
        for y in (18, 26, 35):
            p.box(35, y, 2, 2, ramp[1])
            p.dot(35, y, ramp[5])
    elif material == 1:
        p.box(9, 16, 28, 20, ramp[3])
        p.box(11, 17, 22, 15, ramp[4])
        p.box(10, 19, 3, 11, ramp[4])
        p.box(11, 31, 22, 2, ramp[4])
        p.box(34, 18, 2, 9, ramp[4])
        p.box(14, 18, 7, 2, ramp[5])
        p.box(12, 20, 3, 4, ramp[5])
        p.box(13, 24, 1, 2, ramp[5])
        p.box(42, 16, 2, 18, ramp[2])
        p.box(13, 36, 20, 1, ramp[2])
        p.box(15, 37, 16, 1, ramp[1])
        p.box(11, 12, 21, 2, ramp[5])
        p.box(23, 18, 2, 2, ramp[5])
        p.box(38, 16, 1, 18, ramp[3])
    elif material == 2:
        p.box(9, 17, 29, 5, ramp[2])
        p.box(9, 22, 30, 4, ramp[0])
        p.box(10, 26, 28, 3, ramp[1])
        p.box(10, 29, 28, 3, ramp[2])
        p.box(10, 32, 28, 5, ramp[3])
        p.poly([(11, 36), (24, 16), (29, 16), (16, 36)], ramp[4])
        p.line([(15, 36), (28, 16)], ramp[5])
        p.line([(20, 35), (31, 18)], ramp[3])
        p.box(9, 16, 2, 19, ramp[4])
        p.box(38, 16, 1, 21, ramp[4])
        p.box(11, 37, 27, 1, ramp[5])
        p.box(12, 38, 20, 1, ramp[1])
        p.box(43, 14, 2, 20, ramp[2])
        p.box(44, 14, 1, 11, ramp[4])
        p.box(33, 8, 8, 1, ramp[5])
        p.line([(19, 7), (12, 13)], ramp[3], 2)
        for x, y in ((12, 18), (35, 18), (13, 34), (35, 34)):
            p.oval(x, y, 1, 1, ramp[0])
            p.dot(x, y - 1, ramp[5])
            p.dot(x, y, ramp[3])
    else:
        p.poly([(8, 19), (12, 16), (27, 18), (36, 15), (36, 21), (25, 27), (15, 25)], ramp[4])
        p.poly([(9, 32), (18, 30), (25, 34), (33, 28), (39, 34), (39, 40), (11, 40)], ramp[2])
        p.poly([(39, 18), (43, 16), (47, 22), (47, 28), (40, 34)], ramp[2])
        p.line([(39, 15), (39, 24), (37, 28), (39, 35)], ramp[1])
        p.line([(31, 7), (26, 12), (28, 15), (25, 17), (24, 22), (19, 26), (20, 30)], ramp[1])
        p.line([(29, 15), (26, 18), (25, 22), (21, 26)], ramp[5])
        p.line([(24, 22), (28, 23), (30, 25)], ramp[2])
        p.line([(8, 26), (15, 29), (19, 26)], ramp[2])
        p.line([(9, 31), (14, 33), (14, 36)], ramp[1])
        p.box(34, 24, 2, 2, ramp[2])
        p.box(13, 21, 4, 2, ramp[5])
        p.box(12, 22, 2, 2, ramp[5])
        p.box(25, 34, 5, 1, ramp[3])
    return rim(im)


def ball(mode):
    """互为对照：同心圈 / 有光向却满是噪点 / 受控的色簇与投影。"""
    im = blank((68, 56))
    p = Pen(im)
    c = JADE
    p.oval(36 if mode == 0 else 41, 47, 19 if mode == 0 else 23, 4, "#c89778")
    if mode:
        p.oval(33, 46, 13, 3, "#986268")
    p.oval(30, 26, 21, 21, INK)
    p.oval(30, 26, 20, 20, c[0])
    if mode == 0:
        for i in range(1, 6):
            p.oval(30, 26, 21 - i * 3, 21 - i * 3, c[i])
    else:
        for x, y, r, k in [(29, 25, 19, 1), (28, 24, 17, 2), (26, 21, 14, 3), (23, 18, 10, 4)]:
            p.oval(x, y, r, r, c[k])
        p.line([(15, 25), (16, 19), (20, 15), (23, 14)], c[5], 2)
        p.box(20, 14, 4, 2, c[5])
        p.box(18, 16, 3, 2, "#fffddf")
        p.box(25, 13, 2, 1, c[5])
        p.dot(14, 27, c[5])
        p.line([(34, 44), (39, 42), (44, 38)], c[3])
        p.box(38, 42, 2, 1, c[4])
        if mode == 1:
            noise = Random(15)
            for _ in range(350):
                x, y = noise.randrange(11, 50), noise.randrange(7, 46)
                if (x - 30) ** 2 + (y - 26) ** 2 < 19**2:
                    p.dot(x, y, noise.choice(c[1:]))
    return im


def new_family(i):
    """跨第二个题材：统一根部与孢斑语法，独立设计菌盖、姿态、轮廓。"""
    im = blank((52, 48))
    p = Pen(im)
    ramps = [CLOTH, JADE, ["#352052", "#542682", "#9557cc", "#df7df1", "#ffceee"]]
    c = ramps[i]

    def cap(x, y, w, h, curve):
        # 轮廓由连续的顶边与底边共同限定，孢斑只落在帽内。
        upper = []
        lower = []
        for dx in range(-w, w + 1):
            t = dx / w
            lift = [max(0, 1 - t * t) ** 0.54, 0.38 + 0.62 * t * t, (1 - abs(t) ** 1.5) ** 0.8][curve]
            upper.append((x + dx, y - round(h * lift)))
            lower.append((x + dx, y + round(3 * (1 - t * t)) - (round(4 * t * t) if curve == 1 else 0)))
        p.poly(upper + lower[::-1], c[1])
        p.line(lower, c[0])
        p.line([(u, v - 1) for u, v in lower[3:-3]], PAPER[1])
        p.poly(upper + [(u, v - 3) for u, v in lower[-3:1:-1]], c[2])
        p.line(upper, c[3], 2)
        p.line(upper[2:w], c[4])
        p.line([(u, v + 1) for u, v in upper[4:w]], c[3])
        for t in (-0.56, -0.32, 0.15, 0.53):
            u, v = upper[round((t + 1) * w)]
            rad = 2 if w >= 13 and t == -0.56 else 1
            p.oval(u, v + 3, rad, rad, PAPER[3])
            p.dot(u, v + 4, PAPER[1])

    def stem(x, y, end, wide):
        p.line([(x, 40), (x - 2, 34), (end, y)], PAPER[0], wide + 4)
        p.line([(x - 1, 40), (x - 3, 34), (end - 1, y)], PAPER[1], wide + 1)
        p.line([(x - 2, 40), (x - 4, 34), (end - 2, y)], PAPER[3], wide - 2)

    if i == 0:
        stem(26, 19, 26, 10)
        p.oval(26, 36, 8, 5, PAPER[1])
        p.oval(23, 35, 5, 5, PAPER[3])
        cap(25, 24, 19, 17, 0)
    elif i == 1:
        stem(23, 17, 29, 6)
        cap(28, 23, 18, 16, 1)
        p.line([(12, 11), (20, 16), (28, 18), (36, 15), (43, 11)], c[1])
        p.line([(12, 10), (20, 15), (28, 17), (36, 14), (43, 10)], c[4])
        p.box(25, 18, 6, 1, c[0])
    else:
        stem(24, 17, 15, 5)
        stem(30, 28, 38, 4)
        stem(29, 12, 28, 6)
        cap(14, 24, 9, 12, 2)
        cap(29, 18, 10, 15, 2)
        cap(37, 31, 9, 12, 2)
    for k in [0, 1, 2]:
        x = 16 + k * 6
        p.poly(
            [(x, 41), (x - 4, 36), (x + 2, 38), (x + 4, 41), (x + 9, 36), (x + 7, 42), (x + 1, 43)], JADE[1]
        )
        p.line([(x - 3, 37), (x + 1, 40)], JADE[4])
        p.line([(x + 5, 40), (x + 8, 37)], JADE[5])
    return rim(im)


def alpha_silhouette(im):
    out = Image.new("RGBA", im.size, INK)
    out.putalpha(im.getchannel("A"))
    return out


def blink_test(a, b, box):
    """逐通道比较 RGBA；二值掩模用在教学图，不能只比较两张图的透明度。"""
    diff = ImageChops.difference(a, b)
    r, g, b_, alpha = diff.split()
    changed = ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(b_, alpha)).point(
        lambda x: 255 if x else 0
    )
    allowed = Image.new("L", a.size)
    allowed.paste(255, box)
    outside = ImageChops.subtract(changed, allowed)
    mark = blank(a.size)
    mark.paste("#bec1b2", (0, 0, *a.size), a.getchannel("A"))
    mark.paste("#159486", (0, 0, *a.size), changed)
    mark.paste("#dc3b29", (0, 0, *a.size), outside)
    return mark, changed.histogram()[255], outside.histogram()[255]


def export_comparison(folder):
    """可选：原作头部用于一次回归分析；单独拿走本目录亦可生成示例。"""
    a, b = [helmet(True, closed) for closed in (False, True)]
    delta, total, error = blink_test(a, b, (47, 30, 71, 40))
    assert error == 0 and total > 0
    print(f"邮差：眨眼差异 {total} px，允许区外 {error} px")
    if folder is None or not all((folder / f"head{i}.png").is_file() for i in [0, 1]):
        print("无原作 PNG，跳过对照图 blink.png；独立示例与检查不受影响。")
        return
    aa, bb = [Image.open(folder / f"head{i}.png").convert("RGBA") for i in [0, 1]]
    dd, n, e = blink_test(aa, bb, (36, 33, 75, 51))
    print(f"原作：眨眼差异 {n} px，允许区外 {e} px")
    im = Image.new("RGB", (292, 144), "#233048")
    for i, group in enumerate([(aa, bb, dd), (a, b, delta)]):
        for j, part in enumerate(group):
            x, y = j * 98, i * 73
            im.paste("#fff1d6", (x, y, x + 96, y + 71))
            crop = part.crop((0, 0, 94, 71) if i == 0 else (0, 0, 96, 71))
            im.paste(crop, (x + (1 if not i else 0), y), crop)
    enlarged(im, 3).save(OUT / "blink.png")


def audit(frames):
    assert len(frames) == 32
    for i, frame in enumerate(frames):
        mask = frame.getchannel("A")
        left, top, right, bottom = mask.getbbox()
        assert frame.size == SIZE and not sum(mask.histogram()[1:255]), f"非硬边或尺寸错误：{i}"
        assert left >= 1 and right < SIZE[0] and top >= 1 and bottom < SIZE[1], f"轮廓触边：{i}"
        assert frame.getpixel((48, 83))[3] == 255 and bottom == 84, f"接触点漂移：{i}"
        assert frame.crop((35, 72, 63, 85)).tobytes() == frames[0].crop((35, 72, 63, 85)).tobytes(), (
            f"轮胎漂移：{i}"
        )
    assert ribbon(0, True).tobytes() == ribbon(1, True).tobytes(), "布尾首尾相位不一致"
    assert courier(0).tobytes() == frames[0].tobytes(), "同一输入不稳定"


def main():
    OUT.mkdir(exist_ok=True)
    frames = [courier(i) for i in range(32)]
    audit(frames)
    for night, phase in enumerate(("day", "night")):
        bg = scene(bool(night))
        bg.convert("RGB").save(OUT / f"land-{phase}.png")
        atlas = blank((8 * SIZE[0], 4 * SIZE[1]))
        for i, frame in enumerate(frames):
            atlas.paste(frame, ((i % 8) * SIZE[0], (i // 8) * SIZE[1]))
        if night:
            atlas = moonlight(atlas)
        atlas.save(OUT / f"courier-{phase}.png")
        enlarged(compose(bg, atlas.crop((0, 0, *SIZE))), 3).convert("RGB").save(OUT / f"{phase}.png")
    enlarged(strip([courier(0, k) for k in range(4)]), 3).save(OUT / "passes.png")
    enlarged(strip([ball(k) for k in range(3)]), 5).save(OUT / "light.png")
    enlarged(strip([sample(k) for k in range(4)]), 5).save(OUT / "surfaces.png")
    family = []
    for i in range(3):
        item = new_family(i)
        item.save(OUT / f"cap-{i}.png")
        raw = blank((82, 56))
        raw.alpha_composite(item, (1, 3))
        raw.alpha_composite(alpha_silhouette(item).resize((26, 24), Image.Resampling.NEAREST), (53, 24))
        family.append(raw)
    enlarged(strip(family), 5).save(OUT / "family.png")
    poses = []
    for i in (0, 25, 27, 28, 30, 31):
        pose = blank()
        pose.alpha_composite(frames[i])
        p = Pen(pose)
        p.box(0, 84, 96, 1, "#98716b")
        p.box(47, 84, 3, 3, "#dc3b29")
        poses.append(pose)
    enlarged(strip(poses), 2).save(OUT / "motion.png")
    project = HERE.parent.parent
    in_game = HERE.parent.name == "docs" and (project / "tools" / "draw_assets.py").is_file()
    export_comparison(project / "assets" if in_game else None)
    print("检查通过：32 帧，接触点、轮胎静区、二值透明度、安全边和布尾相位。")


if __name__ == "__main__":
    main()
