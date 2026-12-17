# -*- coding: utf-8 -*-
"""제주 테마 배경(z-scene)·전경(z-near) SVG 생성기.
기본 구도: 전경 덩어리=왼쪽, 본문 텍스트=오른쪽, 광원(해/달)=왼쪽 위.
본문이 왼쪽인 장은 그림 전체를 좌우 반전해 광원·그림자 방향을 함께 뒤집는다."""
import math, random, os, json

W, H = 1920, 1080
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'svg')
os.makedirs(OUT, exist_ok=True)


def f(v):
    return f"{v:.1f}"


def cr(pts, closed=False):
    """Catmull-Rom 곡선을 SVG path로."""
    n = len(pts)
    if closed:
        d = f"M{f(pts[0][0])},{f(pts[0][1])}"
        for i in range(n):
            p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
            c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
            d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
        return d + "Z"
    P = [pts[0]] + pts + [pts[-1]]
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d


def ridge(pts, fill, bottom=H + 80, extra=''):
    d = cr(pts) + f" L{f(pts[-1][0])},{bottom} L{f(pts[0][0])},{bottom}Z"
    return f'<path d="{d}" fill="{fill}" {extra}/>'


DEFS = '''
<filter id="b3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="b8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="b18" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="18"/></filter>
<filter id="b40" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>
<filter id="night" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.22 0.05 0.03 0 0.004  0.05 0.26 0.07 0 0.01  0.08 0.12 0.40 0 0.035  0 0 0 1 0"/></filter>
<linearGradient id="st1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#77767d"/><stop offset=".5" stop-color="#46454c"/><stop offset="1" stop-color="#2a292f"/></linearGradient>
<linearGradient id="st2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6c6664"/><stop offset=".5" stop-color="#413c3b"/><stop offset="1" stop-color="#262222"/></linearGradient>
<linearGradient id="st3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5f636b"/><stop offset=".55" stop-color="#383b42"/><stop offset="1" stop-color="#202227"/></linearGradient>
<radialGradient id="org" cx=".36" cy=".34" r=".72"><stop offset="0" stop-color="#ffd98a"/><stop offset=".42" stop-color="#f8a31c"/><stop offset="1" stop-color="#cf6a07"/></radialGradient>
<linearGradient id="lf1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5aa45c"/><stop offset="1" stop-color="#22603a"/></linearGradient>
<linearGradient id="lf2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b8049"/><stop offset="1" stop-color="#174a2b"/></linearGradient>
<linearGradient id="lf3" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2c6a3c"/><stop offset="1" stop-color="#0f3520"/></linearGradient>
<linearGradient id="trunk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a6243"/><stop offset=".5" stop-color="#5d3d27"/><stop offset="1" stop-color="#3a2416"/></linearGradient>
<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d6a46c"/><stop offset=".12" stop-color="#c08a52"/><stop offset="1" stop-color="#8c5c31"/></linearGradient>
'''


