"""第 1 章 · 散度与旋度。Windows，Python 3.11，Manim CE 0.19.0。
安装 manim==0.19.0 matplotlib==3.11.2 Pillow 后执行 python ch1_derivation.py。
用 Manim 的 Cairo 相机绘制矢量图层，数学字体用 STIX，无需系统 LaTeX。
"""
from functools import lru_cache
from math import cos, sin, pi, hypot, exp
from pathlib import Path
import shutil
import tempfile

import cairo
import numpy as np
from manim import Scene, VMobject, Camera, UpdateFromAlphaFunc, linear, tempconfig
from matplotlib import mathtext, rcParams
from PIL import Image, ImageFont, ImageDraw

TAU = 2 * pi
WHITE, SOFT, FAINT = "F2F7FC", "AEC3D6", "7793AB"
MINT, BLUE, GOLD, VIOLET, CORAL = "55EBD3", "64BCFF", "FFC66D", "B9A4FF", "FF8C80"
INK = "081422"
MID, LEFT, RIGHT = 1470, 1120, 1820
rcParams["mathtext.fontset"] = "stix"
parser = mathtext.MathTextParser("agg")
fonts = Path("C:/Windows/Fonts")


def fade(t, start, stop):
    u = min(1., max(0., (t - start) / (stop - start)))
    return u * u * (3 - 2 * u)


def span(t, a, b, duration=.55):
    return fade(t, a, a + duration) * (1 - fade(t, b - duration, b))


def mix(a, b, f):
    return a + (b - a) * f


@lru_cache(None)
def bgr(color):
    # Manim 的像素数组是 RGBA，而 Cairo ARGB32 按小端字节序存储。
    return tuple(v / 255 for v in bytes.fromhex(color)[::-1])


def ink(c, color, alpha=1):
    c.set_source_rgba(*bgr(color), alpha)


def line(c, a, b, color, alpha=1., width=2):
    if alpha <= 0:
        return
    c.move_to(*a)
    c.line_to(*b)
    ink(c, color, alpha)
    c.set_line_width(width)
    c.stroke()


def face(c, points, color, alpha, stroke=0, width=2):
    c.move_to(*points[0])
    for p in points[1:]:
        c.line_to(*p)
    c.close_path()
    ink(c, color, alpha)
    c.fill_preserve()
    ink(c, color, stroke)
    c.set_line_width(width)
    c.stroke()


def dot(c, p, r, color, alpha=1., width=0):
    if r <= 0 or alpha <= 0:
        return
    c.arc(*p, r, 0, TAU)
    ink(c, color, alpha)
    if width:
        c.set_line_width(width)
        c.stroke()
    else:
        c.fill()


def halo(c, p, r, color, alpha):
    if r <= 0 or alpha <= 0:
        return
    g = cairo.RadialGradient(*p, 0, *p, r)
    for pos, k in ((0, 1), (.38, .38), (1, 0)):
        g.add_color_stop_rgba(pos, *bgr(color), k * alpha)
    c.set_source(g)
    c.rectangle(p[0] - r, p[1] - r, 2 * r, 2 * r)
    c.fill()


def arrow(c, a, b, color, alpha=1., width=3, head=12):
    if alpha <= .002:
        return
    x, y = b
    dx, dy = x - a[0], y - a[1]
    length = hypot(dx, dy)
    if length < 1:
        return
    k = min(head / length, .65)
    u, v = k * dx, k * dy
    line(c, a, (x - .74 * u, y - .74 * v), color, alpha, width)
    face(c, [b, (x-u-.45*v, y-v+.45*u), (x-.76*u, y-.76*v),
             (x-u+.45*v, y-v-.45*u)], color, alpha)


@lru_cache(None)
def font(kind, size):
    names = {"cn": "Noto Sans SC Medium (TrueType).otf",
             "bold": "Noto Sans SC Bold (TrueType).otf",
             "num": "CascadiaMono.ttf", "en": "segoeuib.ttf"}
    file = fonts / names[kind]
    if not file.exists():
        file = fonts / {"cn": "msyh.ttc", "bold": "msyhbd.ttc", "num": "consola.ttf"}[kind]
    return ImageFont.truetype(str(file), size)


