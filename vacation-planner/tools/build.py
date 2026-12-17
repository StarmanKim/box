# -*- coding: utf-8 -*-
import base64, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import COVER, SLIDES
from gen_svg import SLIDES as LAYOUT

D = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'out.html')


def b64(path):
    with open(path, 'rb') as fh:
        return base64.b64encode(fh.read()).decode()


def img(n, kind, mode):
    return (f'<img class="{mode}" src="data:image/webp;base64,{b64(os.path.join(D, "webp", f"s{n:02d}-{kind}-{mode}.webp"))}" '
            f'alt="" decoding="async" draggable="false">')


E = lambda s: html.escape(s, quote=True)


def detail_html(d):
    o = ['<template class="detail">']
    o.append(f'<p class="sb-kicker">{E(d["kicker"])}</p><h3 class="sb-title">{E(d["title"])}</h3><p class="sb-summary">{E(d["summary"])}</p>')
    if d.get('kpis'):
        o.append('<div class="sb-kpis">')
        for v, label, note in d['kpis']:
            o.append(f'<div class="kpi"><div class="kpi-v">{E(v)}</div><div class="kpi-l">{E(label)}</div>'
                     + (f'<div class="kpi-n">{E(note)}</div>' if note else '') + '</div>')
        o.append('</div>')
    if d.get('bars'):
        b = d['bars']
        mx = max(v for _, v, _ in b['items'])
        o.append(f'<div class="sb-bars"><p class="sb-sub">{E(b["title"])}</p>')
        for label, v, disp in b['items']:
            o.append(f'<div class="bar"><div class="bar-top"><span>{E(label)}</span><b>{E(disp)}</b></div>'
                     f'<div class="bar-track"><i style="width:{v / mx * 100:.2f}%"></i></div></div>')
        o.append('<p class="sb-note">막대 길이는 실제 값에 비례합니다.</p></div>')
    if d.get('bullets'):
        o.append('<ul class="sb-list">' + ''.join(f'<li>{b}</li>' for b in d['bullets']) + '</ul>')
    o.append(f'<p class="sb-source">출처: {E(d["source"])}</p>')
    o.append('</template>')
    return ''.join(o)


import re
NB = ['몇 개', '몇 쪽', '몇 분', '8시 전 기상', '늘릴 것', '줄일 것', '일어난 날', '못 해도', '○ 표시해요', '개학 전에',
      '○를 그려요', '오늘의 한 줄', '세어 본 것이', '예) ']
WJ = '\u2060'


def glue(t):
    for k in NB:
        t = t.replace(k, k.replace(' ', '\u00a0'))
    t = t.replace(' · ', '\u00a0·\u00a0').replace(' × ', '\u00a0×\u00a0')
    t = re.sub(r'(?<=\S)·(?=\S)', '·' + WJ, t)          # 붙은 가운뎃점 뒤에서 끊기지 않게
    t = re.sub(r'’(?=[가-힣])', '’' + WJ, t)              # ‘…’처럼 → 닫는 따옴표 뒤에서 끊기지 않게
    return t


def copy_v(v, mode, t):
    t = {k: glue(x) for k, x in t.items()}
    return (f'<div class="copy-v copy-{mode}" data-v="{v}">'
            f'<div class="num" data-editable="true" data-field="num">{E(t["num"])}</div>'
            f'<h2 class="headline" data-editable="true" data-field="h2">{E(t["h2"])}</h2>'
            f'<p class="sub" data-editable="true" data-field="sub">{E(t["sub"])}</p></div>')


sections = []
# 표지
L = LAYOUT[0]
sections.append(
    f'<section class="slide is-cover" aria-label="1번 슬라이드: 표지" data-cover="true" data-align="center" data-mode="day" data-scrim="1" '
    f'data-cover-title="{E(COVER["title"])}" data-cover-sub="{E(COVER["sub"])}" '
    + ' '.join(f'data-cover-meta{i + 1}="{E(m)}"' for i, m in enumerate(COVER['meta'])) + '>'
    '<div class="layer-stack">'
    f'<div class="plane z-scene scene">{img(1, "scene", "day")}{img(1, "scene", "night")}</div>'
    '<div class="z-cover-title"><div class="cover-inner">'
    f'<h1 class="cover-wordmark" data-editable="true" data-field="cover-title">{E(COVER["title"])}</h1>'
    f'<p class="cover-sub" data-editable="true" data-field="cover-sub">{E(COVER["sub"])}</p>'
    '<div class="cover-meta">' + ''.join(f'<span class="pill" data-editable="true" data-field="cover-meta{i + 1}">{E(m)}</span>' for i, m in enumerate(COVER['meta'])) + '</div>'
    '</div></div>'
    f'<div class="plane z-near">{img(1, "near", "day")}{img(1, "near", "night")}</div>'
    '</div>'
    '<p class="cover-hint">화면을 누르면 낮↔밤 · → 키나 아래 점으로 넘겨요</p>'
    '</section>')

for i, s in enumerate(SLIDES):
    n = i + 2
    L = LAYOUT[n - 1]
    attrs = ' '.join(f'data-{v}-{k}="{E(glue(s[m][k]))}"' for v, m in (('base', 'day'), ('alt', 'night')) for k in ('num', 'h2', 'sub'))
    final = ' is-final' if n == len(SLIDES) + 1 else ''
    sections.append(
        f'<section class="slide{final}" aria-label="{n}번 슬라이드" data-align="{L["align"]}" data-mode="day" data-scrim="1" {attrs}>'
        '<div class="layer-stack">'
        f'<div class="plane z-scene scene">{img(n, "scene", "day")}{img(n, "scene", "night")}</div>'
        f'<div class="plane z-near">{img(n, "near", "day")}{img(n, "near", "night")}</div>'
        '</div>'
        '<div class="copy"><div class="copy-stack">'
        + copy_v('base', 'day', s['day']) + copy_v('alt', 'night', s['night']) +
        '</div><button type="button" class="detail-btn">세부 내용 보기 +</button></div>'
        + detail_html(s['detail']) +
        '</section>')

font_kr = b64(os.path.join(D, 'fonts', 'noto-kr.woff2'))
font_sg = b64(os.path.join(D, 'fonts', 'sg.woff2'))

tpl = open(os.path.join(D, 'template.html'), encoding='utf-8').read()
out = (tpl.replace('/*FONT_KR*/', font_kr).replace('/*FONT_SG*/', font_sg)
          .replace('<!--SLIDES-->', '\n'.join(sections)))
with open(OUT, 'w', encoding='utf-8') as fh:
    fh.write(out)
print(OUT, os.path.getsize(OUT) // 1024, 'KB')