def doc(body, extra_defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<defs>{DEFS}{extra_defs}</defs>{body}</svg>')


def mirror(s):
    return f'<g transform="translate({W},0) scale(-1,1)">{s}</g>'


# ---------------------------------------------------------------- 하늘
def sky(mode, sx, sy, rng, clouds=True, top=None, bot=None):
    out = []
    if mode == 'day':
        t = top or '#3f8fdc'
        b = bot or '#dff1f7'
        out.append(f'<linearGradient id="skyg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t}"/>'
                   f'<stop offset=".55" stop-color="#8fc8ec"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        out.append(f'<rect width="{W}" height="{H}" fill="url(#skyg)"/>')
        out.append(f'<radialGradient id="sung"><stop offset="0" stop-color="#fffbe6" stop-opacity="1"/>'
                   f'<stop offset=".12" stop-color="#fff3c4" stop-opacity=".9"/><stop offset=".4" stop-color="#ffe9a8" stop-opacity=".25"/>'
                   f'<stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>')
        out.append(f'<circle cx="{sx}" cy="{sy}" r="520" fill="url(#sung)"/>')
        out.append(f'<circle cx="{sx}" cy="{sy}" r="46" fill="#fffdf2"/>')
        if clouds:
            g = []
            for _ in range(7):
                cx = rng.uniform(100, 1850)
                cy = rng.uniform(120, 430)
                w = rng.uniform(160, 340)
                for k in range(6):
                    g.append(f'<ellipse cx="{f(cx + rng.uniform(-w * .5, w * .5))}" cy="{f(cy + rng.uniform(-18, 14))}" '
                             f'rx="{f(rng.uniform(w * .25, w * .45))}" ry="{f(rng.uniform(22, 44))}" fill="#ffffff"/>')
            out.append(f'<g filter="url(#b18)" opacity=".78">{"".join(g)}</g>')
    else:
        out.append('<linearGradient id="skyn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a1c"/>'
                   '<stop offset=".55" stop-color="#101f45"/><stop offset="1" stop-color="#2a3f70"/></linearGradient>')
        out.append(f'<rect width="{W}" height="{H}" fill="url(#skyn)"/>')
        st = []
        for _ in range(260):
            x = rng.uniform(0, W)
            y = rng.uniform(0, 640) ** 1.0
            r = rng.choice([0.9, 1.1, 1.3, 1.6, 2.1])
            st.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#ffffff" opacity="{rng.uniform(.35, .95):.2f}"/>')
        out.append(''.join(st))
        big = []
        for _ in range(14):
            x = rng.uniform(0, W)
            y = rng.uniform(30, 480)
            big.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="5" fill="#cfe3ff" opacity=".55"/>')
        out.append(f'<g filter="url(#b3)">{"".join(big)}</g>')
        out.append('<radialGradient id="moong"><stop offset="0" stop-color="#e8f0ff" stop-opacity=".55"/>'
                   '<stop offset=".25" stop-color="#bcd2ff" stop-opacity=".18"/><stop offset="1" stop-color="#bcd2ff" stop-opacity="0"/></radialGradient>')
        out.append(f'<circle cx="{sx}" cy="{sy}" r="360" fill="url(#moong)"/>')
        out.append(f'<circle cx="{sx}" cy="{sy}" r="40" fill="#f6f3e4"/>')
        out.append(f'<circle cx="{sx + 13}" cy="{sy - 9}" r="34" fill="#0d1838" opacity=".92"/>')  # 초승달
        if clouds:
            g = []
            for _ in range(5):
                cx = rng.uniform(100, 1850)
                cy = rng.uniform(160, 420)
                w = rng.uniform(200, 380)
                for k in range(5):
                    g.append(f'<ellipse cx="{f(cx + rng.uniform(-w * .5, w * .5))}" cy="{f(cy + rng.uniform(-14, 14))}" '
                             f'rx="{f(rng.uniform(w * .25, w * .45))}" ry="{f(rng.uniform(16, 30))}" fill="#33497a"/>')
            out.append(f'<g filter="url(#b18)" opacity=".45">{"".join(g)}</g>')
    return ''.join(out)


# ---------------------------------------------------------------- 지형
def hallasan(cx, top_y, hw, base_y, fill, snow=True, snow_amt=.26, uid='h'):
    h = base_y - top_y
    pts = [(cx - hw * 1.25, base_y + 30), (cx - hw, base_y), (cx - hw * .62, base_y - h * .42),
           (cx - hw * .33, top_y + h * .16), (cx - hw * .13, top_y + h * .02), (cx - hw * .06, top_y),
           (cx - hw * .02, top_y + h * .035), (cx + hw * .03, top_y + h * .03), (cx + hw * .07, top_y - h * .005),
           (cx + hw * .15, top_y + h * .03), (cx + hw * .36, top_y + h * .2), (cx + hw * .66, base_y - h * .38),
           (cx + hw, base_y), (cx + hw * 1.25, base_y + 30)]
    d = cr(pts) + f" L{f(cx + hw * 1.25)},{H + 80} L{f(cx - hw * 1.25)},{H + 80}Z"
    s = [f'<clipPath id="cp{uid}"><path d="{d}"/></clipPath>']
    s.append(f'<linearGradient id="mg{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{fill[0]}"/>'
             f'<stop offset="1" stop-color="{fill[1]}"/></linearGradient>')
    s.append(f'<path d="{d}" fill="url(#mg{uid})"/>')
    if snow:
        sy = top_y + h * snow_amt
        sp = [(cx - hw * .7, top_y - 50)]
        n = 26
        rng = random.Random(7)
        for i in range(n + 1):
            x = cx - hw * .7 + (hw * 1.4) * i / n
            dist = abs(x - cx) / (hw * .7)
            y = sy + (1 - dist) * h * .05 - dist * h * .06 + (rng.uniform(0, h * .09) if i % 2 else -rng.uniform(0, h * .03))
            sp.append((x, y))
        sp.append((cx + hw * .7, top_y - 50))
        sd = 'M' + ' L'.join(f"{f(x)},{f(y)}" for x, y in sp) + 'Z'
        s.append(f'<linearGradient id="sg{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/>'
                 f'<stop offset="1" stop-color="#c9d6e6"/></linearGradient>')
        s.append(f'<g clip-path="url(#cp{uid})"><path d="{sd}" fill="url(#sg{uid})" opacity=".95"/></g>')
    return ''.join(s)


def oreum(cx, base_y, w, h, fill, crater=False, shade=None):
    pts = [(cx - w * .62, base_y + 6), (cx - w * .5, base_y), (cx - w * .3, base_y - h * .58), (cx - w * .12, base_y - h * .96),
           (cx, base_y - h * (0.93 if crater else 1.0)), (cx + w * .13, base_y - h * .97), (cx + w * .32, base_y - h * .55),
           (cx + w * .5, base_y), (cx + w * .62, base_y + 6)]
    d = cr(pts) + f" L{f(cx + w * .62)},{f(base_y + 400)} L{f(cx - w * .62)},{f(base_y + 400)}Z"
    s = f'<path d="{d}" fill="{fill}"/>'
    if shade:  # 그늘진 오른쪽 사면
        d2 = cr(pts[4:]) + f" L{f(cx + w * .62)},{f(base_y + 400)} L{f(cx + w * .05)},{f(base_y + 400)}Z"
        s += f'<path d="{d2}" fill="{shade}" opacity=".55"/>'
    return s


def field_walls(rng, y0, y1, color='#3e3a33', density=1.0):
    """밭담: 원근감 있는 밭 경계(점선 돌줄)."""
    out = []
    y = y0
    while y < y1:
        t = (y - y0) / max(1, (y1 - y0))
        sc = .5 + t * 1.6
        # 가로 경계
        pts = []
        x = -40
        while x < W + 40:
            pts.append((x, y + math.sin(x / 210 + y) * 6 * sc))
            x += 6 * sc
        for (x, yy) in pts:
            if rng.random() < .86 * density:
                out.append(f'<ellipse cx="{f(x)}" cy="{f(yy)}" rx="{f(3.4 * sc)}" ry="{f(2.2 * sc)}" fill="{color}"/>')
        y += 22 * sc + rng.uniform(4, 18) * sc
    return ''.join(out)


def field_patches(rng, y0, y1, colors):
    out = []
    y = y0
    while y < y1:
        t = (y - y0) / max(1, (y1 - y0))
        hh = (22 + t * 70) * rng.uniform(.8, 1.3)
        x = -60
        while x < W + 60:
            ww = rng.uniform(140, 420) * (.6 + t)
            c = rng.choice(colors)
            out.append(f'<path d="M{f(x)},{f(y)} L{f(x + ww)},{f(y + rng.uniform(-4, 4))} L{f(x + ww + 8)},{f(y + hh)} L{f(x - 8)},{f(y + hh)}Z" fill="{c}"/>')
            x += ww
        y += hh
    return ''.join(out)


def small_tree(x, y, r, rng, oranges=True, dark='#1f5530', mid='#2f6e3d'):
    s = [f'<ellipse cx="{f(x + r * .3)}" cy="{f(y + r * .8)}" rx="{f(r * 1.1)}" ry="{f(r * .25)}" fill="#000" opacity=".18"/>']
    s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{dark}"/>')
    s.append(f'<circle cx="{f(x - r * .25)}" cy="{f(y - r * .25)}" r="{f(r * .62)}" fill="{mid}"/>')
    if oranges:
        for _ in range(max(2, int(r / 5))):
            a = rng.uniform(0, 6.28)
            d = rng.uniform(0, r * .8)
            s.append(f'<circle cx="{f(x + math.cos(a) * d)}" cy="{f(y + math.sin(a) * d)}" r="{f(max(1.6, r * .13))}" fill="#f59e0b"/>')
    return ''.join(s)


def cypress(x, base, h, w, c='#173d28'):
    return (f'<path d="M{f(x)},{f(base - h)} C{f(x + w * .6)},{f(base - h * .7)} {f(x + w * .55)},{f(base - h * .2)} {f(x + w * .1)},{f(base)} '
            f'L{f(x - w * .1)},{f(base)} C{f(x - w * .55)},{f(base - h * .2)} {f(x - w * .6)},{f(base - h * .7)} {f(x)},{f(base - h)}Z" fill="{c}"/>')


def house(x, base, w, h, roof, rng, lit=False):
    s = []
    s.append(f'<rect x="{f(x)}" y="{f(base - h)}" width="{f(w)}" height="{f(h)}" fill="#d9d2c3"/>')
    s.append(f'<rect x="{f(x + w * .62)}" y="{f(base - h)}" width="{f(w * .38)}" height="{f(h)}" fill="#b9b1a2"/>')
    win = []
    for k in range(2):
        wx = x + w * (.14 + k * .26)
        win.append((wx, base - h * .62, w * .14, h * .32))
    for (wx, wy, ww, wh) in win:
        s.append(f'<rect x="{f(wx)}" y="{f(wy)}" width="{f(ww)}" height="{f(wh)}" fill="#3b4a5a"/>')
    if roof == 'thatch':
        rd = f"M{f(x - w * .08)},{f(base - h)} Q{f(x + w * .5)},{f(base - h - h * 1.05)} {f(x + w * 1.08)},{f(base - h)}Z"
        s.append(f'<path d="{rd}" fill="#c6a066"/>')
        for k in range(1, 5):
            xx = x - w * .08 + (w * 1.16) * k / 5
            s.append(f'<path d="M{f(xx)},{f(base - h)} Q{f(x + w * .5)},{f(base - h - h * .9)} {f(x + w * .5)},{f(base - h - h * .5)}" stroke="#8c6a3c" stroke-width="1.4" fill="none" opacity=".6"/>')
    else:
        col = roof
        rd = (f"M{f(x - w * .07)},{f(base - h)} L{f(x + w * .2)},{f(base - h - h * .55)} L{f(x + w * .82)},{f(base - h - h * .55)} "
              f"L{f(x + w * 1.07)},{f(base - h)}Z")
        s.append(f'<path d="{rd}" fill="{col}"/>')
        s.append(f'<path d="M{f(x + w * .5)},{f(base - h - h * .55)} L{f(x + w * .82)},{f(base - h - h * .55)} L{f(x + w * 1.07)},{f(base - h)} L{f(x + w * .5)},{f(base - h)}Z" fill="#000" opacity=".16"/>')
    return ''.join(s), win


def lights_for(wins, rng, prob=.75):
    s = []
    for (wx, wy, ww, wh) in wins:
        if rng.random() < prob:
            s.append(f'<rect x="{f(wx)}" y="{f(wy)}" width="{f(ww)}" height="{f(wh)}" fill="#ffd27a"/>')
            s.append(f'<ellipse cx="{f(wx + ww / 2)}" cy="{f(wy + wh / 2)}" rx="{f(ww * 2.2)}" ry="{f(wh * 1.8)}" fill="#ffc35a" opacity=".22" filter="url(#b8)"/>')
    return ''.join(s)


def turbine(x, base, h):
    s = f'<path d="M{f(x - 2.2)},{f(base)} L{f(x - 1)},{f(base - h)} L{f(x + 1)},{f(base - h)} L{f(x + 2.2)},{f(base)}Z" fill="#f2f4f6"/>'
    for a in (15, 135, 255):
        r = math.radians(a)
        L = h * .42
        s += f'<path d="M{f(x)},{f(base - h)} L{f(x + math.cos(r) * L)},{f(base - h + math.sin(r) * L)}" stroke="#f2f4f6" stroke-width="2.4" stroke-linecap="round"/>'
    return s, (x, base - h)


def sea(y0, y1, mode, sx, rng):
    out = []
    if mode == 'day':
        out.append(f'<linearGradient id="seag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2d77b8"/>'
                   f'<stop offset=".5" stop-color="#3f97cf"/><stop offset="1" stop-color="#6cc0dd"/></linearGradient>')
        out.append(f'<rect x="0" y="{y0}" width="{W}" height="{y1 - y0}" fill="url(#seag)"/>')
        for _ in range(140):
            y = rng.uniform(y0 + 4, y1)
            t = (y - y0) / (y1 - y0)
            x = rng.gauss(sx, 260)
            w = rng.uniform(10, 60) * (.4 + t)
            out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(1.2 + t * 2)}" fill="#ffffff" opacity="{rng.uniform(.2, .7):.2f}"/>')
        for _ in range(90):
            y = rng.uniform(y0 + 4, y1)
            t = (y - y0) / (y1 - y0)
            x = rng.uniform(0, W)
            out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(rng.uniform(20, 90) * (.3 + t))}" height="{f(1 + t * 1.5)}" fill="#e6f6ff" opacity=".28"/>')
    else:
        out.append(f'<linearGradient id="sean" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14254c"/>'
                   f'<stop offset="1" stop-color="#0a1430"/></linearGradient>')
        out.append(f'<rect x="0" y="{y0}" width="{W}" height="{y1 - y0}" fill="url(#sean)"/>')
        for _ in range(120):
            y = rng.uniform(y0 + 4, y1)
            t = (y - y0) / (y1 - y0)
            x = rng.gauss(sx, 70 + t * 90)
            w = rng.uniform(10, 50) * (.4 + t)
            out.append(f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(1 + t * 2)}" fill="#dfe9ff" opacity="{rng.uniform(.25, .75):.2f}"/>')
    return ''.join(out)