@lru_cache(640)
def glyph(s, size, kind):
    if kind == "tex":
        bitmap = parser.parse("$" + s + "$", dpi=72 * 2 * size / 10).image
        im = Image.fromarray(np.array(bitmap, dtype=np.uint8))
    else:
        f = font(kind, 2 * size)
        x0, y0, x1, y1 = f.getbbox(s)
        im = Image.new("L", (x1 - x0 + 4, y1 - y0 + 4))
        ImageDraw.Draw(im).text((2 - x0, 2 - y0), s, font=f, fill=255)
    im = im.crop(im.getbbox())
    w, h = (max(1, round(d / 2)) for d in im.size)
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, w)
    buffer = np.zeros((h, stride), dtype=np.uint8)
    buffer[:, :w] = np.asarray(im)
    return cairo.ImageSurface.create_for_data(buffer, cairo.FORMAT_A8, w, h, stride)


def label(c, s, x, y, size, color=WHITE, alpha=1, kind="cn", align=.5, maxw=1750):
    if alpha < .001:
        return
    mask = glyph(s, size, kind)
    w, h = mask.get_width(), mask.get_height()
    scale = min(1., maxw / w)
    c.save()
    c.translate(round(x - align * w * scale), round(y - h * scale / 2))
    c.scale(scale, scale)
    ink(c, color, alpha)
    c.mask_surface(mask, 0, 0)
    c.restore()


def equation(c, s, y, size, alpha, color=WHITE, x=MID, maxw=705):
    label(c, s, x, y + 13 * (1 - alpha), size, color, alpha, "tex", maxw=maxw)


def number(c, value, x, y, size, color, alpha, digits=3):
    """小数点位置固定，在趋近零时保留有效数字。"""
    if alpha <= 0:
        return
    power = 0
    if 0 < abs(value) < .01:
        power = int(np.floor(np.log10(abs(value))))
        value *= 10 ** (-power)
    s = f"{value:.{digits}f}"
    step = size * .59
    if power:
        x -= 1.89 * size
        label(c, rf"\times 10^{{{power}}}", x + .12*size, y-2, round(.7*size),
              color, alpha, "tex", 0)
    for i, char in enumerate(s[::-1]):
        label(c, char, x - (i + .5)*step, y + (size*.29 if char == "." else 0),
              size, color, alpha, "num")


def background(c, curl):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    g = cairo.LinearGradient(0, 0, 1700, 1080)
    for p, color in ((0, "091728"), (.54, "091525"), (1, "070E1A")):
        g.add_color_stop_rgb(p, *bgr(color))
    c.set_source(g)
    c.paint()
    halo(c, (540, 510), 810, VIOLET if curl else MINT, .105)
    halo(c, (1670, 60), 780, BLUE, .042)


def heading(c, t, curl):
    color = VIOLET if curl else MINT
    for j in range(3):
        if curl:
            c.arc_negative(106, 78, 10 + 8*j, -j*.55, -j*.55-4.7)
            ink(c, color, 1-j*.17)
            c.set_line_width(4)
            c.stroke()
        else:
            arrow(c, (79, 68 + j*10), (131, 56 + j*22), color, 1-j*.15, 3.6, 14)
    label(c, "旋度" if curl else "散度", 162, 76, 52, WHITE, 1, "bold", 0)
    label(c, "C U R L" if curl else "D I V E R G E N C E", 294, 84, 20, color, 1, "en", 0)
    label(c, "电磁场与电磁波", 1535, 77, 26, SOFT, 1, "cn", 1)
    line(c, (1566, 65), (1566, 90), FAINT, .65)
    label(c, "第 1 章   矢量分析", 1840, 77, 27, WHITE, 1, "cn", 1)
    line(c, (80, 137), (1840, 137), FAINT, .31)
    line(c, (80, 137), (80+1760*t/30, 137), color, .95, 3)


# 每句的中间一段着色。与几何动作同时切换，公式稍后进入。
captions = (
    [(0, "观察穿过盒子的箭头，", "流出量", "大于流入量"),
     (3.95, "取外法向为正，", "流出量减去流入量", "就是净通量"),
     (7.6, "让盒子向 P 点收缩，观察", "单位体积的净通量", ""),
     (12.6, "体积趋于零时，这个比值的极限就是", "散度", ""),
     (17.25, "将相邻两块拼起来，公共面上的", "外法向相反", ""),
     (21.2, "逐块相加，", "内部通量成对抵消", "，只剩外表面的净通量"),
     (25.4, "把整个体积内的散度积分，就得到", "穿出边界的净通量", "")],
    [(0, "从 +z 方向看，桨轮随涡旋", "逆时针转动", ""),
     (3.8, "在 P 点，旋度的 z 分量等于桨轮", "角速度的两倍", ""),
     (7.25, "沿逆时针方向累加切向分量，得到", "环量", ""),
     (10.3, "让回路向 P 点收缩，观察", "单位面积的环量", ""),
     (13.65, "面积趋于零时，极限就是", "旋度的法向分量", ""),
     (17.55, "两个回路都逆时针绕行，公共边上的", "方向相反", ""),
     (21.25, "逐块相加，", "公共边上的积分成对抵消", "，只剩外边界的环量"),
     (25.45, "将旋度的法向分量在曲面上积分，就得到", "边界环量", "")]
)