# ---------------------------------------------------------------- 전경 요소
def stone(rng, cx, cy, rx, ry, grad=None):
    grad = grad or rng.choice(['st1', 'st2', 'st3'])
    n = 10
    rot = rng.uniform(-.35, .35)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = rng.uniform(.82, 1.07)
        x, y = rx * r * math.cos(a), ry * r * math.sin(a)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    s = [f'<path d="{cr(pts, True)}" fill="url(#{grad})" stroke="#16151a" stroke-opacity=".6" stroke-width="{f(max(1.6, rx * .045))}"/>']
    for _ in range(min(9, int(rx * ry / 500) + 2)):
        hx = cx + rng.uniform(-.6, .6) * rx
        hy = cy + rng.uniform(-.45, .6) * ry
        hr = rng.uniform(.03, .08) * rx
        s.append(f'<ellipse cx="{f(hx)}" cy="{f(hy)}" rx="{f(hr)}" ry="{f(hr * .7)}" fill="#141317" opacity=".55"/>')
    s.append(f'<ellipse cx="{f(cx - rx * .3)}" cy="{f(cy - ry * .45)}" rx="{f(rx * .38)}" ry="{f(ry * .16)}" fill="#ffffff" opacity=".07"/>')
    return ''.join(s)


def stone_wall(rng, x0, x1, top_fn, scale_fn, base=H + 70):
    out = []
    x = x0
    while x < x1:
        sc = scale_fn(x)
        rx = rng.uniform(40, 58) * sc
        cx = x + rx
        top = top_fn(cx)
        y = base + rng.uniform(0, 30) * sc
        while True:
            ry = rng.uniform(26, 36) * sc
            cy = y - ry
            if cy < top:
                break
            out.append(stone(rng, cx + rng.uniform(-7, 7) * sc, cy, rx * rng.uniform(.9, 1.08), ry))
            y -= ry * 2 * rng.uniform(.8, .9)
        x += rx * 2 * .88
    return ''.join(out)


def leaf(x, y, L, ang, grad, rib=True):
    r = math.radians(ang)
    ca, sa = math.cos(r), math.sin(r)
    w = L * .42

    def T(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    p0 = T(0, 0)
    p1 = T(L, 0)
    c1 = T(L * .3, -w)
    c2 = T(L * .75, -w * .8)
    c3 = T(L * .75, w * .8)
    c4 = T(L * .3, w)
    d = (f"M{f(p0[0])},{f(p0[1])} C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p1[0])},{f(p1[1])} "
         f"C{f(c3[0])},{f(c3[1])} {f(c4[0])},{f(c4[1])} {f(p0[0])},{f(p0[1])}Z")
    s = f'<path d="{d}" fill="url(#{grad})"/>'
    if rib:
        s += f'<path d="M{f(p0[0])},{f(p0[1])} L{f(T(L * .85, 0)[0])},{f(T(L * .85, 0)[1])}" stroke="#a8d49a" stroke-opacity=".35" stroke-width="{f(max(1, L * .04))}"/>'
    return s


def blob(rng, cx, cy, r, n=14, jit=.18):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * rng.uniform(1 - jit, 1 + jit * .6)
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * .9))
    return cr(pts, True)


def camellia_bush(rng, cx, cy, r, nleaf=260, nflower=16, light=(-1, -1)):
    out = [f'<path d="{blob(rng, cx, cy, r)}" fill="#0f2f1c"/>']
    lx, ly = light
    for _ in range(nleaf):
        a = rng.uniform(0, 6.283)
        d = math.sqrt(rng.random()) * r * .98
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .9
        lit = ((x - cx) * lx + (y - cy) * ly) / (r + 1)
        g = 'lf1' if lit > .35 else ('lf2' if lit > -.2 else 'lf3')
        out.append(leaf(x, y, rng.uniform(34, 52) * (r / 300) ** .3, rng.uniform(0, 360), g))
    for _ in range(nflower):
        a = rng.uniform(0, 6.283)
        d = math.sqrt(rng.random()) * r * .82
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * .9
        pr = rng.uniform(13, 18) * (r / 300) ** .3
        out.append(f'<circle cx="{f(x + 4)}" cy="{f(y + 5)}" r="{f(pr * 1.9)}" fill="#000" opacity=".22"/>')
        for k in range(6):
            aa = k * 1.047 + rng.uniform(-.1, .1)
            out.append(f'<circle cx="{f(x + math.cos(aa) * pr * .85)}" cy="{f(y + math.sin(aa) * pr * .85)}" r="{f(pr)}" fill="{rng.choice(["#d81f3a", "#c4162f", "#e3344d"])}" stroke="#8e0f22" stroke-opacity=".5" stroke-width="1.2"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(pr * .55)}" fill="#f7c948"/>')
        out.append(f'<circle cx="{f(x - pr * .5)}" cy="{f(y - pr * .6)}" r="{f(pr * .45)}" fill="#ffffff" opacity=".22"/>')
    return ''.join(out)


def tangerine_tree(rng, base_x, ccx, ccy, r, nleaf=420, norange=30, light=(-1, -1)):
    out = []
    # 줄기
    tx = base_x
    d = (f"M{f(tx - 46)},{H + 60} C{f(tx - 40)},{f(H - 160)} {f(ccx - 30)},{f(ccy + r * .7)} {f(ccx - 14)},{f(ccy + r * .2)} "
         f"L{f(ccx + 18)},{f(ccy + r * .2)} C{f(ccx + 10)},{f(ccy + r * .7)} {f(tx + 34)},{f(H - 150)} {f(tx + 46)},{H + 60}Z")
    out.append(f'<path d="{d}" fill="url(#trunk)"/>')
    for (bx, by, ex, ey, w) in [(ccx - 10, ccy + r * .45, ccx - r * .55, ccy - r * .05, 14), (ccx + 6, ccy + r * .4, ccx + r * .5, ccy + r * .05, 12)]:
        out.append(f'<path d="M{f(bx)},{f(by)} Q{f((bx + ex) / 2)},{f(by - 30)} {f(ex)},{f(ey)}" stroke="#5d3d27" stroke-width="{w}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="{blob(rng, ccx, ccy, r, 18, .14)}" fill="#123b22"/>')
    lx, ly = light
    for _ in range(nleaf):
        a = rng.uniform(0, 6.283)
        dd = math.sqrt(rng.random()) * r * 1.0
        x, y = ccx + math.cos(a) * dd, ccy + math.sin(a) * dd * .9
        lit = ((x - ccx) * lx + (y - ccy) * ly) / (r + 1)
        g = 'lf1' if lit > .3 else ('lf2' if lit > -.25 else 'lf3')
        out.append(leaf(x, y, rng.uniform(26, 40), rng.uniform(0, 360), g, rib=False))
    for _ in range(norange):
        a = rng.uniform(0, 6.283)
        dd = math.sqrt(rng.random()) * r * .9
        x, y = ccx + math.cos(a) * dd, ccy + math.sin(a) * dd * .9
        orr = rng.uniform(17, 25)
        out.append(f'<circle cx="{f(x + 5)}" cy="{f(y + 6)}" r="{f(orr)}" fill="#000" opacity=".22"/>')
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(orr)}" fill="url(#org)"/>')
        out.append(leaf(x - 2, y - orr * .9, orr * .9, rng.uniform(-150, -100), 'lf2', rib=False))
    return ''.join(out)


def eulalia(rng, x0, x1, base, hmin, hmax, n, lean=(-.15, .35)):
    out = []
    stems = []
    for _ in range(n):
        x = rng.uniform(x0, x1)
        h = rng.uniform(hmin, hmax)
        ln = rng.uniform(*lean) * h
        stems.append((x, h, ln))
    stems.sort(key=lambda s: s[1])
    for (x, h, ln) in stems:
        # 잎
        for k in range(2):
            lh = h * rng.uniform(.35, .6)
            dx = rng.choice([-1, 1]) * rng.uniform(.25, .6) * lh
            out.append(f'<path d="M{f(x)},{f(base)} Q{f(x + dx * .2)},{f(base - lh * .8)} {f(x + dx)},{f(base - lh * .6)}" stroke="#7d7a45" stroke-width="5" fill="none" stroke-linecap="round"/>')
        tx, ty = x + ln, base - h
        out.append(f'<path d="M{f(x)},{f(base)} Q{f(x + ln * .25)},{f(base - h * .6)} {f(tx)},{f(ty)}" stroke="#b29f6c" stroke-width="3.2" fill="none" stroke-linecap="round"/>')
        out.append(f'<ellipse cx="{f(tx + ln * .06)}" cy="{f(ty + 34)}" rx="22" ry="44" fill="#fff4d6" opacity=".22" filter="url(#b8)"/>')
        for k in range(9):
            ang = math.radians(rng.uniform(55, 125))
            L = rng.uniform(34, 70)
            sx, sy = tx + rng.uniform(-4, 4), ty + k * 7
            ex, ey = sx + math.cos(ang) * L * (1 if ln > 0 else -1) * .6, sy + math.sin(ang) * L
            out.append(f'<path d="M{f(sx)},{f(sy)} Q{f((sx + ex) / 2 + 8)},{f(sy + 6)} {f(ex)},{f(ey)}" stroke="{rng.choice(["#efe3c2", "#e2d2a8", "#f7efd9"])}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".92"/>')
    return ''.join(out)


def grass_strip(rng, x0, x1, top_fn, hmax=70, color_ground='#2e3f1f'):
    out = []
    pts = [(x0 - 40, H + 80)]
    x = x0 - 40
    while x <= x1 + 40:
        pts.append((x, top_fn(x) + rng.uniform(0, 10)))
        x += 30
    pts.append((x1 + 40, H + 80))
    out.append('<path d="M' + ' L'.join(f"{f(a)},{f(b)}" for a, b in pts) + 'Z" fill="' + color_ground + '"/>')
    x = x0 - 30
    while x < x1 + 30:
        top = top_fn(x)
        h = rng.uniform(.4, 1) * hmax
        w = rng.uniform(4, 8)
        ln = rng.uniform(-.35, .35) * h
        c = rng.choice(['#4d6b2a', '#5f7d33', '#3d5a24', '#7b8a3e', '#8f9548'])
        out.append(f'<path d="M{f(x - w)},{f(top + 14)} Q{f(x + ln * .2)},{f(top - h * .6)} {f(x + ln)},{f(top - h)} Q{f(x + ln * .25 + w * .4)},{f(top - h * .5)} {f(x + w)},{f(top + 14)}Z" fill="{c}"/>')
        x += rng.uniform(5, 11)
    return ''.join(out)


def pine_branch(rng, sx, sy, ex, ey, clusters=9):
    out = []
    mx, my = (sx + ex) / 2, (sy + ey) / 2 + 60
    out.append(f'<path d="M{f(sx)},{f(sy)} Q{f(mx)},{f(my)} {f(ex)},{f(ey)}" stroke="#4a3020" stroke-width="26" fill="none" stroke-linecap="round"/>')
    out.append(f'<path d="M{f(sx)},{f(sy - 6)} Q{f(mx)},{f(my - 6)} {f(ex)},{f(ey - 5)}" stroke="#7a5638" stroke-width="7" fill="none" stroke-linecap="round" opacity=".6"/>')
    for i in range(clusters):
        t = (i + 1) / (clusters + 1)
        bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t ** 2 * ex
        by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t ** 2 * ey
        cx, cy = bx + rng.uniform(-70, 70), by + rng.uniform(30, 120)
        out.append(f'<path d="M{f(bx)},{f(by)} L{f(cx)},{f(cy)}" stroke="#4a3020" stroke-width="9" stroke-linecap="round"/>')
        R = rng.uniform(70, 110)
        g = []
        for k in range(70):
            a = rng.uniform(0, 6.283)
            L = R * rng.uniform(.5, 1)
            g.append(f'<path d="M{f(cx)},{f(cy)} L{f(cx + math.cos(a) * L)},{f(cy + math.sin(a) * L * .8)}" stroke="{rng.choice(["#1f4a2c", "#2a5f37", "#173a23", "#3a7445"])}" stroke-width="3" stroke-linecap="round"/>')
        out.append(''.join(g))
    return ''.join(out)


def soft_shadow(cx, cy, rx, ry, op=.3):
    return f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="#000" opacity="{op}" filter="url(#b18)"/>'


# ================================================================ 장면(배경)
SUN = (330, 235)


def haze(y0, y1, mode):
    c = '#eaf5fb' if mode == 'day' else '#2a3f70'
    return (f'<linearGradient id="hz" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity="0"/>'
            f'<stop offset=".6" stop-color="{c}" stop-opacity=".45"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
            f'<rect x="0" y="{y0}" width="{W}" height="{y1 - y0}" fill="url(#hz)"/>')


def wrap_land(mode, land, lights=''):
    if mode == 'day':
        return land
    return f'<g filter="url(#night)">{land}</g>{lights}'


def scene_oreum(mode, seed, hx=1250):
    rng = random.Random(seed)
    s = sky(mode, *SUN, random.Random(seed + 1))
    L = []
    L.append(hallasan(hx, 340, 760, 640, ('#86a6bb', '#6c879c'), uid='o'))
    L.append(ridge([(-60, 648), (300, 618), (700, 640), (1100, 606), (1500, 630), (1980, 604)], '#7a9a7b'))
    tl = []
    for i, x in enumerate([1430, 1530, 1640, 1760, 1860]):
        t, top = turbine(x, 620 - (x - 1400) * .03, 70 + (i % 2) * 8)
        L.append(t)
        tl.append(top)
    L.append(haze(520, 700, 'day'))
    L.append(oreum(470, 712, 560, 175, '#5e8a50', crater=True, shade='#2f5a34'))
    L.append(oreum(1120, 716, 430, 120, '#6c9555', shade='#3a6438'))
    L.append(oreum(1720, 714, 520, 150, '#618d4f', crater=True, shade='#355f37'))
    L.append(f'<rect x="0" y="700" width="{W}" height="{H - 700}" fill="#7c9d52"/>')
    L.append(field_patches(rng, 704, 1080, ['#7da552', '#93b25e', '#6f9a47', '#a9b66b', '#5f8c43', '#b9a36a', '#88a24f']))
    L.append(field_walls(rng, 708, 1080))
    for k in range(9):
        L.append(cypress(rng.uniform(40, 1880), 760 + k * 6, rng.uniform(40, 70), 16))
    lights = ''
    if mode == 'night':
        lights = ''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" fill="#ff4d4d"/><circle cx="{f(x)}" cy="{f(y)}" r="10" fill="#ff4d4d" opacity=".25"/>' for x, y in tl)
        lr = random.Random(seed + 5)
        lights += ''.join(f'<circle cx="{f(lr.uniform(0, W))}" cy="{f(lr.uniform(712, 760))}" r="{lr.choice([1.6, 2.2, 2.8])}" fill="#ffd27a" opacity=".85"/>' for _ in range(40))
    return s + wrap_land(mode, ''.join(L), lights)


def scene_coast(mode, seed, lighthouse=False):
    rng = random.Random(seed)
    s = sky(mode, *SUN, random.Random(seed + 1))
    hz = 566
    L = []
    # 먼 해안선(오른쪽)
    L.append(ridge([(1180, hz + 2), (1400, hz - 14), (1650, hz - 22), (1980, hz - 10)], '#5b7a68'))
    # 응회구(분화구가 평평한 산) - 왼쪽
    cone = [(300, hz + 4), (420, hz - 40), (520, hz - 128), (590, hz - 162), (700, hz - 170), (800, hz - 160), (870, hz - 120), (960, hz - 36), (1060, hz + 4)]
    L.append(ridge(cone, '#6b8a56'))
    for i in range(14):
        x = 540 + i * 24
        L.append(f'<path d="M{x},{hz - 160 + abs(i - 7) * 3} L{x + rng.uniform(-30, 30)},{hz}" stroke="#4d5c40" stroke-width="{rng.uniform(4, 9):.1f}" opacity=".35"/>')
    L.append(haze(470, 600, 'day'))
    land = ''.join(L)
    seapart = sea(hz, H, mode, SUN[0], random.Random(seed + 2))
    # 앞 해안 바위 띠
    R = []
    x = -80
    while x < W + 80:
        rx = rng.uniform(60, 140)
        R.append(stone(rng, x, rng.uniform(960, 1040), rx, rx * .45))
        x += rx * 1.2
    R.append(''.join(f'<path d="M{f(x0)},{f(y0)} q40,-8 80,0 t80,0" stroke="#ffffff" stroke-width="3" fill="none" opacity=".55"/>'
                     for x0, y0 in [(rng.uniform(0, W), rng.uniform(905, 945)) for _ in range(26)]))
    lights = ''
    if lighthouse:
        bw = f'<path d="M300,{hz + 150} L720,{hz + 150} L730,{hz + 172} L288,{hz + 172}Z" fill="#9aa3ab"/>'
        bw += f'<path d="M288,{hz + 172} L730,{hz + 172} L730,{hz + 182} L288,{hz + 182}Z" fill="#6d757c"/>'
        lx, ly = 660, hz + 150
        bw += f'<path d="M{lx - 18},{ly} L{lx - 12},{ly - 118} L{lx + 12},{ly - 118} L{lx + 18},{ly}Z" fill="#f4f4f2"/>'
        bw += f'<path d="M{lx},{ly} L{lx + 6},{ly - 118} L{lx + 12},{ly - 118} L{lx + 18},{ly}Z" fill="#c9ccd0"/>'
        bw += f'<rect x="{lx - 13}" y="{ly - 80}" width="26" height="16" fill="#d8343f"/>'
        bw += f'<rect x="{lx - 10}" y="{ly - 136}" width="20" height="18" fill="#3a4049"/>'
        bw += f'<path d="M{lx - 14},{ly - 136} L{lx},{ly - 152} L{lx + 14},{ly - 136}Z" fill="#d8343f"/>'
        land2 = bw
        if mode == 'night':
            lights += (f'<circle cx="{lx}" cy="{ly - 127}" r="7" fill="#fff6c8"/><circle cx="{lx}" cy="{ly - 127}" r="40" fill="#ffe27a" opacity=".35" filter="url(#b8)"/>'
                       f'<linearGradient id="beamg" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff0b0" stop-opacity=".32"/><stop offset="1" stop-color="#fff0b0" stop-opacity="0"/></linearGradient>'
                       f'<path d="M{lx},{ly - 127} L{lx - 700},{ly - 230} L{lx - 700},{ly - 40}Z" fill="url(#beamg)" filter="url(#b8)"/>')
    else:
        land2 = ''
    if mode == 'night':
        lr = random.Random(seed + 7)
        lights += ''.join(f'<circle cx="{f(lr.uniform(1200, W))}" cy="{f(lr.uniform(hz - 16, hz))}" r="{lr.choice([1.4, 2, 2.6])}" fill="#ffd27a" opacity=".9"/>' for _ in range(36))
        return s + f'<g filter="url(#night)">{land}</g>' + seapart + f'<g filter="url(#night)">{land2}{"".join(R)}</g>' + lights
    return s + land + seapart + land2 + ''.join(R)


def scene_orchard(mode, seed):
    rng = random.Random(seed)
    s = sky(mode, *SUN, random.Random(seed + 1))
    L = [hallasan(1150, 370, 700, 640, ('#89a8bb', '#6f8aa0'), uid='r')]
    L.append(ridge([(-60, 640), (400, 622), (900, 640), (1400, 618), (1980, 634)], '#6f9070'))
    L.append(haze(540, 680, 'day'))
    L.append(f'<rect x="0" y="650" width="{W}" height="{H - 650}" fill="#6c8a45"/>')
    rows = []
    y = 662
    j = 0
    while y < 1120:
        r = 9 + (y - 650) * .085
        rows.append((y, r, j))
        y += r * 2.25
        j += 1
    for (y, r, j) in rows:
        L.append(f'<rect x="0" y="{f(y + r * .55)}" width="{W}" height="{f(r * .9)}" fill="#5e7a3a" opacity=".55"/>')
        if j % 3 == 2:
            for x in range(-40, W + 60, int(max(16, r * 1.5))):
                L.append(cypress(x + rng.uniform(-6, 6), y + r * .6, r * 3.0, r * .8, '#18402a'))
        else:
            x = -40 + rng.uniform(0, r * 2)
            while x < W + 60:
                L.append(small_tree(x, y, r, rng))
                x += r * 3.1 + rng.uniform(0, r * .6)
    return s + wrap_land(mode, ''.join(L))


def scene_village(mode, seed, hero=False):
    rng = random.Random(seed)
    s = sky(mode, *SUN, random.Random(seed + 1))
    L = []
    if hero:
        L.append(hallasan(960, 330, 980, 690, ('#8fb0c4', '#6f8ca3'), snow_amt=.3, uid='v'))
    else:
        L.append(hallasan(1300, 360, 760, 660, ('#8aaabe', '#6e8ba1'), uid='v'))
    L.append(haze(560, 720, 'day'))
    L.append(oreum(300, 726, 480, 120, '#5f8a50', crater=True, shade='#33603a'))
    L.append(oreum(1640, 724, 520, 110, '#668f53', shade='#3a6639'))
    L.append(f'<rect x="0" y="716" width="{W}" height="{H - 716}" fill="#76984f"/>')
    L.append(field_patches(rng, 720, 1080, ['#7da552', '#93b25e', '#6f9a47', '#a9b66b', '#5f8c43', '#88a24f']))
    wins = []
    roofs = ['thatch', '#e0773b', '#3f72b8', 'thatch', '#d8643a', '#4a8a6a', 'thatch']
    x = -30
    while x < W + 40:
        w = rng.uniform(70, 120)
        h = w * .42
        base = rng.uniform(772, 800)
        hs, wn = house(x, base, w, h, rng.choice(roofs), rng)
        L.append(hs)
        wins += wn
        L.append(small_tree(x + w + 26, base - 6, rng.uniform(14, 22), rng))
        x += w + rng.uniform(70, 190)
    L.append(field_walls(rng, 804, 1080, density=.9))
    for k in range(8):
        L.append(cypress(rng.uniform(20, 1900), 780 + rng.uniform(0, 20), rng.uniform(50, 80), 18))
    lights = lights_for(wins, random.Random(seed + 9)) if mode == 'night' else ''
    return s + wrap_land(mode, ''.join(L), lights)


def scene_study(mode, seed, view='sea'):
    rng = random.Random(seed)
    wx0, wy0, wx1, wy1 = 210, 130, 900, 740
    wall = []
    wall.append('<linearGradient id="wallg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3e9d8"/><stop offset="1" stop-color="#dccbb0"/></linearGradient>')
    wall.append(f'<rect width="{W}" height="{H}" fill="url(#wallg)"/>')
    for x in range(0, W, 46):
        wall.append(f'<rect x="{x}" y="0" width="2" height="{H}" fill="#c9b493" opacity=".18"/>')
    wall.append(f'<path d="M{wx1 + 40},{wy0 + 40} L{wx1 + 760},{wy0 + 380} L{wx1 + 760},{wy1 + 380} L{wx1 + 40},{wy1 + 40}Z" fill="#fffaf0" opacity="{.28 if mode == "day" else 0}" filter="url(#b40)"/>')
    # 액자(그림 대신 단순한 별자리 액자)
    fx, fy = 1540, 210
    wall.append(f'<rect x="{fx}" y="{fy}" width="210" height="150" fill="#2b3a55" stroke="#8a6a48" stroke-width="10"/>')
    for (a, b) in [(30, 40), (70, 60), (110, 50), (150, 90), (175, 110)]:
        wall.append(f'<circle cx="{fx + a}" cy="{fy + b}" r="3.2" fill="#f5e7a1"/>')
    wall.append(f'<path d="M{fx + 30},{fy + 40} L{fx + 70},{fy + 60} L{fx + 110},{fy + 50} L{fx + 150},{fy + 90} L{fx + 175},{fy + 110}" stroke="#f5e7a1" stroke-width="1.5" fill="none" opacity=".6"/>')
    wall_s = ''.join(wall)
    # 창밖
    outside = sky(mode, wx0 + 200, wy0 + 120, random.Random(seed + 1), clouds=True)
    land = []
    if view == 'sea':
        land.append(hallasan(640, 360, 520, 560, ('#86a6bb', '#6c879c'), uid='w'))
        land_s = ''.join(land)
        sea_s = sea(560, 760, mode, wx0 + 200, random.Random(seed + 2))
        out_land = (land_s if mode == 'day' else f'<g filter="url(#night)">{land_s}</g>') + sea_s
    else:
        land.append(hallasan(600, 380, 520, 600, ('#86a6bb', '#6c879c'), uid='w'))
        land.append(f'<rect x="0" y="600" width="{W}" height="300" fill="#6c8a45"/>')
        yy = 606
        while yy < 760:
            r = 6 + (yy - 600) * .12
            xx = wx0 - 20
            while xx < wx1 + 30:
                land.append(small_tree(xx, yy, r, rng))
                xx += r * 2.3
            yy += r * 1.6
        land_s = ''.join(land)
        out_land = land_s if mode == 'day' else f'<g filter="url(#night)">{land_s}</g>'
    win = [f'<clipPath id="wclip"><rect x="{wx0}" y="{wy0}" width="{wx1 - wx0}" height="{wy1 - wy0}"/></clipPath>',
           f'<g clip-path="url(#wclip)">{outside}{out_land}</g>']
    frame = []
    frame.append(f'<rect x="{wx0}" y="{wy0}" width="{wx1 - wx0}" height="{wy1 - wy0}" fill="none" stroke="#fbf8f2" stroke-width="28"/>')
    frame.append(f'<rect x="{(wx0 + wx1) / 2 - 9}" y="{wy0}" width="18" height="{wy1 - wy0}" fill="#fbf8f2"/>')
    frame.append(f'<rect x="{wx0}" y="{(wy0 + wy1) / 2 - 8}" width="{wx1 - wx0}" height="16" fill="#fbf8f2"/>')
    frame.append(f'<rect x="{wx0 - 40}" y="{wy1 + 12}" width="{wx1 - wx0 + 80}" height="26" fill="#efe7da"/>')
    frame.append(f'<rect x="{wx0 - 40}" y="{wy1 + 38}" width="{wx1 - wx0 + 80}" height="12" fill="#000" opacity=".12"/>')
    # 커튼
    for (cx0, cx1) in [(wx0 - 150, wx0 + 40), (wx1 - 40, wx1 + 150)]:
        frame.append(f'<path d="M{cx0},{wy0 - 60} L{cx1},{wy0 - 60} C{cx1 - 10},{wy0 + 300} {cx1 + 20},{wy1} {cx1 + 10},{wy1 + 210} L{cx0 - 10},{wy1 + 210} C{cx0},{wy1} {cx0 - 20},{wy0 + 300} {cx0},{wy0 - 60}Z" fill="#7fb7ad"/>')
        for k in range(5):
            xx = cx0 + (cx1 - cx0) * (k + .5) / 5
            frame.append(f'<path d="M{xx},{wy0 - 60} C{xx - 8},{wy0 + 300} {xx + 14},{wy1} {xx + 6},{wy1 + 210}" stroke="#4f8a80" stroke-width="10" opacity=".35" fill="none"/>')
    frame.append(f'<rect x="{wx0 - 200}" y="{wy0 - 76}" width="{wx1 - wx0 + 400}" height="18" rx="9" fill="#8a6a48"/>')
    frame_s = ''.join(frame)
    if mode == 'day':
        return wall_s + ''.join(win) + frame_s
    lamp = (520, 860)
    lit = (f'<radialGradient id="lampm"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".45"/>'
           f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
           f'<mask id="lmask"><rect width="{W}" height="{H}" fill="#000"/><ellipse cx="{lamp[0]}" cy="{lamp[1]}" rx="820" ry="620" fill="url(#lampm)"/></mask>'
           f'<filter id="warm" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0.92 0.05 0 0 0.03  0.02 0.72 0.02 0 0.01  0 0.03 0.44 0 0  0 0 0 1 0"/></filter>')
    return (f'<g filter="url(#night)">{wall_s}</g>{lit}<g mask="url(#lmask)" filter="url(#warm)">{wall_s}</g>'
            + ''.join(win) + f'<g filter="url(#night)">{frame_s}</g><g mask="url(#lmask)" filter="url(#warm)" opacity=".85">{frame_s}</g>')


# ================================================================ 전경(투명)
def tangerine_branch(rng, sx, sy, ex, ey):
    out = []
    mx, my = (sx + ex) / 2 + 40, (sy + ey) / 2 + 90
    out.append(f'<path d="M{f(sx)},{f(sy)} Q{f(mx)},{f(my)} {f(ex)},{f(ey)}" stroke="#4e3322" stroke-width="22" fill="none" stroke-linecap="round"/>')
    for i in range(70):
        t = rng.uniform(.05, 1.0)
        bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t ** 2 * ex
        by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t ** 2 * ey
        out.append(leaf(bx + rng.uniform(-40, 40), by + rng.uniform(-30, 50), rng.uniform(34, 52), rng.uniform(-200, 40), rng.choice(['lf1', 'lf2', 'lf2', 'lf3'])))
    for i in range(9):
        t = rng.uniform(.25, .95)
        bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * mx + t ** 2 * ex
        by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * my + t ** 2 * ey + rng.uniform(40, 90)
        orr = rng.uniform(24, 32)
        out.append(f'<path d="M{f(bx)},{f(by - 60)} L{f(bx)},{f(by - orr)}" stroke="#4e3322" stroke-width="4"/>')
        out.append(f'<circle cx="{f(bx)}" cy="{f(by)}" r="{f(orr)}" fill="url(#org)"/>')
        out.append(leaf(bx, by - orr * .9, orr, rng.uniform(-160, -110), 'lf1', rib=False))
    return ''.join(out)


def wrap_near(mode, body, extra=''):
    if mode == 'day':
        return body
    return f'<g filter="url(#night)">{body}</g>{extra}'


def near_tangerine(mode, seed):
    rng = random.Random(seed)
    b = grass_strip(rng, -40, W + 40, lambda x: 868 + 78 * min(1, x / 1100))
    b += tangerine_tree(rng, 330, 210, 330, 360)
    b += eulalia(rng, 380, 760, H + 20, 160, 300, 10)
    return wrap_near(mode, b)


def near_rocks(mode, seed, n_eul=26):
    rng = random.Random(seed)
    b = grass_strip(rng, 500, W + 40, lambda x: 940 + 12 * math.sin(x / 300))
    b += eulalia(rng, 40, 700, H + 20, 300, 560, n_eul)
    b += stone(rng, -40, 760, 230, 290, 'st1')
    b += stone(rng, 180, 960, 300, 200, 'st3')
    b += stone(rng, 520, 1040, 220, 120, 'st2')
    b += eulalia(rng, 330, 520, H + 30, 160, 260, 6)
    return wrap_near(mode, b)


def near_wall_tangerine(mode, seed):
    rng = random.Random(seed)
    top = lambda x: 690 + 255 * min(1, max(0, x) / 1050) ** .85 + (max(0, x - 1050) / 870) * 8
    sc = lambda x: 1.55 - .75 * min(1, max(0, x) / 1250)
    b = grass_strip(rng, -40, W + 40, lambda x: top(x) + 30, hmax=40)
    b += stone_wall(rng, -110, W + 60, top, sc)
    b += tangerine_branch(rng, -80, -60, 560, 250)
    return wrap_near(mode, b)


def near_wall_camellia(mode, seed):
    rng = random.Random(seed)
    top = lambda x: 760 + 190 * min(1, max(0, x) / 1000) ** .8 + (max(0, x - 1000) / 920) * 6
    sc = lambda x: 1.45 - .7 * min(1, max(0, x) / 1200)
    b = camellia_bush(rng, 40, 600, 390, nleaf=420, nflower=22)
    b += stone_wall(rng, -110, W + 60, top, sc)
    return wrap_near(mode, b)


def near_pine(mode, seed):
    rng = random.Random(seed)
    b = pine_branch(rng, -90, 40, 620, 150, clusters=7)
    x = 520
    while x < W + 80:
        rx = rng.uniform(50, 90)
        b += stone(rng, x, rng.uniform(1010, 1050), rx, rx * .55)
        x += rx * 1.3
    b += stone(rng, -60, 900, 300, 260, 'st1')
    b += stone(rng, 300, 1010, 240, 140, 'st3')
    return wrap_near(mode, b)


def near_cover(mode, seed):
    rng = random.Random(seed)
    b = grass_strip(rng, -40, W + 40, lambda x: 985 + 10 * math.sin(x / 220), hmax=40)
    b += camellia_bush(rng, -40, 770, 300, nleaf=300, nflower=16)
    b += tangerine_tree(rng, 1830, 1990, 610, 300, nleaf=320, norange=22)
    b += stone_wall(rng, -110, 760, lambda x: 800 + 200 * min(1, max(0, x) / 760) ** 1.1, lambda x: 1.35 - .5 * min(1, max(0, x) / 760))
    b += stone_wall(rng, 1160, W + 70, lambda x: 1000 - 210 * min(1, max(0, x - 1160) / 760) ** 1.1, lambda x: .85 + .5 * min(1, max(0, x - 1160) / 760))
    return wrap_near(mode, b)


def near_finale(mode, seed):
    rng = random.Random(seed)
    b = grass_strip(rng, -40, W + 40, lambda x: 995 + 8 * math.sin(x / 180), hmax=36)
    b += camellia_bush(rng, -70, 840, 300, nleaf=300, nflower=16)
    b += camellia_bush(rng, 1990, 820, 320, nleaf=320, nflower=18)
    b += stone_wall(rng, -110, 620, lambda x: 880 + 130 * min(1, max(0, x) / 620), lambda x: 1.25 - .45 * min(1, max(0, x) / 620))
    b += stone_wall(rng, 1300, W + 70, lambda x: 1010 - 140 * min(1, max(0, x - 1300) / 620), lambda x: .8 + .45 * min(1, max(0, x - 1300) / 620))
    return wrap_near(mode, b)


def near_desk(mode, seed, variant='a'):
    rng = random.Random(seed)
    o = []
    # 책상 윗면
    o.append(f'<path d="M-80,{H + 80} L-80,916 L{W + 80},900 L{W + 80},{H + 80}Z" fill="url(#wood)"/>')
    for k in range(16):
        y = 930 + k * 10 + rng.uniform(-3, 3)
        o.append(f'<path d="M-80,{f(y)} C500,{f(y + rng.uniform(-6, 6))} 1300,{f(y + rng.uniform(-6, 6))} {W + 80},{f(y - 8)}" stroke="#7a4e28" stroke-width="{rng.uniform(1, 2.4):.1f}" opacity=".18" fill="none"/>')
    o.append(f'<path d="M-80,916 L{W + 80},900" stroke="#f3cf9f" stroke-width="4"/>')
    # 물건 그림자(빛: 왼쪽 위 창문 → 그림자 오른쪽 아래)
    o.append(soft_shadow(330, 975, 200, 22, .32))
    o.append(soft_shadow(760, 1000, 70, 16, .3))
    o.append(soft_shadow(780, 1000, 230, 26, .12))
    if variant == 'a':
        # 화분(왼쪽 밖에서 들어옴)
        o.append(soft_shadow(120, 965, 130, 20, .3))
        for (x, y, L, a, g) in [(60, 800, 230, -100, 'lf1'), (40, 810, 200, -135, 'lf2'), (90, 805, 210, -70, 'lf1'), (20, 820, 180, -160, 'lf3'),
                                (110, 815, 170, -40, 'lf2'), (70, 790, 150, -115, 'lf2'), (0, 800, 160, -95, 'lf3')]:
            o.append(leaf(x, y, L, a, g))
        o.append('<path d="M-20,800 L190,800 L168,955 L2,955Z" fill="#c8693f"/><path d="M-26,790 L196,790 L196,818 L-26,818Z" fill="#da7c50"/><path d="M110,818 L190,818 L168,955 L120,955Z" fill="#000" opacity=".15"/>')
    else:
        # 지구본(과학 교사의 책상)
        o.append(soft_shadow(150, 965, 120, 18, .3))
        o.append('<path d="M70,958 L230,958 L210,935 L90,935Z" fill="#5a4636"/><path d="M146,935 L154,935 L154,880 L146,880Z" fill="#5a4636"/>')
        o.append('<path d="M40,760 A120,120 0 1 0 270,780" stroke="#8b6a3e" stroke-width="10" fill="none"/>')
        o.append('<radialGradient id="glb" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#8fd0f0"/><stop offset=".6" stop-color="#3b8fc9"/><stop offset="1" stop-color="#1f5d8f"/></radialGradient>')
        o.append('<circle cx="150" cy="760" r="112" fill="url(#glb)"/>')
        for (d, c) in [("M90,700 C120,680 160,690 170,720 C175,750 140,760 120,790 C100,810 80,780 85,750Z", "#6fae5a"),
                       ("M180,760 C200,740 235,750 240,780 C238,810 210,830 190,815 C175,800 170,780 180,760Z", "#7cb862"),
                       ("M130,820 C150,815 170,830 160,850 C145,858 128,845 130,820Z", "#6fae5a")]:
            o.append(f'<path d="{d}" fill="{c}"/>')
        o.append('<ellipse cx="150" cy="760" rx="112" ry="30" stroke="#ffffff" stroke-opacity=".35" stroke-width="2" fill="none"/>')
        o.append('<ellipse cx="150" cy="760" rx="44" ry="112" stroke="#ffffff" stroke-opacity=".3" stroke-width="2" fill="none"/>')
        o.append('<circle cx="112" cy="720" r="30" fill="#ffffff" opacity=".18"/>')
    # 책 더미
    by = 962
    for (w, h, c, dx) in [(250, 40, '#1d3557', 0), (230, 36, '#2a9d8f', 12), (210, 34, '#e9c46a', -6)]:
        o.append(f'<rect x="{230 + dx}" y="{by - h}" width="{w}" height="{h}" rx="4" fill="{c}"/>')
        o.append(f'<rect x="{230 + dx}" y="{by - h + 4}" width="{w}" height="5" fill="#ffffff" opacity=".25"/>')
        o.append(f'<rect x="{230 + dx + w - 14}" y="{by - h}" width="14" height="{h}" fill="#f4efe6"/>')
        by -= h
    # 스탠드(조명)
    o.append('<ellipse cx="470" cy="955" rx="70" ry="16" fill="#2b2f36"/><path d="M466,950 L476,950 L560,700 L550,696Z" fill="#3a3f48"/>'
             '<path d="M555,698 L566,703 L660,640 L652,632Z" fill="#3a3f48"/><circle cx="558" cy="700" r="12" fill="#2b2f36"/>'
             '<path d="M630,600 L720,640 L690,700 L590,660Z" fill="#2f6f8f"/><path d="M590,660 L690,700 L686,712 L584,670Z" fill="#1d4a60"/>')
    # 머그컵
    o.append('<path d="M705,905 L795,905 L790,990 C789,998 711,998 710,990Z" fill="#f6f1e7"/><path d="M752,905 L795,905 L790,990 C789,996 760,998 752,998Z" fill="#000" opacity=".1"/>'
             '<ellipse cx="750" cy="905" rx="45" ry="11" fill="#e9e1d1"/><ellipse cx="750" cy="907" rx="38" ry="8" fill="#7a4a28"/>'
             '<path d="M795,925 C830,925 830,968 792,968" stroke="#f6f1e7" stroke-width="11" fill="none"/>'
             '<rect x="718" y="935" width="62" height="12" rx="6" fill="#e2725b" opacity=".85"/>')
    # 플래너 종이(책상 위에 눕힘)
    o.append('<path d="M840,930 L1180,922 L1215,1045 L815,1058Z" fill="#fdfcf8"/><path d="M840,930 L1180,922 L1184,940 L838,948Z" fill="#1e2c4f"/>')
    for k in range(5):
        t = (k + 1) / 6
        yl, yr = 948 + t * 108, 940 + t * 104
        o.append(f'<path d="M{f(838 - 22 * t)},{f(yl)} L{f(1184 + 30 * t)},{f(yr)}" stroke="#c9d1dd" stroke-width="2"/>')
    for k in range(4):
        t = (k + .6) / 5
        o.append(f'<ellipse cx="{f(1140 + 40 * t)}" cy="{f(955 + t * 90)}" rx="11" ry="7" stroke="#e0533d" stroke-width="3" fill="none"/>')
    o.append('<path d="M900,1030 L1090,962 L1098,970 L910,1040Z" fill="#f2c230"/><path d="M1090,962 L1110,960 L1098,970Z" fill="#e8b98a"/><path d="M900,1030 L886,1040 L910,1040Z" fill="#e48aa0"/>')
    body = ''.join(o)
    if mode == 'day':
        return body
    lit = ('<radialGradient id="dlm"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
           f'<mask id="dmask"><rect width="{W}" height="{H}" fill="#000"/><ellipse cx="780" cy="960" rx="640" ry="330" fill="url(#dlm)"/></mask>'
           '<filter id="warm2" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="1.0 0.06 0 0 0.02  0.02 0.82 0.02 0 0  0 0.02 0.5 0 0  0 0 0 1 0"/></filter>')
    glow = ('<path d="M600,668 L700,708 L980,1000 L520,1000Z" fill="#ffe2a0" opacity=".10" filter="url(#b18)"/>'
            '<path d="M592,664 L688,704 L684,712 L586,672Z" fill="#fff3cf"/>'
            '<ellipse cx="640" cy="690" rx="70" ry="30" fill="#ffd98a" opacity=".55" filter="url(#b8)"/>')
    return f'<g filter="url(#night)">{body}</g>{lit}<g mask="url(#dmask)" filter="url(#warm2)">{body}</g>{glow}'


# ================================================================ 슬라이드 구성
# align: 본문 위치. 'left'면 기본 구도를 좌우 반전(전경이 오른쪽으로).
SLIDES = [
    dict(n=1, align='center', scene=lambda m: scene_village(m, 11, hero=True), near=lambda m: near_cover(m, 12), mirror=False),
    dict(n=2, align='left', scene=lambda m: scene_oreum(m, 21), near=lambda m: near_tangerine(m, 22), mirror=True),
    dict(n=3, align='right', scene=lambda m: scene_study(m, 31, 'sea'), near=lambda m: near_desk(m, 32, 'a'), mirror=False),
    dict(n=4, align='left', scene=lambda m: scene_coast(m, 41), near=lambda m: near_rocks(m, 42), mirror=True),
    dict(n=5, align='right', scene=lambda m: scene_orchard(m, 51), near=lambda m: near_wall_tangerine(m, 52), mirror=False),
    dict(n=6, align='left', scene=lambda m: scene_village(m, 61), near=lambda m: near_wall_camellia(m, 62), mirror=True),
    dict(n=7, align='right', scene=lambda m: scene_oreum(m, 71, hx=1400), near=lambda m: near_rocks(m, 72, n_eul=34), mirror=False),
    dict(n=8, align='left', scene=lambda m: scene_study(m, 81, 'orchard'), near=lambda m: near_desk(m, 82, 'b'), mirror=True),
    dict(n=9, align='right', scene=lambda m: scene_coast(m, 91, lighthouse=True), near=lambda m: near_pine(m, 92), mirror=False),
    dict(n=10, align='center', scene=lambda m: scene_oreum(m, 101, hx=960), near=lambda m: near_finale(m, 102), mirror=False),
]

if __name__ == '__main__':
    import sys
    only = set(int(a) for a in sys.argv[1:])
    jobs = []
    for sd in SLIDES:
        if only and sd['n'] not in only:
            continue
        for mode in ('day', 'night'):
            for kind in ('scene', 'near'):
                body = sd[kind](mode)
                if sd['mirror']:
                    body = mirror(body)
                name = f"s{sd['n']:02d}-{kind}-{mode}"
                with open(os.path.join(OUT, name + '.svg'), 'w') as fh:
                    fh.write(doc(body))
                jobs.append(dict(name=name, transparent=(kind == 'near')))
    with open(os.path.join(OUT, 'jobs.json'), 'w') as fh:
        json.dump(jobs, fh)
    print(len(jobs), 'svgs')