def caption(c, t, curl):
    phrases = captions[curl]
    for j, (start, *parts) in enumerate(phrases):
        end = phrases[j+1][0] if j+1 < len(phrases) else 30.
        a = span(t, start, end, .3)
        if not a:
            continue
        widths = [glyph(p, 39, "bold").get_width() if p else 0 for p in parts]
        x = (1920 - sum(widths) - 16) / 2
        for k, (p, w) in enumerate(zip(parts, widths)):
            if p:
                color = (VIOLET if curl else MINT) if k == 1 else WHITE
                label(c, p, x, 986 + 9*(1-a), 39, color, a, "bold", 0)
                x += w + 8


def velocity(x):
    return 2 + x / (1 + x*x)


# dx/dt = F_x；对 1/F_x 作积分并反插值得到流线上的移动位置。
xs = np.linspace(-3.5, 3.5, 8193)
inv = 1 / velocity(xs)
travel = np.r_[0., np.cumsum((inv[1:] + inv[:-1]) * .5 * (xs[1]-xs[0]))]


def rotation(t):
    """k 是中心角速度。转角用分段线性角速度的精确积分。"""
    k, angle = .6, .6*t
    for start, end, delta in ((2, 14/3, .8), (16/3, 20/3, -.4)):
        d = min(max(t-start, 0.), end-start)
        k += delta*d/(end-start)
        angle += delta * (d*d / (2*(end-start)) + max(0., t-end))
    return k, angle


def readings(radius, curl):
    if curl:
        area = pi * radius**2
        return area * 2 / (1 + radius**2), area, 2 / (1 + radius**2)
    volume = 8 * radius**3
    return volume / (1 + radius**2), volume, 1 / (1 + radius**2)


def projection(cx, cy, scale, t):
    az = .49 + .095*cos(.28*t+.1)
    el = .366 + .048*sin(.24*t)
    u, v, w = cos(az)*scale, sin(az)*scale, cos(el)*scale
    def project(x, y, z):
        return cx + u*x + v*y, cy + sin(el)*(v*x-u*y) - w*z
    return project


def grid(c, center, end, curl):
    cx, cy = center
    for i in range(-16, 17):
        for j in range(-6, 7):
            x, y = cx+64*i, cy+64*j
            a = fade(min(x-10, end-x, y-142, 913-y), 0, 90)
            if a:
                dot(c, (x, y), 1.25, SOFT, a*.18)
    if curl:
        for r in range(64, 385, 64):
            dot(c, center, r, VIOLET, .12, 1.2)
        line(c, (cx-410, cy), (cx+410, cy), VIOLET, .17, 1.4)
        line(c, (cx, cy-379), (cx, cy+379), VIOLET, .17, 1.4)


def mark_point(c, p, a, color):
    halo(c, (p[0]+20,p[1]-24), 27, INK, a)
    halo(c, p, 33, color, a*.65)
    dot(c, p, 8, INK, a)
    dot(c, p, 5, WHITE, a)
    label(c, "P", p[0]+20, p[1]-24, 32, WHITE, a, "tex")


def winds(c, t, project, h, end, opacity):
    # 各条流线相位错开。固定空间采样，盒子变小时穿过的流线也变少。
    for i in range(25):
        y = ((i % 5)-2)*.39
        z = (i//5-2)*.375
        through = fade(h-max(abs(y),abs(z)),0,.09)
        base = mix(.22, .79 if i == 12 else .32+.65*(i % 2), through)
        a = opacity*base
        if a < .01:
            continue
        phase = t + .751*i + .21*sin(3.5*i)
        places = (phase + np.arange(12)*(travel[-1]/12)) % travel[-1]
        for x in np.interp(places, travel, xs):
            p = project(x, y, z)
            edge = fade(min(p[0]-36, end-42-p[0], p[1]-165, 880-p[1]), 0, 125)
            if edge <= 0:
                continue
            col = BLUE if x < 0 else (GOLD if through else MINT)
            amt = edge*a
            # 长度也随当地场强变化。穿面时用光点标出交点。
            tail = project(x-.125*velocity(x), y, z)
            line(c, project(x-.205*velocity(x),y,z), p, col, .26*amt, 1.8)
            arrow(c, tail, p, col, amt, 3.25, 13)
            if through:
                flash = exp(-((abs(x)-h)/.13)**2)*amt*through
                if flash > .06:
                    at = project(h if x > 0 else -h, y, z)
                    halo(c, at, 26, col, flash*.82)
                    dot(c, at, 4.5, WHITE, flash)


def plane(c, p, bounds, axis, pos, color, a, stroke=0, width=2):
    pts = []
    for i, j in ((0,0),(0,1),(1,1),(1,0)):
        v = [pos, bounds[(axis+1)%3][i], bounds[(axis+2)%3][j]]
        pts.append(p(*(v[-axis:] + v[:-axis])))
    face(c, pts, color, a, stroke, width)


def box(c, p, bounds, opacity, faces=True):
    for axis in (2,1,0):
        for side in (0,1):
            color = (BLUE if side == 0 else GOLD) if faces and axis == 0 else MINT
            fill = (.17 if faces and axis == 0 else .05) * opacity
            plane(c, p, bounds, axis, bounds[axis][side], color, fill, .55*opacity, 2.2)
    if faces:
        for j, col in enumerate((BLUE, GOLD)):
            plane(c, p, bounds, 0, bounds[0][j], col, .06*opacity, opacity, 3.3)


def divergence(c, t, center, end, h):
    scale = mix(247, 229, fade(t, 1.3, 3.45))
    p = projection(*center, scale, t)
    reveal = fade(t, .05, 1.52)
    split = fade(t, 17.15, 18.55)
    opacity = 1-.75*fade(t,16,18)+.68*fade(t,23.85,25.4)
    winds(c, t, p, h if split == 0 else 1.02, end, opacity)
    if 0 < h and t < 17.16:
        size = h*(.86+.14*reveal)
        box(c, p, [(-size, size)]*3, reveal * fade(h, .008, .115))
        a = span(t, 1.5, 8.45)
        for side, word, color in ((-1, "流入", BLUE),(1, "流出", GOLD)):
            x, y = p(side*h, h, h)
            q = x+side*84, max(y-42,194)
            line(c, (x, y), q, color, a*.9)
            dot(c, (x, y), 4, color, a)
            label(c, word, q[0]+side*43, q[1]-8, 29, color, a, "bold")
    mark_point(c, center, span(t, 4.2, 17.9), MINT)
    if split > 0:
        pair_boxes(c, p, t, split)


def pair_boxes(c, p, t, split):
    # 先分成 A、B 两半，随后沿三个坐标轴细分。相同的面共用同一组顶点。
    gap = .36 * (1-fade(t, 19.25, 20.65))
    subdivide = span(t, 21.85, 25.2, 1.05)
    shell = fade(t, 23.95, 25.45)
    for side, name, color in ((-1,"A",BLUE),(1,"B",MINT)):
        def half(x,y,z):
            return p((x+side*gap)*split, y*split, z*split)
        bounds = [(-1,0) if side == -1 else (0,1), (-1,1), (-1,1)]
        box(c, half, bounds, split*(1-fade(t, 20.95, 21.95)), False)
        a = span(t,17.65,21.65,.66)
        plane(c,half,bounds,0,0,color,.32*a,a,3.7)
        x,y = half(side*.8,side*.56,0)
        halo(c,(x,y),58,INK,a)
        label(c,name,x,y,49,WHITE,a,"tex")
    a = span(t,18.25,21.55,.65)
    for side, color in ((-1,BLUE),(1,MINT)):
        for y in (-.58, 0, .58):
            for z in (-.58, 0, .58):
                k = 1-fade(t,20.75,21.55)
                pt = p(side*(gap+.31*k),y,z)
                dot(c,pt,4,color,a)
                arrow(c,pt,p(side*gap,y,z),color,a,4,15)
    if 20.4 < t < 21.9:
        plane(c,p,[(-1,1)]*3,0,0,WHITE,.34*span(t,20.4,21.9,.55))
    if t > 20.95:
        b = [(-1,1)]*3
        box(c,p,b,fade(t,20.95,21.95),False)
        for axis in range(3):
            if subdivide:
                plane(c,p,b,axis,0,(BLUE,GOLD,MINT)[axis],.15*subdivide,.87*subdivide,3)
                for u in (-.5,.5):
                    for v in (-.5,.5):
                        def pos(x):
                            q = [x,u,v]
                            return p(*(q[-axis:] + q[:-axis]))
                        for sign in (-1,1):
                            arrow(c,pos(0),pos(sign*.26*subdivide),WHITE,subdivide,3,13)
        if shell:
            box(c,p,b,shell)
            for x in (-1,1):
                for y in (-1,1):
                    for z in (-1,1):
                        dot(c,p(x,y,z),4,WHITE,shell)
            x,y = p(.55,1,1)
            line(c,(x,y),(x+64,y-49),MINT,shell,2)
            label(c,"外表面",x+120,y-55,29,MINT,shell,"bold")


def orbit(center, r, theta):
    return center[0]+r*cos(theta), center[1]-r*sin(theta)


def arc_arrow(c, center, r, theta, length, color, alpha, width=3, head=13):
    if r < 1 or alpha <= .001:
        return
    c.arc_negative(*center,r,-theta+length,-theta)
    ink(c,color,alpha)
    c.set_line_width(width)
    c.stroke()
    arrow(c, orbit(center,r,theta-head/r),orbit(center,r,theta),color,alpha,width,head)


def vortex(c, t, center, end, angle):
    for j in range(1,15):
        r = 61*j + 4
        speed = 1 / (1 + (r/301)**2)
        n = int(TAU*r/114)
        for i in range(n):
            phase = TAU * (i/n + .289*j) + speed*angle
            x,y = orbit(center,r,phase)
            edge = fade(min(y-165,890-y,x-44,end-40-x),0,99)
            if edge == 0:
                continue
            a = edge * (.34 + .5*(i%3)/2) * (1-.72*fade(t,16.9,18.2))
            a *= mix(fade(r,60,171), 1, fade(t,6.55,7.5))
            col = (VIOLET,BLUE,VIOLET)[(i+j)%3]
            arc_arrow(c,center,r,phase,.39*speed,col,a*.18,2,6)
            arc_arrow(c,center,r,phase,.285*speed,col,a,3.6,13)
            for k in range(1,4):
                dot(c, orbit(center,r,phase-(.39+.045*k)*speed), 2, col, a*(.68-.14*k))


def paddle(c, center, angle, a):
    # 理想微元桨轮放大示意。高亮桨叶绕中心转过真实角度。
    r = 148*(.78+.22*a)
    halo(c, center, 186, VIOLET, .27*a)
    c.set_dash([2,9])
    dot(c,center,r,WHITE,.65*a,2)
    c.set_dash([])
    for i in range(12):
        line(c,orbit(center,r-6,i*pi/6),orbit(center,r+5,i*pi/6),WHITE,.65*a,2)
    for i in range(24):
        c.arc_negative(*center,r,-angle+.04*(i+1),-angle+.04*i)
        ink(c,GOLD,.94*a*(24-i)/24)
        c.set_line_width(6)
        c.stroke()
    for j in range(6):
        theta = angle + j*pi/3
        col = GOLD if j == 0 else WHITE
        line(c,center,orbit(center,r*.77,theta),col,.87*a,7)
        c.save()
        c.translate(*center)
        c.rotate(-theta)
        c.scale(r/148,r/148)
        face(c, [(51,-7),(89,-22),(127,-19),(127,21),(89,22),(51,7)],
             col, (.96 if j==0 else .83)*a, a, 2)
        face(c, [(58,0),(127,0),(127,21),(89,22),(58,7)], INK, .23*a)
        line(c,(108,-12),(108,12),INK,.28*a,3)
        c.restore()
    dot(c,center,24,INK,a)
    dot(c,center,21,WHITE,a,4)
    label(c,"P",*center,28,GOLD,a,"tex")
    halo(c,orbit(center,r,angle),28,GOLD,.6*a)
    dot(c,orbit(center,r,angle),6,GOLD,a)


def circulation(c, t, center, end, radius):
    _, angle = rotation(t)
    vortex(c,t,center,end,angle)
    a = 1 - fade(t,6.85,7.85)
    if a:
        paddle(c,center,angle,a)
    if 6.95 < t < 14.7:
        r = 301*radius
        a = fade(t,6.95,7.9)*fade(radius,.01,.12)
        dot(c,center,r,VIOLET,.09*a)
        dot(c,center,r,GOLD,.14*a,14)
        dot(c,center,r,GOLD,a,3.3)
        # 金色箭头标记积分方向，紫色流线保留速度信息。
        for i in range(4):
            theta = .61*t+i*pi/2
            arc_arrow(c,center,r,theta,.39,GOLD,a,5,min(24,r*.28))
        if r > 80:
            q = orbit(center,r,2.38)
            c.set_dash([7,8])
            line(c,center,q,WHITE,.8*a,2)
            c.set_dash([])
            label(c,"R",*orbit(center,r*.55,2.38-50/r),34,WHITE,a*fade(r,80,145),"tex")
    mark_point(c,center,span(t,7.35,18.1),VIOLET)
    if t > 17.5:
        loops(c,t,center)


def loops(c,t,center):
    # 屏幕 y 向下；底、右、上、左依次给出逆时针正向。
    cx,cy = center
    s = 290 * fade(t,17.5,18.38)
    gap = 42*(1-fade(t,19.38,20.48))
    n = 2 if t < 21.9 else 4
    many = span(t,21.9,25.35,.87)
    pairs = span(t,17.6,21.78,.66) if n == 2 else many
    if s < 1:
        return
    for j in range(1 if n==2 else n):
        for i in range(n):
            x = cx-s + i*2*s/n + (-gap if i<n/2 else gap)
            y = cy-s + j*2*s/n
            w, h = 2*s/n, (2*s if n==2 else 2*s/n)
            pts = [(x,y+h),(x+w,y+h),(x+w,y),(x,y)]
            face(c,pts,VIOLET,.085*fade(t,17.5,18.5),.29*pairs,1.8)
            for k,(a,b) in enumerate(zip(pts,pts[1:]+pts[:1])):
                outer = (n==2 or j==n-1,i==n-1,j==0,i==0)[k]
                if not outer and not pairs:
                    continue
                col = GOLD if outer else (MINT if k<2 else CORAL)
                alpha = fade(t,17.7,18.4) if outer else pairs
                d = h if k%2 else w
                dx,dy = (b[0]-a[0])/d, (b[1]-a[1])/d
                offset = 0 if outer else (9 if n==2 else 6)*pairs
                def spot(f):
                    return a[0]+dx*d*f+dy*offset, a[1]+dy*d*f-dx*offset
                line(c,spot(0),spot(1),col,.84*alpha,4 if outer else 3)
                count = 2 if n==2 and k%2 else 1
                for index in range(count):
                    m = (index+.59)/count
                    arrow(c,spot(m-.22/count),spot(m),col,alpha,5 if outer else 4,
                          23 if outer else 19)
                    f = (index + (t*1.15)%1)/count
                    glow = alpha*fade(min(f,1-f)*count,0,.14)
                    halo(c,spot(f),23,col,glow*.83)
                    dot(c,spot(f),5,WHITE,glow)
            if n==2:
                label(c,("A","B")[i],x+w/2,y+h/2,44,
                      WHITE,pairs*.88,"tex")
    if t > 25:
        a = fade(t,25,25.68)
        dot(c,center,23,VIOLET,a,3)
        dot(c,center,7,VIOLET,a)
        label(c,"+z",cx+60,cy,32,VIOLET,a,"tex")
        label(c,"外边界",cx,cy-s-43,28,GOLD,a,"bold")


def row(c, y, word, symbol, value, units, a, color=WHITE, large=False, digits=3):
    if a <= 0:
        return
    size = 58 if large else 39
    dot(c,(LEFT+5,y),5,color,a)
    label(c,word,LEFT+27,y,34 if large else 30,color,a,"bold" if large else "cn",0)
    label(c,symbol,LEFT+(155 if large else 179),y,size-2,color,a,"tex",0)
    number(c,value,RIGHT-123,y,size,color,a,digits)
    if units == "s⁻¹":
        label(c,r"\mathrm{s}^{-1}",RIGHT-93,y,40 if large else 35,color,a,"tex",0)
    else:
        label(c,units,RIGHT-93,y,27,SOFT,a,"cn",0)


def separator(c,y,a,color=FAINT):
    line(c,(LEFT,y),(RIGHT,y),color,a*.44,1.7)


def dashboard(c,t,curl,r):
    color = VIOLET if curl else MINT
    end = 14.06 if curl else 12.72
    a = span(t,2.28,end,.58)
    if not a:
        return
    label(c,"速度场",LEFT,225,31,SOFT,a,"bold",0)
    label(c,"数值采用国际单位制",RIGHT,225,24,SOFT,a,"cn",1)
    field = (r"\mathbf{F}=\frac{k}{1+x^2+y^2}\,(-y,x,0)" if curl else
             r"\mathbf{F}=\left(2+\frac{x}{1+x^2},\,0,\,0\right)")
    equation(c,field,333,56,a)
    separator(c,425,a)
    if curl:
        k = rotation(t)[0]
        a1 = span(t,2.85,7.58)
        row(c,521,"角速度",r"\Omega=k",k,"rad/s",a1,GOLD,digits=2)
        row(c,628,"中心旋度",r"(\nabla\times\mathbf{F})_z",2*k,"s⁻¹",a1,color,digits=2)
        equation(c,r"(\nabla\times\mathbf{F})_z(P)=2\,\Omega",790,58,span(t,3.7,7.58))
    transient = span(t,7.55 if curl else 2.94,end)
    flow, size, ratio = readings(r,curl)
    if curl:
        label(c,"k = 1",LEFT+202,225,31,VIOLET,transient,"tex")
        row(c,476,"回路半径","R",r,"m",transient)
        row(c,595,"环量",r"\Gamma",flow,"m²/s",transient,GOLD)
        row(c,693,"面积","A",size,"m²",transient)
    else:
        row(c,480,"半边长","h",r,"m",transient)
        for side, name, col in ((-1,"流入",BLUE),(1,"流出",GOLD)):
            x = LEFT if side == -1 else MID+25
            label(c,name,x,552,28,col,transient,"bold",0)
            number(c,4*r*r*velocity(side*r),x+230,552,31,col,transient)
            label(c,"m³/s",x+244,552,24,SOFT,transient,"cn",0)
        row(c,634,"净通量",r"\Phi",flow,"m³/s",transient)
        row(c,707,"体积","V",size,"m³",transient)
    b = span(t,8.05 if curl else 4.24,end)
    separator(c,766,b,color)
    row(c,842,"比值",r"\Gamma/A" if curl else r"\Phi/V",ratio,"s⁻¹",b,color,True)


def definition(c,t,curl):
    start = 14.06 if curl else 12.72
    stop = 17.92 if curl else 17.55
    example = span(t,start-1.55,stop-.38)
    if example:
        # 实时读数来自该场的精确积分。圆周上切向速度处处相同。
        halo(c,(540,758),400,INK,.95*example)
        flux = (r"\Gamma=2\pi R\cdot\frac{R}{1+R^2}" if curl else
                r"\Phi=4h^2\,[F_x(h)-F_x(-h)]")
        equation(c,flux,720,43,example,GOLD,540)
        equation(c,r"A=\pi R^2" if curl else r"V=(2h)^3",823,43,example,WHITE,540)
    a = span(t,start,stop)
    if not a:
        return
    color = VIOLET if curl else MINT
    label(c, "旋度的法向分量" if curl else "散度的定义",MID,255,45,WHITE,a,"bold")
    expr = (r"\Gamma=\oint_{\partial A}\mathbf{F}\cdot d\mathbf{\ell}" if curl else
            r"\Phi=\oiint_{\partial V}\mathbf{F}\cdot\hat{\mathbf{n}}\,dS")
    equation(c,expr,390,54,a)
    separator(c,485,a)
    limit = (r"(\nabla\times\mathbf{F})_z(P)=\lim_{A\to0}\frac{\Gamma}{A}" if curl else
             r"(\nabla\cdot\mathbf{F})(P)=\lim_{V\to0}\frac{\Phi}{V}")
    equation(c,limit,598,63,span(t,start+.36,stop),color)
    result = (r"\frac{\Gamma}{A}=\frac{2}{1+R^2}\ \longrightarrow\ 2\ \mathrm{s}^{-1}" if curl else
              r"\frac{\Phi}{V}=\frac{1}{1+h^2}\ \longrightarrow\ 1\ \mathrm{s}^{-1}")
    equation(c,result,800,53,span(t,start+.85,stop),GOLD)
    label(c,"P 为原点",540,604,29,SOFT,a)


def theorem(c,t,curl):
    if t < 17.75:
        return
    color = VIOLET if curl else MINT
    a = span(t,18.28,21.98)
    if a:
        label(c,"同一条边，方向相反" if curl else "同一个面，外法向相反",
              MID,316,43,WHITE,a,"bold")
        equation(c,r"d\mathbf{\ell}_A=-d\mathbf{\ell}_B" if curl else
                 r"\hat{\mathbf{n}}_A=-\hat{\mathbf{n}}_B",465,65,a,color)
        separator(c,556,a)
        label(c,"公共边上的环量" if curl else "公共面上的通量",MID,630,32,SOFT,a)
        equation(c,r"\Gamma_A+\Gamma_B=0" if curl else r"\Phi_A+\Phi_B=0",
                 752,67,span(t,19.82,21.98),GOLD)
    b = span(t,21.98,26.12)
    if b:
        label(c,"分块求和，再取极限",MID,249,42,WHITE,b,"bold")
        outer = (r"\sum_i\Gamma_i=\oint_{\partial S}\mathbf{F}\cdot d\mathbf{\ell}" if curl else
                 r"\sum_i\Phi_i=\oiint_{\partial V}\mathbf{F}\cdot\hat{\mathbf{n}}\,dS")
        equation(c,outer,393,56,b,GOLD)
        separator(c,501,b)
        local = (r"\Gamma_i\approx(\nabla\times\mathbf{F})_i\cdot\hat{\mathbf{n}}_i\,\Delta S_i"
                 if curl else r"\Phi_i\approx(\nabla\cdot\mathbf{F})_i\,\Delta V_i")
        equation(c,local,604,51,span(t,22.6,26.12))
        inner = (r"\sum_i\Gamma_i\ \to\ \iint_S(\nabla\times\mathbf{F})\cdot\hat{\mathbf{n}}\,dS"
                 if curl else r"\sum_i\Phi_i\ \to\ \iiint_V\nabla\cdot\mathbf{F}\,dV")
        equation(c,inner,776,54,span(t,23.45,26.12),color)
    a = fade(t,26.12,26.65)
    if a:
        label(c,"斯托克斯定理" if curl else "高斯散度定理",MID,271,52,WHITE,a,"bold")
        lhs = (r"\iint_S (\nabla\times\mathbf{F})\cdot\hat{\mathbf{n}}\,dS" if curl else
               r"\iiint_V \nabla\cdot\mathbf{F}\,dV")
        rhs = (r"\oint_{\partial S}\mathbf{F}\cdot d\mathbf{\ell}" if curl else
               r"\oiint_{\partial V}\mathbf{F}\cdot\hat{\mathbf{n}}\,dS")
        equation(c,lhs,442,69,a,color)
        equation(c,"=",557,64,a)
        equation(c,rhs,677,69,fade(t,26.44,27.09),GOLD)
        label(c,"边界正向由曲面法向按右手定则确定" if curl else "闭合曲面的法向指向体积外部",
              MID,837,29,SOFT,fade(t,26.78,27.44))


def draw(c, time):
    curl = time >= 30
    t = time - 30*curl
    background(c, curl)
    move = fade(t,1.13,3.08)
    center = (mix(960,540,move),526)
    end = mix(1920,1082,move)
    grid(c,center,end,curl)
    radius = 1 - (fade(t,8.73,14.65) if curl else fade(t,5.58,13.35))
    if curl:
        circulation(c,t,center,end,radius)
    else:
        divergence(c,t,center,end,radius)
    heading(c,t,curl)
    caption(c,t,curl)
    dashboard(c,t,curl,radius)
    definition(c,t,curl)
    theorem(c,t,curl)
    ink(c,"071220",max(fade(t,29.56,30), (1-fade(t,0,.36)) if curl else 0))
    c.paint()


class FieldLayer(VMobject):
    def __init__(self):
        super().__init__()
        self.set_points_as_corners([[-1,0,0],[1,0,0]])
        self.time = 0.


class FieldCamera(Camera):
    """每帧直接在 Manim 的 Cairo 画布上绘制流线，避免重建数百个箭头。"""
    def display_vectorized(self, vmobject, ctx):
        if not isinstance(vmobject, FieldLayer):
            return super().display_vectorized(vmobject, ctx)
        ctx.save()
        ctx.identity_matrix()
        ctx.scale(self.pixel_width/1920, self.pixel_height/1080)
        draw(ctx, vmobject.time)
        ctx.restore()
        return self


class ChapterOne(Scene):
    def __init__(self, **kwargs):
        super().__init__(camera_class=FieldCamera, **kwargs)

    def construct(self):
        layer = FieldLayer()
        self.add(layer)
        self.play(UpdateFromAlphaFunc(layer, lambda m, a: setattr(m, "time", float(60*a))),
                  rate_func=linear, run_time=60)


if __name__ == "__main__":
    target = Path(__file__).with_name("ch1-derivation.mp4")
    with tempfile.TemporaryDirectory() as work, tempconfig({
        "media_dir": work, "pixel_width": 1920, "pixel_height": 1080,
        "frame_rate": 30, "disable_caching": True, "renderer": "cairo",
        "output_file": target.stem, "progress_bar": "none",
    }):
        scene = ChapterOne()
        scene.render()
        shutil.copyfile(scene.renderer.file_writer.movie_file_path, target)
