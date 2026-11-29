#!/usr/bin/env python3
"""Assemble the talk page (10 screens): inline-SVG scenes + style + script -> artifact fragment and standalone HTML."""
import math, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
OUT_FRAGMENT = os.path.join(ROOT, '线上版片段.html')
OUT_STANDALONE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'standalone.html')


def rd(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def T(x, y, s, c='', a='', st='', extra='', fs=None):
    an = {'e': ' text-anchor="end"', 'm': ' text-anchor="middle"', '': ''}[a]
    cl = f' class="{c}"' if c else ''
    if fs:
        st = (st + ';' if st else '') + f'font-size:{fs}px'
    stl = f' style="{st}"' if st else ''
    return f'<text x="{x:g}" y="{y:g}"{cl}{an}{stl}{extra}>{s}</text>'


def D(d):
    return f'--d:{d:.2f}s'


def check(cx, cy, r=15, d=0.0):
    k = r / 15.0
    return (f'<g transform="translate({cx:g} {cy:g})"><g class="ok a-pop" style="{D(d)}"><circle r="{r:g}"/>'
            f'<path d="M{-7*k:.1f} {0.5*k:.1f}l{4.8*k:.1f} {5*k:.1f}l{9.6*k:.1f} {-10.5*k:.1f}" style="stroke-width:{3*k:.1f}px"/></g></g>')


def tri(x, y, direction, size=9, cls='dot', d=None):
    """Small arrowhead with its tip at (x, y)."""
    s = size
    pts = {
        'r': f'{x},{y} {x-s*1.5},{y-s*.8} {x-s*1.5},{y+s*.8}',
        'l': f'{x},{y} {x+s*1.5},{y-s*.8} {x+s*1.5},{y+s*.8}',
        'u': f'{x},{y} {x-s*.8},{y+s*1.5} {x+s*.8},{y+s*1.5}',
        'd': f'{x},{y} {x-s*.8},{y-s*1.5} {x+s*.8},{y-s*1.5}',
    }[direction]
    st = f' style="{D(d)}"' if d is not None else ''
    return f'<polygon points="{pts}" class="{cls} a-fade"{st}/>'


def scene(sid, part, steps, head, sub, fig, src, notes, aria, extra=''):
    subh = f'<p class="sub">{sub}</p>' if sub else ''
    nh = ''.join(f'<p data-n="{n}">{t}</p>' for n, t in notes)
    return f'''<section class="scene" id="{sid}" data-part="{part}" data-steps="{steps}">
<header class="hd"><h2>{head}</h2>{subh}</header>
<figure class="fig"><svg viewBox="0 0 1440 600" role="img" aria-label="{aria}">{fig}</svg>{extra}<figcaption class="src">{src}</figcaption></figure>
<aside class="notes">{nh}</aside>
</section>'''


ZEROS = [14.1347, 21.0220, 25.0109, 30.4249, 32.9351, 37.5862, 40.9187, 43.3271, 48.0052, 49.7738]


# ---------------------------------------------------------------- mini figures (cover)
def mini_zeros(base=0.0):
    o = ['<svg viewBox="0 0 400 150" aria-hidden="true">',
         f'<path d="M4 96H396" class="ln a-draw" pathLength="1" style="--t:1s;{D(base)};stroke-width:3px"/>']
    for i, z in enumerate(ZEROS):
        x = 44 + (z - ZEROS[0]) / (ZEROS[-1] - ZEROS[0]) * 316
        o.append(f'<circle cx="{x:.1f}" cy="96" r="8.5" class="dot a-drop" style="{D(base + .55 + i * .07)}"/>')
    o.append('</svg>')
    return ''.join(o)


def mini_bars(base=0.0):
    o = ['<svg viewBox="0 0 400 150" aria-hidden="true">']
    for i, (v, c) in enumerate([(65, 'intl'), (62, 'intl'), (62, 'intl'), (47, 'cn'), (43, 'cn')]):
        w = v / 65 * 380
        y = 22 + i * 25
        o.append(f'<g class="{c}"><path d="M4 {y}h{w-5:.0f}q5 0 5 5v3q0 5 -5 5h-{w-5:.0f}z" class="fc a-gx" style="--t:.9s;{D(base + .2 + i * .09)}"/></g>')
    o.append('</svg>')
    return ''.join(o)


def mini_loop(uid, base=0.0):
    return (f'<svg viewBox="0 0 400 150" aria-hidden="true">'
            f'<circle cx="18" cy="86" r="11" class="dot a-pop" style="{D(base + .1)}"/>'
            f'<path d="M29 86H214" class="ln a-draw" pathLength="1" style="--t:.7s;{D(base + .25)};stroke-width:3px"/>'
            f'<path id="{uid}" d="M214 86a52 52 0 1 1 104 0a52 52 0 1 1 -104 0" class="ln a-draw" pathLength="1" style="--t:1.1s;{D(base + .8)};stroke-width:3px"/>'
            f'<circle r="8.5" class="dot run" data-run="#{uid}" data-dur="2600" data-wait="{int((base + 1.9) * 1000)}"/>'
            f'</svg>')


# ---------------------------------------------------------------- 0 cover
def s0():
    return f'''<section class="scene cover" id="s0" data-part="0" data-steps="0">
<h1 class="cv-title" data-s="0"><span class="a-rise">AI 最新前沿进展</span></h1>
<p class="cv-date a-fade" data-s="0" style="{D(.35)}">近两周：2026 年 11 月 15 日至 29 日</p>
<ol class="cv-toc">
<li data-s="0"><i class="rule a-gx" style="--t:1s;{D(.5)}"></i>{mini_zeros(.9)}<h3 class="a-fade" style="{D(.9)}">能力</h3><p class="a-fade" style="{D(1.0)}">AI 证明了黎曼猜想</p></li>
<li data-s="0"><i class="rule a-gx" style="--t:1s;{D(.65)}"></i>{mini_bars(1.1)}<h3 class="a-fade" style="{D(1.1)}">模型</h3><p class="a-fade" style="{D(1.2)}">这两周的新模型，放在一起比</p></li>
<li data-s="0"><i class="rule a-gx" style="--t:1s;{D(.8)}"></i>{mini_loop('mloop0', 1.3)}<h3 class="a-fade" style="{D(1.3)}">应用</h3><p class="a-fade" style="{D(1.4)}">Personal Agent：产品、架构、走向</p></li>
</ol>
<p class="cv-hint"><kbd>→</kbd>或<kbd>空格</kbd>下一步<kbd>←</kbd>上一步<kbd>↓</kbd>跳到下一屏<kbd>N</kbd>讲稿<kbd>F</kbd>全屏</p>
<aside class="notes"><p data-n="0">这次汇报的主题，是最新的 AI 前沿进展，分三个部分：能力上的一个突破，这两周新发布的模型和对比，还有应用上最热的方向，Personal Agent。</p></aside>
</section>'''


# ---------------------------------------------------------------- 1 Riemann hypothesis, proof and verification
def s1():
    Y = lambda im: 548 - im * 9.9
    g = ['<g data-s="0">']
    g.append('<rect x="60" y="16" width="240" height="532" class="wash a-fade"/>')
    g.append('<path d="M30 548H330" class="ax a-draw" pathLength="1" style="--t:.8s"/>')
    for x, l in ((60, '0'), (180, '1/2'), (300, '1')):
        g.append(f'<path d="M{x} 548v8" class="ax a-fade" style="{D(.5)}"/>' + T(x, 580, l, 't3 a-fade', 'm', D(.5)))
    g.append(T(342, 580, '实部', 't3 a-fade', '', D(.5)))
    g.append(f'<path d="M180 548V16" class="ln dash a-fade" style="{D(.4)}"/>')
    for i, z in enumerate(ZEROS):
        g.append(f'<circle cx="180" cy="{Y(z):.1f}" r="8" class="dot a-pop" style="{D(.8 + i * .12)}"/>')
    g.append(T(200, Y(ZEROS[2]) + 7, '零点', 't3 a-fade', '', D(1.2)))
    g.append(T(200, 46, '实部 = 1/2', 't3 a-fade', '', D(.6)))
    g.append(T(400, 44, '猜想：这些点，全都在同一条线上', 'tl a-fade', '', D(.3)))
    g.append(T(400, 80, '点是 ζ 函数的零点，有无穷多个。算过的都在线上，但一直没人能证明“全部”。', 't2 a-fade', '', D(.5)))
    # 1859 -> 2026
    g.append(f'<text x="400" y="172" class="t2 a-fade" style="{D(.9)}"><tspan class="tn">1859</tspan><tspan dx="8">年提出</tspan></text>')
    g.append(f'<text x="1420" y="172" class="t2 a-fade" text-anchor="end" style="{D(2.7)}"><tspan class="tn">2026</tspan><tspan dx="8">年 11 月 20 日证明</tspan></text>')
    g.append(f'<path d="M400 204H1420" class="ln a-draw" pathLength="1" style="--t:1.8s;{D(1.0)};stroke-width:3px"/>')
    g.append(f'<circle cx="400" cy="204" r="8" class="dot a-pop" style="{D(.9)}"/>')
    g.append(f'<circle cx="1420" cy="204" r="10" class="dot a-pop" style="{D(2.7)}"/>')
    g.append(f'<text x="905" y="180" class="t2 a-fade" text-anchor="middle" style="{D(1.0)}"><tspan class="tn big" data-count="167" data-dur="1800" data-delay="1000">167</tspan>'
             '<tspan dx="10" style="font-size:28px;fill:var(--ink);font-weight:600">年</tspan></text>')
    g.append(T(905, 246, '一直是数学界的头号难题', 't2 a-fade', 'm', D(1.4)))
    # the dashed line becomes a proven one
    g.append(f'<path d="M180 548V6" class="ln a-draw" pathLength="1" style="--t:1.1s;{D(2.8)};stroke-width:4.5px"/>')
    g.append(tri(180, -8, 'u', 9, 'dot', 3.7))
    g.append('</g>')
    # step 1: the quote, and the race it describes
    g.append('<g data-s="1">')
    g.append(T(400, 328, '“快到终点的时候，Claude 远远跑在了我前面。”', 'q a-fade'))
    g.append(T(400, 368, 'Levent Alpöge，证明的作者，Anthropic 的数学家', 't2 a-fade', '', D(.3)))
    g.append(f'<g class="a-fade" style="{D(.6)}"><circle cx="1000" cy="361" r="8" class="ring"/>' + T(1016, 368, 'Alpöge', 't3')
             + '<circle cx="1112" cy="361" r="8" class="dot"/>' + T(1128, 368, 'Claude', 't3') + '</g>')
    g.append(f'<path d="M400 416H1330" class="hair a-draw" pathLength="1" style="--t:.9s;{D(.5)};stroke-width:2px"/>')
    g.append(f'<path d="M1330 394V438" class="ln a-fade" style="{D(1.2)}"/>' + T(1346, 423, '终点', 't3 a-fade', '', D(1.2)))
    g.append('<path id="raceA" d="M400 416H1040" class="trk"/><path id="raceC" d="M400 416H1330" class="trk"/>')
    g.append('<circle r="9" class="ring run" data-run="#raceA" data-cycle="5600" data-dur="3300" data-hold="2000" data-wait="1300"/>')
    g.append('<circle r="9" class="dot run" data-run="#raceC" data-cycle="5600" data-dur="3300" data-hold="2000" data-wait="1300" data-ease="in"/>')
    g.append('</g>')
    # step 2: 17 million lines, checked by programs
    g.append('<g data-s="2">')
    g.append('<path d="M400 470H1440" class="hair a-fade"/>')
    g.append('<text x="400" y="552" class="t2 a-fade"><tspan class="tn" style="font-size:76px" data-count="1700" data-dur="1400">1700</tspan>'
             '<tspan dx="10" style="font-size:28px;fill:var(--ink);font-weight:600">万行</tspan></text>')
    g.append(T(400, 588, '证明用 Lean 写成，没有人读得完', 't3 a-fade', '', D(.3)))
    g.append(f'<path id="vf" d="M676 532H744" class="ln2 a-draw" pathLength="1" style="--t:.4s;{D(.5)}"/>' + tri(754, 532, 'r', 7, 'dot', .8))
    g.append('<circle r="4" class="dot run" data-run="#vf" data-cycle="900" data-dur="700" data-wait="1000"/>')
    g.append(T(768, 496, '多个互相独立的检查程序', 't3 a-fade', '', D(.6)))
    for i in range(3):
        x = 768 + i * 112
        dash = ' stroke-dasharray="6 6"' if i == 2 else ''
        g.append(f'<rect x="{x}" y="508" width="100" height="50" rx="9" class="box a-fade"{dash} style="{D(.7 + i * .12)};stroke-width:2px"/>')
        g.append(check(x + 26, 533, 12, 1.2 + i * .35))
        g.append(T(x + 46, 540, '通过', 't3 tk a-fade', '', D(1.25 + i * .35)))
    g.append(f'<path d="M1100 533H1126" class="ln2 a-draw" pathLength="1" style="--t:.3s;{D(2.2)}"/>' + tri(1136, 533, 'r', 7, 'dot', 2.4))
    g.append(check(1166, 533, 22, 2.5))
    g.append(T(1198, 528, '检查通过', 'tl a-fade', '', D(2.6)))
    g.append(T(1198, 556, '11 月 21 日，Lean 官方团队', 't3 a-fade', '', D(2.8)))
    g.append(T(1198, 580, '与 Mathlib 联合声明确认', 't3 a-fade', '', D(2.8)))
    g.append('</g>')
    return scene('s1', 1, 2, '黎曼猜想被证明了',
                 '11 月 20 日，Anthropic 的数学家 Levent Alpöge 和 Claude 一起完成了证明。',
                 ''.join(g),
                 '来源：Alpöge 的说明（2026-11-20）；Lean 官方团队与 Mathlib 的联合声明（2026-11-21）。左图画的是 ζ 函数前 10 个非平凡零点的位置。',
                 [(0, '11 月 20 日，黎曼猜想被证明了。这个问题是 1859 年提出的，160 多年来一直是数学界的头号难题。'),
                  (1, '证明是 Anthropic 的数学家 Alpöge 和 Claude 一起完成的。他自己写了一句话：快到终点的时候，Claude 远远跑在了我前面。'),
                  (2, '这份证明有 1700 万行，没有人读得完，是用计算机可以逐步检查的语言写的。第二天，这门语言的官方团队用好几个互相独立的检查程序，确认它是对的。')],
                 '黎曼猜想：ζ 函数的零点全都落在实部等于二分之一的直线上。1859 年提出，2026 年 11 月 20 日被证明，相隔 167 年。证明有 1700 万行，由多个互相独立的检查程序检查通过。')


# ---------------------------------------------------------------- 2 staircase
def s2():
    def squares(x, y, n):
        return ''.join(f'<rect x="{x + i * 32}" y="{y}" width="24" height="24" rx="4" class="{"dot" if i < n else "ring"}" style="stroke-width:2px"/>' for i in range(6))

    g = ['<g data-s="0">']
    g.append('<path d="M14 580V44" class="ax a-draw" pathLength="1" style="--t:.9s"/>' + tri(14, 30, 'u', 7, 'dot3', .8))
    g.append(T(30, 50, '题目的难度（示意）', 't3 a-fade', '', D(.6)))
    g.append('<path d="M14 580H1440" class="ax a-draw" pathLength="1" style="--t:1s"/>')
    g.append(f'<rect x="40" y="500" width="400" height="80" class="wash a-gy" style="{D(.3)}"/>')
    g.append(f'<path d="M40 500H440" class="ln a-draw" pathLength="1" style="--t:.8s;{D(.5)};stroke-width:3px"/>')
    g.append(T(60, 392, '2024 年 7 月', 't2 a-fade', '', D(.7)))
    g.append(T(60, 432, '国际奥数题：银牌水平', 'tl a-fade', '', D(.8)))
    g.append(f'<g class="a-fade" style="{D(.95)}">' + squares(60, 450, 4) + T(262, 470, '6 题做对 4 题', 't2') + '</g>')
    g.append(f'<rect x="440" y="390" width="400" height="190" class="wash a-gy" style="{D(1.5)}"/>')
    g.append(f'<path d="M440 500V390H840" class="ln a-draw" pathLength="1" style="--t:.9s;{D(1.7)};stroke-width:3px"/>')
    g.append(T(460, 282, '2025 年 7 月', 't2 a-fade', '', D(2.0)))
    g.append(T(460, 322, '国际奥数题：金牌水平', 'tl a-fade', '', D(2.1)))
    g.append(f'<g class="a-fade" style="{D(2.25)}">' + squares(460, 340, 5) + T(662, 360, '6 题做对 5 题', 't2') + '</g>')
    g.append('</g>')
    g.append('<g data-s="1">')
    g.append('<rect x="840" y="170" width="600" height="410" class="wash a-gy" style="--t:1.2s"/>')
    g.append(f'<path d="M840 390V170H1440" class="ln a-draw" pathLength="1" style="--t:1.3s;{D(.2)};stroke-width:3px"/>')
    g.append(T(860, 60, '2026 年 11 月', 't2 a-fade', '', D(.8)))
    g.append(T(860, 116, '证明黎曼猜想', 'tn a-fade', '', D(.9), '', 52))
    g.append(T(860, 152, '167 年没人解决的问题', 't2 a-fade', '', D(1.05)))
    g.append('<path id="stair" d="M40 500H440V390H840V170H1440" class="trk"/>')
    g.append('<circle r="10" class="dot run" data-run="#stair" data-cycle="5600" data-dur="3800" data-hold="1300" data-wait="1700" data-ease="io"/>')
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append(T(880, 288, '随后一周', 't2 a-fade'))
    g.append(T(880, 330, 'OpenAI 两天里又放出 10 篇', 'tl a-fade', '', D(.1)))
    g.append(T(880, 368, 'AI 做出的数学证明', 'tl a-fade', '', D(.15)))
    for i in range(10):
        x = 880 + i * 46
        g.append(f'<g class="a-pop" style="{D(.35 + i * .08)}"><rect x="{x}" y="394" width="32" height="42" rx="4" class="box" style="stroke-width:2px"/>'
                 f'<path d="M{x + 8} 407h16M{x + 8} 415h16M{x + 8} 423h10" class="ax"/></g>')
    g.append(T(880, 468, '11 月 23 日、24 日，预印本', 't3 a-fade', '', D(1.2)))
    g.append('</g>')
    return scene('s2', 1, 2, '两年：从奥数题，到黎曼猜想', '',
                 ''.join(g),
                 '示意图：台阶的高度不代表具体数值。来源：Google DeepMind（2024-07-25、2025-07-21）；OpenAI 公开的预印本仓库。',
                 [(0, '放在时间线上看：2024 年，AI 做国际奥数题是银牌水平；2025 年是金牌；'),
                  (1, '2026 年，它解决了人类 160 多年没解决的问题。'),
                  (2, '随后一周，OpenAI 两天里又放出了十篇 AI 做出来的数学证明。')],
                 '三级台阶：2024 年国际奥数题银牌水平，6 题做对 4 题；2025 年金牌水平，6 题做对 5 题；2026 年证明黎曼猜想。随后一周 OpenAI 放出 10 篇数学证明。')


# ---------------------------------------------------------------- 3 model timeline + Google's Gemini 4
TOP10 = [('Claude', 'Fable 5.2', 65, None), ('GPT-6.2', 'Astra', 62, None), ('Ne', 'Neon', 62, (10, '11 月 18 日')),
         ('C', 'Carbon', 60, (6, '10 月 28 日')), ('Claude', 'Opus 5.5', 59, None), ('GPT-6.2', 'Sol', 57, None),
         ('Claude', 'Sonnet 5.5', 55, None), ('H', 'Hydrogen', 54, (1, '11 月 12 日')), ('GPT-6.1', 'Terra', 51, None),
         ('Ar', 'Argon', 51, (18, '9 月 30 日'))]


def s3():
    X0, X1, D0, D1, AX = 40, 1400, 15, 24, 190
    px = lambda d: X0 + (d - D0) * (X1 - X0) / (D1 - D0)
    top = {'A': 92, 'B': 6}
    items = [
        (17, 'intl', 'B', 'GPT-6.2 Astra、Sol', 'OpenAI，11 月 17 日', '旗舰 Astra，中档 Sol', False, 'r'),
        (18, 'intl', 'A', 'Gemini 4 Neon', 'Google，11 月 18 日', '', False, 'r'),
        (20, 'intl', 'A', 'Inkling 2 Mini', 'Thinking Machines，11 月 20 日', '开源小模型，笔记本电脑可跑', True, 'r'),
        (16, 'cn', 'A', 'Qwen4-Max', '阿里，11 月 16 日', '只提供 API', False, 'r'),
        (18, 'cn', 'A', 'Hy4', '腾讯，11 月 18 日开放权重', '', True, 'r'),
        (23, 'cn', 'A', 'GLM-5.4', '智谱，11 月 23 日', '用了环形 Transformer，计划开源', False, 'l'),
    ]
    g = ['<g data-s="0">']
    g.append(f'<path d="M{X0} {AX}H{X1}" class="ln a-draw" pathLength="1" style="--t:1.6s;stroke-width:3px"/>')
    for d in range(D0, D1 + 1):
        dl = (px(d) - X0) / (X1 - X0) * 1.6
        g.append(f'<path d="M{px(d):.1f} {AX - 6}v12" class="ax a-fade" style="{D(dl)}"/>')
    g.append(T(X0, AX + 32, '11 月 15 日', 't3 a-fade', '', D(.1)))
    g.append(T(X1, AX + 32, '24 日', 't3 a-fade', 'e', D(1.6)))
    for day, side, tier, name, l2, l3, opn, lab in items:
        x = px(day)
        dl = .25 + (x - X0) / (X1 - X0) * 1.6
        if side == 'intl':
            ty = top[tier]
            stem = f'M{x:.1f} {AX - 10}V{ty + 4}'
        else:
            ty = 212
            stem = f'M{x:.1f} {AX + 10}V{ty + 82}'
        tx, anc = (x + 14, '') if lab == 'r' else (x - 14, 'e')
        g.append(f'<g class="{side}">')
        g.append(f'<path d="{stem}" class="sc a-draw" pathLength="1" style="--t:.6s;{D(dl)};stroke-width:2px"/>')
        g.append(f'<g transform="translate({x:.1f} {AX})"><circle r="9" class="{"oc" if opn else "fc"} a-pop" style="{D(dl)}"/></g>')
        g.append(T(tx, ty + 26, name, 'tb a-fade', anc, D(dl + .3), '', 26))
        g.append(T(tx, ty + 54, l2, 't2 a-fade', anc, D(dl + .35)))
        if l3:
            g.append(T(tx, ty + 79, l3, 't3 a-fade', anc, D(dl + .4)))
        g.append('</g>')
    lx = 1150
    g.append(f'<g class="a-fade" style="{D(.4)}">'
             f'<g class="intl"><circle cx="{lx}" cy="18" r="8" class="fc"/></g>' + T(lx + 18, 25, '国外', 't2')
             + f'<g class="cn"><circle cx="{lx + 100}" cy="18" r="8" class="fc"/></g>' + T(lx + 118, 25, '国内', 't2')
             + f'<circle cx="{lx}" cy="52" r="8" class="dot3"/>' + T(lx + 18, 59, '闭源', 't2')
             + f'<circle cx="{lx + 100}" cy="52" r="6.5" fill="none" stroke="var(--ink-3)" stroke-width="3"/>' + T(lx + 118, 59, '开放权重、开源', 't2')
             + '</g>')
    g.append('</g>')
    # step 1: Google's four Gemini 4 models inside the leaderboard's top ten
    W, GAP, CY0, CH = 130, 15.5, 392, 112
    g.append('<g data-s="1">')
    g.append('<path d="M0 334H1440" class="hair a-fade"/>')
    g.append(T(0, 372, 'Google 这一代：七周四款，全部进了榜单前十；Carbon 发布时排过第一', 'tl a-fade', '', D(.1)))
    g.append(T(1440, 372, '榜单前十，11 月 29 日', 't3 a-fade', 'e', D(.2)))
    for i, (a, b, score, el) in enumerate(TOP10):
        x = i * (W + GAP)
        dl = .3 + i * .07
        if el:
            num, date = el
            g.append(f'<g class="a-pop" style="{D(dl + .5)}"><rect x="{x:.1f}" y="{CY0}" width="{W}" height="{CH}" rx="10" class="el"/>'
                     + T(x + 12, CY0 + 26, str(num), 'wt tb', '', '', '', 17)
                     + T(x + W - 12, CY0 + 26, b, 'wt tb', 'e', '', '', 17)
                     + T(x + 12, CY0 + 92, a, 'wt tb', '', '', '', 54)
                     + T(x + W - 12, CY0 + 96, str(score), 'wt tb', 'e', '', '', 30) + '</g>')
            g.append(T(x + W / 2, CY0 + CH + 56, date, 't3 tk a-fade', 'm', D(dl + .8)))
        else:
            g.append(f'<g class="a-fade" style="{D(dl)}"><rect x="{x:.1f}" y="{CY0}" width="{W}" height="{CH}" rx="10" class="cell"/>'
                     + T(x + 12, CY0 + 30, a, 't3')
                     + T(x + 12, CY0 + 54, b, 't3 tk tb')
                     + T(x + W - 12, CY0 + 96, str(score), 'tb', 'e', '', '', 30) + '</g>')
        g.append(T(x + W / 2, CY0 + CH + 28, f'第 {i + 1}', 't4 a-fade', 'm', D(dl)))
    g.append(T(0, 592, '顺带一提：这一代用化学元素命名。Google 的智能体开发平台 Antigravity，每天的 token 用量六周涨了 82%。', 't3 a-fade', '', D(1.6)))
    g.append('</g>')
    return scene('s3', 2, 1, '这两周发布的新模型',
                 '11 月 16 日到 23 日，八天里有七款模型发布或开放权重。',
                 ''.join(g),
                 '来源：各家官方发布页；榜单和 Gemini 4 的日期来自 Artificial Analysis（2026-11-29）。“发布时排第一”是 Google 的官方说法；Antigravity 的数字经 Latent Space 转述。',
                 [(0, '第二部分是模型。这两周新模型发布得很密：阿里的 Qwen4-Max，OpenAI 的 GPT-6.2，Google 的 Gemini 4 Neon，腾讯开放了 Hy4 的权重，还有 Thinking Machines 的开源小模型和智谱的 GLM-5.4。'),
                  (1, '这里面进步最明显的是 Google。它这一代叫 Gemini 4，从 9 月底到现在，七周发了四款，全部排进了第三方榜单的前十：10 月底的 Carbon 发布时排过第一，上周的 Neon 现在并列第二。顺带一提，这一代是用化学元素命名的；Google 的智能体开发平台 Antigravity，用量六周涨了八成。')],
                 '上：11 月 15 日到 24 日的发布时间轴，国外在上、国内在下。下：榜单前十，Google 的 Gemini 4 Neon、Carbon、Hydrogen、Argon 分列第 3、4、8、10 名。')


# ---------------------------------------------------------------- 4 comparison chart with expandable vendor line-ups
VENDORS = [
    ('anthropic', 'Anthropic', ('Claude Fable 5.2', 'Anthropic，11-09 发布，作参照', 'intl', 65, 26.54, 40.6, '闭源', 'r-top'),
     [('Claude Opus 5.5', '9-22', 59, 10.04, 24.7), ('Claude Sonnet 5.5', '9-28', 55, 10.02, 30.9), ('Claude Haiku 5.5', '10-07', 37, 0.41, 15.2)]),
    ('openai', 'OpenAI', ('GPT-6.2 Astra', 'OpenAI，11-17', 'intl', 62, 4.00, 17.0, '闭源', 'r-top'),
     [('GPT-6.1 Terra', '10-26', 51, 0.96, 15.7), ('GPT-6 Luna', '9-22', 28, 0.15, 9.3)]),
    ('google', 'Google', ('Gemini 4 Neon', 'Google，11-18', 'intl', 62, 6.44, 25.1, '闭源', 'r-top'),
     [('Gemini 4 Carbon', '10-28', 60, 7.76, 37.6), ('Gemini 4 Hydrogen', '11-12', 54, 3.16, 14.5), ('Gemini 4 Argon', '9-30', 51, 7.06, 25.2)]),
    ('sol', 'OpenAI', ('GPT-6.2 Sol', 'OpenAI，11-17，中档型号', 'intl', 57, 1.01, 10.8, '闭源', 'r-sol'), []),
    ('kimi', '月之暗面', ('Kimi K3.1 Pro', '月之暗面，10-23 发布，作参照', 'cn', 47, 3.68, 33.3, '开放权重', 'r-cn'), []),
    ('ali', '阿里', ('Qwen4-Max', '阿里，11-16', 'cn', 43, 3.27, 17.5, '闭源，只提供 API', 'r-cn'),
     [('Qwen3.8-Flash-Next', '8-26', 28, 0.57, 29.1), ('Qwen3.8 27B', '8-14', 20, 3.53, 28.8)]),
    ('tencent', '腾讯', ('Hy4', '腾讯，11-18 开放权重', 'cn', 35, 1.03, 13.1, '开放权重', 'r-cn'), []),
    ('tm', 'Thinking Machines', ('Inkling 2 Mini', 'Thinking Machines，11-20，开源小模型', 'intl', 20, 0.59, 15.6, '开源（Apache-2.0）', 'r-oth'),
     [('Inkling 2 Small', '11-05', 31, 1.18, 24.2), ('Inkling', '7-15', 13, 1.35, 8.8)]),
]
ROW_H, XROW_H, ROW_TOP = 66, 40, 50


def bar(x, yc, w, h=20):
    w = max(w, 6)
    return f'M{x} {yc - h / 2:g}h{w - 4:.1f}q4 0 4 4v{h - 8}q0 4 -4 4h-{w - 4:.1f}z'


def s4():
    SX, SK, CX, CK = 380, 6.4, 990, 12.4
    g = ['<g class="chart">']
    g.append('<g data-s="0">')
    g.append(T(SX, 30, '综合评分', 't2 tk tb a-fade'))
    g.append(f'<path d="M{SX} 46V592" class="ax a-draw" pathLength="1" style="--t:.8s"/>')
    g.append(f'<g class="a-fade" style="{D(.3)}"><g class="intl"><rect x="1282" y="15" width="16" height="16" rx="3" class="fc"/></g>' + T(1306, 30, '国外', 't2')
             + '<g class="cn"><rect x="1364" y="15" width="16" height="16" rx="3" class="fc"/></g>' + T(1388, 30, '国内', 't2') + '</g>')
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append(T(CX, 30, '每个任务的平均花费（美元）', 't2 tk tb a-fade'))
    g.append(f'<path d="M{CX} 46V592" class="ax a-draw" pathLength="1" style="--t:.8s"/>')
    g.append('</g>')
    rows_tbl = []
    x47, x62, x65 = SX + 47 * SK, SX + 62 * SK, SX + 65 * SK
    top = ROW_TOP
    for i, (key, vname, (name, sub, reg, score, cost, mins, opn, cls), extras) in enumerate(VENDORS):
        yc = top + ROW_H / 2
        top += ROW_H
        tipx = f'{name}|{sub}|综合评分 {score}|每任务成本 {cost:.2f} 美元|每任务耗时 {mins} 分钟|{opn}'
        exp = ' exp' if extras else ''
        attrs = f' data-noadv role="button" aria-expanded="false" aria-label="{name}：展开 {vname} 的其他型号"' if extras else ''
        g.append(f'<g class="row main {cls} {reg}{exp}" data-v="{key}"{attrs} style="transform:translateY({yc:g}px)">')
        if extras:
            g.append(f'<path d="M5 -9l8 7l-8 7" class="chev a-fade" data-s="0" style="{D(.9 + i * .06)}"/>')
        g.append('<g data-s="0">' + T(26, -3, name, 'tb a-fade', '', D(.1 + i * .06)) + T(26, 17, sub, 't4 a-fade', '', D(.15 + i * .06)) + '</g>')
        g.append(f'<path d="{bar(SX, 0, score * SK)}" class="fc a-gx" data-s="0" style="--t:1s;{D(.25 + i * .07)}"/>')
        g.append(T(SX + score * SK + 10, 8, str(score), 'tb a-fade', '', D(.85 + i * .07), ' data-s="0"', 26))
        g.append(f'<path d="{bar(CX, 0, cost * CK)}" class="fc a-gx" data-s="2" style="--t:1.1s;{D(.2 + i * .07)}"/>')
        g.append(T(CX + max(cost * CK, 6) + 10, 8, f'${cost:.2f}', 'tb a-fade', '', D(.8 + i * .07), ' data-s="2"', 26))
        if key == 'sol':
            g.append(T(1096, 7, '和 9 月初发布的上一代旗舰打平', 't2 tk a-fade', '', D(.3), ' data-s="3"'))
        if key == 'kimi':
            g.append('<g data-s="4">')
            g.append(f'<path d="M{x47:.1f} 22H{x65:.1f}M{x47:.1f} 16v12M{x62:.1f} 16v12M{x65:.1f} 16v12" class="ln2 a-draw" pathLength="1" style="--t:.8s;{D(.3)}"/>')
            g.append(T(x65 + 22, 2, '比第一梯队', 't2 tk tb a-fade', '', D(.7)) + T(x65 + 22, 28, '低 15 到 18 分', 't2 tk tb a-fade', '', D(.7)))
            g.append('</g>')
        g.append(f'<rect x="0" y="-26" width="1440" height="52" class="hit" tabindex="0" data-tip="{tipx}"/>')
        g.append('</g>')
        rows_tbl.append(f'<tr><th scope="row">{name}</th><td>{sub}</td><td>{score}</td><td>{cost:.2f}</td><td>{mins}</td><td>{opn}</td></tr>')
        for j, (xn, xd, xs, xc, xm) in enumerate(extras):
            tip2 = f'{xn}|{vname}，{xd} 发布|综合评分 {xs}|每任务成本 {xc:.2f} 美元|每任务耗时 {xm} 分钟'
            g.append(f'<g class="row x {reg}" data-of="{key}" style="transform:translateY({yc:g}px)">')
            g.append(f'<text x="46" y="7" class="t2 tk">{xn}<tspan class="t4" dx="10">{xd}</tspan></text>')
            g.append(f'<path d="{bar(SX, 0, xs * SK, 12)}" class="fc xb" fill-opacity=".5" style="--d:{.1 + j * .06:.2f}s"/>')
            g.append(T(SX + xs * SK + 10, 7, str(xs), 't2 tk tb'))
            g.append(f'<path d="{bar(CX, 0, xc * CK, 12)}" class="fc a-gx" data-s="2" fill-opacity=".5" style="--t:.7s"/>')
            g.append(T(CX + max(xc * CK, 6) + 10, 7, f'${xc:.2f}', 't2 tk tb a-fade', '', '', ' data-s="2"'))
            g.append(f'<rect x="0" y="{-XROW_H / 2:g}" width="1440" height="{XROW_H}" class="hit" data-tip="{tip2}"/>')
            g.append('</g>')
            rows_tbl.append(f'<tr><th scope="row">{xn}</th><td>{vname}，{xd} 发布</td><td>{xs}</td><td>{xc:.2f}</td><td>{xm}</td><td></td></tr>')
    g.append('</g>')
    table = ('<div class="sr"><table><caption>新模型对比（Artificial Analysis 榜单，2026-11-29）</caption>'
             '<tr><th>模型</th><th>公司和日期</th><th>综合评分</th><th>每任务成本（美元）</th><th>每任务耗时（分钟）</th><th>开放方式</th></tr>'
             + ''.join(rows_tbl) + '</table></div>')
    return scene('s4', 2, 4, '放在一起比：评分和花费',
                 '数据来自第三方机构 Artificial Analysis 的榜单：用同一套测试打分，并统计完成一个任务的平均花费。',
                 ''.join(g),
                 '来源：Artificial Analysis 榜单，2026-11-29 抓取。名字前带小箭头的可以点开，看同一家的其他型号；鼠标停在某一行上可以看耗时和开放方式。智谱 GLM-5.4 榜单暂未收录。',
                 [(0, '对比用的是第三方机构 Artificial Analysis 的榜单。它拿同一套测试给所有模型打分，还统计了完成一个任务的平均花费。'),
                  (1, '第一梯队分数咬得很紧：Anthropic 的 Fable 5.2 是 65 分，GPT-6.2 Astra 和 Gemini 4 Neon 都是 62 分。'),
                  (2, '但花费差得很远。完成同一个任务，Fable 5.2 平均要 26.5 美元，Gemini 4 Neon 要 6.4 美元，GPT-6.2 Astra 要 4 美元。'),
                  (3, '中档模型追平了上一代旗舰：OpenAI 的 Sol 是 57 分，和它 9 月初发布的旗舰打平，每个任务只要 1 美元。'),
                  (4, '国内最高的是月之暗面的 Kimi K3.1 Pro，47 分，比第一梯队低 15 到 18 分；阿里的 Qwen4-Max 是 43 分，腾讯的 Hy4 是 35 分。（被问到某一家时，可以点开看它的其他型号。）')],
                 '条形图：各家主力模型的综合评分和完成一个任务的平均花费，可以展开同一家的其他型号。详细数字见随后的表格。', table)


# ---------------------------------------------------------------- 5 loop transformer: think it over before writing
def cubic_len(p0, p1, p2, p3, n=400):
    L = 0.0
    px, py = p0
    for i in range(1, n + 1):
        t = i / n
        mt = 1 - t
        x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
        y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
        L += math.hypot(x - px, y - py)
        px, py = x, y
    return L


def s5():
    yA, yB = 96, 310
    GRP = [(320, 6, '读入'), (480, 12, '想'), (744, 6, '写出')]  # x of the first layer, number of layers, what the section does
    OX = 900  # where the written output starts
    g = []

    def model(y, d0, mid_note, loop=False):
        o = [f'<path d="M290 {y}H866" class="ax a-draw" pathLength="1" style="--t:.9s;{D(d0)}"/>' + tri(876, y, 'r', 7, 'dot3', d0 + .8)]
        for gi, (x0, n, lab) in enumerate(GRP):
            w = (n - 1) * 17 + 11
            cx = x0 + w / 2
            o.append(f'<rect x="{x0 - 8}" y="{y - 48}" width="{w + 16}" height="96" rx="10" class="cell a-fade" style="{D(d0 + .1 + gi * .1)}"/>')
            for i in range(n):
                o.append(f'<rect x="{x0 + i * 17}" y="{y - 36}" width="11" height="72" rx="3" class="{"wash2" if gi == 1 else "wash"} a-gy" '
                         f'stroke="var(--ink)" stroke-width="1.6" style="--t:.5s;{D(d0 + .2 + gi * .1 + i * .02)}"/>')
            o.append(T(cx, y + 74, lab, ('tl' if gi == 1 else 'tb') + ' a-fade', 'm', D(d0 + .4)))
            note = mid_note if gi == 1 else f'{n} 层'
            o.append(T(cx, y + 98, note, ('t4 tk tb' if (gi == 1 and loop) else 't4') + ' a-fade', 'm', D(d0 + .5)))
        return ''.join(o)

    def mark(x, y, w, cls, at, cyc, wait):
        return (f'<rect x="{x}" y="{y - 11}" width="{w}" height="22" rx="4" class="{cls} tok" '
                f'data-cue="{at:.0f},{cyc}" data-cycle="{cyc}" data-wait="{wait}" data-rest/>')

    # ---- row A: an ordinary model thinks once per word, so the rest of the thinking has to be written down
    LA, NA = 900, 16
    SA = LA * (NA + 1) + 2600
    g.append('<g data-s="0">')
    g.append(T(0, yA - 22, '普通的模型', 'tl a-fade') + T(0, yA + 10, '每写一个字，只想一遍', 't2 tk a-fade', '', D(.1))
             + T(0, yA + 40, '好比：想一步，写一行草稿', 't3 a-fade', '', D(.2)))
    g.append(model(yA, .2, '12 层，算 1 遍'))
    g.append(f'<path id="lpA" d="M290 {yA}H866" class="trk"/>')
    g.append(f'<circle r="8" class="dot run" data-run="#lpA" data-cycle="{LA}" data-dur="{LA}" data-wait="1500"/>')
    g.append(T(OX, yA - 28, '写出来的思考过程（草稿）', 't3 a-fade', '', D(.8)))
    g.append(f'<path d="M{OX} {yA + 19}H{OX + NA * 28 - 6}" class="hair a-draw" pathLength="1" style="--t:.8s;{D(.9)};stroke-width:2px"/>')
    for k in range(NA):
        g.append(mark(OX + k * 28, yA, 22, 'dot3', (k + .95) * LA, SA, 1500))
    xa = OX + NA * 28 + 4
    g.append(mark(xa, yA, 40, 'dot', (NA + .95) * LA, SA, 1500))
    g.append(T(xa, yA - 28, '答案', 't3 tk a-fade', '', D(.8)))
    g.append(T(OX, yA + 54, '<tspan class="tb" style="font-size:28px">3703</tspan> 个 token', 't2 tk a-fade', '', D(1.0)))
    g.append(T(OX + 190, yA + 54, '一遍想不完的，只能先写下来，再接着想', 't3 a-fade', '', D(1.1)))
    g.append('</g>')

    # ---- row B: the looped model runs the thinking section three times before it writes
    LB = 2000
    SB = LB * 9 + 2600
    arc = f'C740 {yB} 740 {yB - 92} 579 {yB - 92}C418 {yB - 92} 418 {yB} 468 {yB}'
    La = (cubic_len((690, yB), (740, yB), (740, yB - 92), (579, yB - 92))
          + cubic_len((579, yB - 92), (418, yB - 92), (418, yB), (468, yB)))
    total = 400 + La + 222 + La + 222 + 176
    ms = lambda s: s / total * LB
    w1 = (ms(178), ms(400 + La))
    w2 = (w1[1], ms(400 + La + 222 + La))
    w3 = (w2[1], ms(400 + 2 * La + 444))
    g.append('<g data-s="1">')
    g.append(T(0, yB - 22, '环形 Transformer', 'tl a-fade') + T(0, yB + 10, '每写一个字，想三遍', 't2 tk a-fade', '', D(.1))
             + T(0, yB + 40, '好比：在心里多过两遍，再下笔', 't3 a-fade', '', D(.2)))
    g.append(model(yB, .2, '还是这 12 层，算 3 遍', True))
    g.append(f'<path d="M690 {yB}{arc}" class="ln a-draw" pathLength="1" style="--t:1s;{D(1.0)};stroke-width:3px"/>' + tri(470, yB, 'r', 8, 'dot', 1.9))
    g.append(f'<path id="lpB" d="M290 {yB}H690{arc}H690{arc}H690H866" class="trk"/>')
    g.append(f'<circle r="8" class="dot run" data-run="#lpB" data-cycle="{LB}" data-dur="{LB}" data-wait="2200"/>')
    for n, (a, b) in enumerate((w1, w2, w3), 1):
        rest = ' data-rest' if n == 3 else ''
        g.append(f'<text x="579" y="{yB - 58}" class="t3 tk tb lap" text-anchor="middle" data-cue="{a:.0f},{b:.0f}" data-cycle="{LB}" data-wait="2200"{rest}>第 {n} 遍</text>')
    g.append(T(OX, yB - 28, '草稿', 't3 a-fade', '', D(.8)))
    g.append(f'<path d="M{OX} {yB + 19}H{OX + 7 * 28 + 11}" class="hair a-draw" pathLength="1" style="--t:.6s;{D(.9)};stroke-width:2px"/>')
    for k in range(7):
        g.append(mark(OX + k * 28, yB, 22, 'dot3', (k + .97) * LB, SB, 2200))
    g.append(mark(OX + 7 * 28, yB, 11, 'dot3', 7.97 * LB, SB, 2200))
    xb = OX + 7 * 28 + 11 + 10
    g.append(mark(xb, yB, 40, 'dot', 8.97 * LB, SB, 2200))
    g.append(T(xb, yB - 28, '答案', 't3 tk a-fade', '', D(.8)))
    xs = xb + 40 + 10
    g.append(f'<rect x="{xs}" y="{yB - 11}" width="{xa + 40 - xs}" height="22" rx="4" fill="none" stroke="var(--ink-3)" stroke-width="1.5" stroke-dasharray="5 5" class="a-fade" style="{D(1.3)}"/>')
    g.append(T((xs + xa + 40) / 2, yB + 6, '少写的部分', 't4 a-fade', 'm', D(1.4)))
    g.append(T(OX, yB + 54, '<tspan class="tb" style="font-size:28px">1731</tspan> 个 token', 't2 tk a-fade', '', D(1.0)))
    g.append(T(OX + 190, yB + 54, '想透了再写，草稿少了一半多', 't3 tk tb a-fade', '', D(1.1)))
    g.append('</g>')

    # ---- the two models that shipped with it in these two weeks
    cols = (0, 470, 720, 1000, 1210)
    heads = ('这两周用上它的模型', '怎么循环', '思考过程', '训练多花的算力', '效果（厂商自己的说法）')
    rows = [
        ('intl', 502, 'Inkling 2 Mini', 'Thinking Machines，11 月 20 日', ('中间 12 层算 3 遍', '少了一半多', '约 8%', '笔记本电脑能跑')),
        ('cn', 566, 'GLM-5.4', '智谱，11 月 23 日，旗舰模型', ('28 层算 2 遍', '短 10% 到 14%', '约 10%', '相当于大三四倍的模型')),
    ]
    g.append('<g data-s="2">')
    g.append('<path d="M0 432H1440" class="hair a-fade"/>')
    for x, h in zip(cols, heads):
        g.append(T(x, 460, h, 't3 a-fade', '', D(.1)))
    for ri, (reg, y, name, sub, cells) in enumerate(rows):
        dl = .25 + ri * .25
        g.append(f'<g class="{reg} a-fade" style="{D(dl)}"><circle cx="9" cy="{y - 8}" r="8" class="fc"/>' + T(28, y, name, 'tb') + T(28, y + 24, sub, 't4') + '</g>')
        for x, c in zip(cols[1:], cells):
            g.append(T(x, y, c, 'a-fade', '', D(dl + .1), '', 22))
    g.append('</g>')
    return scene('s5', 2, 2, '环形 Transformer：多想几遍，再下笔',
                 '模型没有变大。只是每写一个字之前，把中间负责“想”的那一段，重复算几遍。',
                 ''.join(g),
                 '示意图按 Inkling 2 Mini 的结构画。3703、1731：同一批题，中间算 1 遍和 3 遍时思考过程的平均长度（token 是模型计字的单位）。来源：Thinking Machines、智谱的官方页面。',
                 [(0, '第四点是一种新的模型结构，叫环形 Transformer。先看普通的模型：它每写一个字，内部从头到尾只算一遍。难题一遍想不完，它只能把想到的先写下来，再接着想，所以会有大段的思考过程。好比做题时想一步、写一行草稿。'),
                  (1, '环形 Transformer 让中间负责“想”的那一段重复算几遍，再写字，好比在心里多过两遍再下笔。模型没有变大，但每个字想得更深，草稿就少了。Thinking Machines 的实验里，同一批题的思考过程少了一半多。'),
                  (2, '这两周有两个模型用上了它：Thinking Machines 的 Inkling 2 Mini，小到能在笔记本电脑上跑；智谱的旗舰 GLM-5.4，官方的说法是水平相当于大三四倍的模型。两家训练时多花的算力都在一成左右。')],
                 '上：普通的模型，每写一个字只算一遍，思考过程写了 3703 个 token。中：环形 Transformer，中间负责想的 12 层算三遍再写字，思考过程 1731 个 token。下：Inkling 2 Mini 和 GLM-5.4 两个模型的做法和效果。')


# ---------------------------------------------------------------- 6 products
def s6():
    AXX = 720
    yd = lambda day: 110 + 3.9 * (day - 61)
    g = []
    g.append('<g data-s="0">')
    g.append(f'<path d="M{AXX} 110V596" class="ln a-draw" pathLength="1" style="--t:2s;{D(.2)};stroke-width:3px"/>')
    g.append(f'<path d="M{AXX} 76V104" class="ln dash a-fade"/>')
    for day, lab, ly in ((61, '8 月', 196), (92, '9 月', 300), (122, '10 月', 372), (153, '11 月', 500)):
        y = yd(day)
        dl = .2 + (y - 110) / 480 * 2
        g.append(f'<path d="M{AXX - 10} {y:.0f}h20" class="ln2 a-fade" style="{D(dl)}"/>')
        g.append(T(AXX, ly + 6, lab, 't3 halo a-fade', 'm', D(dl + .1)))
    g.append(f'<g class="intl a-fade"><rect x="{AXX - 104}" y="6" width="18" height="18" rx="3" class="fc"/></g>' + T(AXX - 24, 24, '国外', 'tb a-fade', 'e'))
    intl = [
        (71, 'Grok Bot', '', '8 月 11 日开始测试', True),
        (99, 'Muse', 'Meta ', '9 月 8 日发布；在 WhatsApp 里就能用；一个半月超过 1000 万人开通', False),
        (120, 'dots', 'OpenAI ', '9 月 29 日发布；长在 ChatGPT 里', False),
        (142, 'Claude Duet', 'Anthropic ', '10 月，研究预览；每天早上出一份简报', True),
        (169, 'Gemini Tasks</tspan><tspan class="t2" style="font-size:25px">、微软 </tspan><tspan class="tb">Autopilot', 'Google ',
         '11 月 17 日：Tasks 向 6 国用户免费开放；Autopilot 开始向企业推送', False),
    ]
    for day, name, co, line, minor in intl:
        y = yd(day)
        dl = .3 + (y - 110) / 480 * 2
        g.append('<g class="intl">')
        g.append(f'<path d="M{AXX - 11} {y:.0f}H{AXX - 24}" class="sc a-fade" style="{D(dl)};stroke-width:2px"/>')
        g.append(f'<g transform="translate({AXX} {y:.0f})"><circle r="{7 if minor else 9}" class="{"oc" if minor else "fc"} a-pop" style="{D(dl)}"/></g>')
        g.append(f'<text x="{AXX - 32}" y="{y + 6:.0f}" text-anchor="end" class="a-fade" style="{D(dl + .1)};font-size:30px"><tspan class="t2" style="font-size:25px">{co}</tspan><tspan class="tb">{name}</tspan></text>')
        g.append(T(AXX - 32, y + 34, line, 't2 a-fade', 'e', D(dl + .2)))
        g.append('</g>')
    g.append('</g>')
    g.append('<g data-s="1">')
    g.append(f'<g class="cn a-fade"><rect x="{AXX + 86}" y="6" width="18" height="18" rx="3" class="fc"/></g>' + T(AXX + 24, 24, '国内', 'tb a-fade'))
    cn = [
        (58, 58, '小微', '腾讯 ', '6 月起小范围测试；嵌在微信里', .1, False),
        (yd(134), yd(134) - 9, '千问Go！', '阿里 ', '10 月 13 日上线；嵌在千问 App 里', .5, False),
        (yd(148), yd(148) + 9, '灵光 2.0', '蚂蚁 ', '10 月 27 日发布；独立 App；第一周管理超过 116 万项事务', .8, False),
        (yd(176), yd(176) - 4, '小豆', '字节 ', '11 月 24 日公测；独立 App，凭邀请码体验，标准档每月 68 元', 1.2, True),
    ]
    for y, ty, name, co, line, dl, hot in cn:
        g.append('<g class="cn">')
        g.append(f'<path d="M{AXX + 11} {y:.0f}L{AXX + 24} {ty:.0f}" class="sc a-fade" style="{D(dl)};stroke-width:2px"/>')
        if hot:
            g.append(f'<circle cx="{AXX}" cy="{y:.0f}" r="10" class="pulse"/>')
        g.append(f'<g transform="translate({AXX} {y:.0f})"><circle r="{11 if hot else 9}" class="fc a-pop" style="{D(dl)}"/></g>')
        fs = 36 if hot else 30
        g.append(f'<text x="{AXX + 32}" y="{ty + (8 if hot else 6):.0f}" class="a-fade" style="{D(dl + .1)};font-size:{fs}px"><tspan class="t2" style="font-size:25px">{co}</tspan><tspan class="tb">{name}</tspan></text>')
        g.append(T(AXX + 32, ty + (37 if hot else 34), line, 't2 a-fade', '', D(dl + .2)))
        g.append('</g>')
    g.append('</g>')
    return scene('s6', 3, 1, 'Personal Agent：国内外头部公司都有了产品',
                 '个人智能体：把事交给它，它替你跟进和操作。11 月 24 日字节“小豆”公测，是它这几天在国内很热的原因。',
                 ''.join(g),
                 '来源：各家官方发布页；36氪（11-24）、21经济网（11-06、11-25）。空心点的两款日期和细节来自媒体转述；小豆的价格、灵光 2.0 的发布日期也是转述。',
                 [(0, '第三部分是应用，Personal Agent，个人智能体：把一件事交给它，它在云端替你跟进和操作。国外从 8 月开始接连发布：Meta 的 Muse 在 WhatsApp 里就能用，一个半月超过一千万人开通；OpenAI 有 dots；11 月 17 日，Google 的 Gemini Tasks 向六个国家的用户免费开放，微软面向办公的 Autopilot 开始推送。'),
                  (1, '国内，11 月 24 日字节的小豆开启公测，这是它这几天很热的原因。到这里四家大厂都有了产品：腾讯的小微和阿里的千问Go 嵌在自家 App 里，蚂蚁的灵光 2.0 和字节的小豆是独立的 App。')],
                 '纵向时间轴，8 月到 11 月。左侧国外：Grok Bot、Meta Muse、OpenAI dots、Claude Duet、Google Gemini Tasks、微软 Autopilot。右侧国内：腾讯小微、阿里千问Go！、蚂蚁灵光 2.0、字节小豆。')


# ---------------------------------------------------------------- 7 architecture
def s7():
    g = []
    g.append('<g data-s="0" class="part p0">')
    g.append(T(66, 196, '你', 'tl a-fade', 'm'))
    g.append('<rect x="24" y="216" width="84" height="150" rx="15" class="box a-fade"/>')
    g.append('<path d="M54 233h24M52 350h28" class="ax a-fade"/>')
    g.append(f'<path d="M108 300H376" class="ln a-draw" pathLength="1" style="--t:.7s;{D(.3)}"/>')
    g.append(T(204, 286, '交代任务', 't3 a-fade', 'm', D(.5)))
    g.append(f'<rect x="300" y="120" width="640" height="340" rx="22" class="box a-fade" style="{D(.6)};fill:none"/>')
    g.append(T(914, 168, '云电脑', 'tl a-fade', 'e', D(.7)))
    g.append(T(914, 198, '每人一台；你关掉手机，它还在跑', 't3 a-fade', 'e', D(.8)))
    g.append(f'<circle cx="420" cy="300" r="44" class="ring a-fade" style="{D(.9)}"/>' + T(420, 308, 'agent', 'tb a-fade', 'm', D(.9)))
    g.append(f'<g class="a-fade" style="{D(1.0)}"><rect x="600" y="226" width="290" height="150" rx="10" class="box" style="stroke-width:2px"/>'
             '<path d="M600 256H890" class="ln2"/><circle cx="618" cy="241" r="3.6" class="dot3"/><circle cx="632" cy="241" r="3.6" class="dot3"/><circle cx="646" cy="241" r="3.6" class="dot3"/>'
             + T(668, 247, '浏览器', 't4') +
             '<path d="M624 286h150M624 312h210M624 338h118" class="hair" style="stroke-width:6px;stroke-linecap:round"/></g>')
    g.append(f'<path id="ab" d="M464 300H600H464" class="trk"/><path d="M464 300H600" class="ln a-draw" pathLength="1" style="--t:.5s;{D(1.1)}"/>')
    g.append('<circle r="7" class="dot run" data-run="#ab" data-cycle="1800" data-dur="1800" data-wait="1800"/>')
    g.append(T(914, 440, '例：Muse 的专属云电脑', 't4 a-fade', 'e', D(1.2)))
    g.append('</g>')
    # memory
    g.append('<g data-s="1" class="part p1">')
    g.append('<path id="mem" d="M420 344V392V344" class="trk"/><path d="M420 344V392" class="ln a-draw" pathLength="1" style="--t:.4s"/>')
    g.append(f'<rect x="330" y="392" width="180" height="50" rx="10" class="box a-fade" style="{D(.2)}"/>' + T(420, 425, '长期记忆', 'tb a-fade', 'm', D(.3)))
    g.append(T(526, 414, '记得你的偏好和交代过的事', 't3 tk a-fade', '', D(.4)))
    g.append(T(526, 438, '例：小豆能导入豆包里的记忆', 't4 a-fade', '', D(.5)))
    g.append('<circle r="5.5" class="dot run" data-run="#mem" data-cycle="1500" data-dur="1500" data-wait="800"/>')
    g.append('</g>')
    # proactive
    g.append('<g data-s="2" class="part p2">')
    g.append('<g class="a-fade"><circle cx="380" cy="40" r="21" class="ring"/><path d="M380 28V40L389 46" class="ln"/></g>' + T(380, 86, '按时间', 't3 a-fade', 'm', D(.1)))
    g.append(f'<g class="a-fade" style="{D(.15)}"><circle cx="460" cy="40" r="21" class="ring"/><path d="M463 26L453 42H461L457 55L468 38H460Z" class="dot"/></g>' + T(460, 86, '按事件', 't3 a-fade', 'm', D(.25)))
    g.append(f'<path id="trg1" d="M380 94V98Q380 106 388 106H412Q420 106 420 114V256" class="ln a-draw" pathLength="1" style="--t:.8s;{D(.3)}"/>')
    g.append(f'<path id="trg2" d="M460 94V98Q460 106 452 106H428Q420 106 420 114V256" class="ln a-draw" pathLength="1" style="--t:.8s;{D(.4)}"/>')
    g.append(T(520, 44, '主动：到了时间、有了变化，自己启动', 'tb a-fade', '', D(.5)))
    g.append(T(520, 74, '例：Duet 每天早上出简报；灵光盯着机票降价', 't4 a-fade', '', D(.6)))
    g.append('<circle r="6" class="dot run" data-run="#trg1" data-cycle="4200" data-dur="1100" data-wait="1300"/>')
    g.append('<circle r="6" class="dot run" data-run="#trg2" data-cycle="4200" data-dur="1100" data-at="2100" data-wait="1300"/>')
    g.append('</g>')
    # brake
    CY = 7400
    w = f' data-cycle="{CY}" data-wait="1600"'
    g.append('<g data-s="3" class="part p3">')
    g.append('<path id="act1" d="M890 300H1066" class="ln a-draw" pathLength="1" style="--t:.5s"/>')
    g.append(f'<g data-cue="4300,6800"{w}><g class="a-fade"><path d="M1080 268V332" class="ln arm" style="stroke-width:8px"/></g></g>')
    g.append(f'<g class="a-fade" style="{D(.2)}"><circle cx="1080" cy="257" r="6" class="dot"/><circle cx="1080" cy="343" r="6" class="dot"/></g>')
    g.append(T(1080, 194, '刹车：独立的放行程序', 'tb a-fade', 'm', D(.3)))
    g.append(T(1080, 224, '例：Muse 的“哨兵”程序', 't4 a-fade', 'm', D(.4)))
    g.append(f'<path id="act2" d="M1094 300H1250" class="ln a-draw" pathLength="1" style="--t:.5s;{D(.5)}"/>')
    g.append(f'<path d="M1196 300C1223 300 1223 200 1250 200M1196 300C1223 300 1223 400 1250 400" class="ln a-draw" pathLength="1" style="--t:.5s;{D(.6)}"/>')
    for yy, lab, cue in ((200, '各家网站', False), (300, '发邮件', True), (400, '付款', False)):
        c = f' data-cue="5200,6800"{w}' if cue else ''
        g.append(f'<g class="tgt a-fade" style="{D(.7)}"{c}><rect x="1250" y="{yy - 17}" width="34" height="34" rx="7" class="box"/>' + T(1298, yy + 8, lab) + '</g>')
    g.append(f'<path id="ask" d="M1080 351V540Q1080 572 1048 572H98Q66 572 66 540V372" class="ax dash a-fade" style="{D(.9)}"/>')
    g.append(T(660, 579, '发邮件、付款之前，先问你', 't2 tk halo a-fade', 'm', D(1.0)))
    g.append(f'<g class="a-fade" style="{D(1.1)}"><path d="M108 340H236M236 326V354" class="ln"/><rect x="160" y="333" width="20" height="15" rx="3" class="dot"/><path d="M164 333v-5a6 6 0 0 1 12 0v5" class="ln2" style="stroke-width:2.6px"/></g>')
    g.append(T(118, 386, '密码：它看不到', 't3 a-fade', '', D(1.1)))
    g.append(f'<circle r="7" class="dot run" data-run="#act1" data-at="0" data-dur="1000" data-hold="3350"{w}/>')
    g.append(f'<circle r="7" class="ring run" data-run="#ask" data-at="1100" data-dur="1500" data-hold="150" data-ease="io"{w}/>')
    g.append(f'<g class="run" data-run="#ask" data-rev data-at="2900" data-dur="1400" data-ease="io"{w}><g class="ok"><circle r="10"/><path d="M-4.7 0.3l3.2 3.3l6.4 -7" style="stroke-width:2.2px"/></g></g>')
    g.append(f'<circle r="7" class="dot run" data-run="#act2" data-at="4400" data-dur="800" data-hold="1600"{w}/>')
    g.append('</g>')
    return scene('s7', 3, 3, '架构：各家都有这四样东西',
                 '云电脑、长期记忆、主动、刹车。',
                 ''.join(g),
                 '来源：Meta、OpenAI、Anthropic 的官方发布页；36氪、21经济网的报道。',
                 [(0, '架构上各家很接近，有四样东西。一台云电脑：每人一台，agent 在里面开浏览器办事，你关掉手机它还在跑。'),
                  (1, '长期记忆：记得你的偏好和你交代过的事。'),
                  (2, '主动：到了时间、有了变化，自己启动，比如每天早上出简报，机票降价了来提醒你。'),
                  (3, '刹车：对外的动作要先过一个独立的放行程序，发邮件、付款之前先问你，你的密码它看不到。')],
                 '架构图：你把任务交给云电脑里的 agent，它用浏览器办事；它有长期记忆；按时间、按事件自己启动；对外的动作先经过独立的放行程序，发邮件和付款前先问你，密码它看不到。')


# ---------------------------------------------------------------- 8 abroad vs. at home
def s8():
    g = []
    sites = [110, 166, 222, 278, 356, 412, 468, 524]
    g.append('<path d="M720 6V594" class="hair"/>')
    g.append('<g data-s="0" class="intl">')
    g.append('<rect x="0" y="14" width="20" height="20" rx="3" class="fc a-fade"/>' + T(30, 34, '国外', 'tl a-fade'))
    g.append(T(0, 70, 'agent 在云电脑里，直接操作各家网站', 't2 tk a-fade', '', D(.15)))
    g.append(f'<rect x="1.5" y="244" width="158" height="112" rx="16" class="box a-fade" style="{D(.2)}"/>')
    g.append(T(80, 290, '云电脑里的', 't3 a-fade', 'm', D(.3)) + T(80, 324, 'agent', 'tb a-fade', 'm', D(.3), '', 28))
    g.append(T(614, 96, '各家网站', 't3 a-fade', 'm', D(.4)))
    for i, y in enumerate(sites):
        g.append(f'<rect x="600" y="{y}" width="28" height="28" rx="6" class="box a-fade" style="{D(.4 + i * .04)};stroke-width:2px"/>')
    for i in range(4):
        yc = sites[i] + 14
        g.append(f'<path id="dir{i}" d="M160 284C384 284 384 {yc} 600 {yc}" class="sc a-draw" pathLength="1" style="--t:.9s;{D(.6 + i * .1)};stroke-width:2.5px"/>')
        g.append(f'<circle r="6.5" class="fc run" data-run="#dir{i}" data-cycle="2800" data-dur="1300" data-at="{i * 700}" data-wait="1700" data-ease="io"/>')
    g.append(T(300, 168, '开浏览器，直接操作', 'tk halo a-fade', 'm', D(1.0)))
    g.append('</g>')
    g.append('<g data-s="1" class="intl">')
    g.append('<path d="M160 324H430Q470 324 470 352" class="sc a-draw" pathLength="1" style="--t:.8s;stroke-width:2.5px"/>')
    g.append(f'<path d="M470 352V538" class="sc a-draw" pathLength="1" style="--t:.7s;{D(.5)};stroke-width:8px"/>')
    for i in range(4, 8):
        yc = sites[i] + 14
        g.append(f'<path id="bus{i}" d="M160 324H430Q470 324 470 352V{yc}H600" class="trk"/>')
        g.append(f'<path d="M470 {yc}H600" class="sc a-draw" pathLength="1" style="--t:.4s;{D(.8 + (i - 4) * .1)};stroke-width:2.5px"/>')
        g.append(f'<circle r="6.5" class="fc run" data-run="#bus{i}" data-cycle="3200" data-dur="1500" data-at="{(i - 4) * 800}" data-wait="1500" data-ease="io"/>')
    g.append(T(150, 420, '同时和商家定协议', 't2 tk a-fade', '', D(.6)))
    g.append(T(150, 456, '个人智能体协议 1.0 版', 'tb a-fade', '', D(.7), '', 26))
    g.append(T(150, 486, '11 月 13 日发布', 't3 a-fade', '', D(.8)))
    g.append(T(150, 510, 'Sierra 和 Meta 牵头', 't3 a-fade', '', D(.8)))
    g.append(T(150, 534, 'Shopify 给全部商家开通', 't3 a-fade', '', D(.85)))
    g.append(T(150, 558, '参与的公司超过 100 家', 't3 a-fade', '', D(.9)))
    g.append('</g>')

    def eco(cx, cy, r, co, agent, ax, ay, svcs, d0, uid):
        o = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="var(--cn-wash)" stroke="var(--cn)" stroke-width="3" class="a-pop" style="{D(d0)}"/>']
        o.append(T(cx, cy - r - 12, co, 't2 tk tb a-fade', 'm', D(d0 + .2)))
        o.append(f'<circle cx="{ax}" cy="{ay}" r="10" class="fc a-fade" style="{D(d0 + .3)}"/>')
        o.append(T(ax, ay - 20, agent, 'tb a-fade', 'm', D(d0 + .3), '', 22))
        for j, (sx, sy, lab) in enumerate(svcs):
            pid = f'{uid}{j}'
            o.append(f'<path id="{pid}" d="M{ax + 10} {ay}L{sx} {sy}L{ax + 10} {ay}" class="trk"/>')
            o.append(f'<path d="M{ax + 10} {ay}L{sx} {sy}" class="sc a-draw" pathLength="1" style="--t:.4s;{D(d0 + .5 + j * .08)};stroke-width:2px"/>')
            o.append(f'<rect x="{sx}" y="{sy - 10}" width="20" height="20" rx="4" class="box a-fade" style="{D(d0 + .5 + j * .08)};stroke-width:2px"/>')
            o.append(T(sx + 28, sy + 7, lab, 't3 tk a-fade', '', D(d0 + .55 + j * .08)))
            o.append(f'<circle r="5" class="fc run" data-run="#{pid}" data-cycle="{2400 + len(svcs) * 300}" data-dur="1500" data-at="{j * 700}" data-wait="{int((d0 + 1.2) * 1000)}"/>')
        return ''.join(o)

    g.append('<g data-s="2" class="cn">')
    g.append('<rect x="760" y="14" width="20" height="20" rx="3" class="fc a-fade"/>' + T(790, 34, '国内', 'tl a-fade'))
    g.append(T(760, 70, '服务集中在几个超级 App 里，主要在自家生态里办事', 't2 tk a-fade', '', D(.15)))
    g.append(eco(884, 222, 104, '字节', '小豆', 838, 232, [(900, 198, '抖音'), (900, 262, '飞书')], .2, 'eb'))
    g.append(eco(1212, 330, 138, '阿里', '千问Go！', 1132, 340, [(1218, 274, '淘宝'), (1218, 340, '支付宝'), (1218, 406, '高德')], .4, 'ea'))
    g.append(eco(884, 476, 104, '腾讯', '小微', 818, 486, [(862, 486, '微信小程序')], .6, 'et'))
    g.append('</g>')
    g.append('<g data-s="3">')
    g.append('<path id="cross" d="M850 228L1078 266L850 228" class="trk"/>')
    g.append('<path d="M850 228L1078 266" class="ln dash a-fade"/>')
    g.append(f'<g class="a-pop" style="{D(.5)}"><circle cx="1086" cy="268" r="16" fill="var(--paper)" stroke="var(--ink)" stroke-width="2.5"/><path d="M1079 261l14 14M1093 261l-14 14" class="ln"/></g>')
    g.append('<circle r="6" class="dot run" data-run="#cross" data-cycle="3000" data-dur="1900" data-wait="900" data-ease="io"/>')
    g.append(T(1004, 524, '跨生态还比较难', 'tb a-fade', '', D(.5), '', 26))
    g.append(T(1004, 554, '豆包手机助手模拟点击别家 App：150 多款声明拒绝', 't3 a-fade', '', D(.6)))
    g.append(T(1004, 580, '工信部 11 月 6 日新规：App 先声明同意，才能被调用', 't3 a-fade', '', D(.7)))
    g.append('</g>')
    return scene('s8', 3, 3, '国内外的差别，主要在办事的方式', '',
                 ''.join(g),
                 '来源：Sierra 官方博客（2026-11-13）；21经济网（2026-11-25）。工信部新规一条来自媒体转述。',
                 [(0, '国内外的差别，主要在办事的方式上。国外是让 agent 在云电脑里直接操作各家网站，'),
                  (1, '同时和商家定协议：11 月 13 日发布的“个人智能体协议”，Shopify 给所有商家都开通了，参与的公司超过一百家。'),
                  (2, '国内的服务集中在几个超级 App 里，所以产品主要在自家生态里办事：小豆用抖音，千问Go 用淘宝、支付宝和高德，小微用微信小程序。'),
                  (3, '跨生态还比较难：豆包手机助手用模拟点击的办法调用别家的 App，有 150 多款 App 声明拒绝。')],
                 '左：国外，agent 在云电脑里直接操作各家网站，另有一条开放协议连接商家。右：国内，小豆、千问Go！、小微各自在字节、阿里、腾讯的生态内办事，跨生态的调用被拒绝。')


# ---------------------------------------------------------------- 9 where it is heading
def s9():
    tracks = [
        (118, '付费、排队、小范围', '免费、大范围',
         [('intl', 300, '9 月', 'dots 面向付费用户，Duet 要排队'), ('intl', 860, '11 月 17 日', 'Gemini Tasks 向 6 国的数亿用户免费开放')]),
        (288, '各做各的', '定协议、立规矩',
         [('cn', 300, '11 月 6 日', '工信部新规：App 先声明同意，才能被调用'), ('intl', 860, '11 月 13 日', '个人智能体协议 1.0 版，参与公司超过 100 家')]),
        (458, '成本高', '成本往下压',
         [('', 300, '现在', '每个用户每月的硬成本近 50 美元（36氪引用的估算）'), ('intl', 860, '扎克伯格的预期', '未来一年，成本效率提升 10 倍以上')]),
    ]
    g = []
    for k, (y, a, b, facts) in enumerate(tracks):
        g.append(f'<g data-s="{k}">')
        g.append(T(0, y - 30, a, 't2 a-fade', '', D(.1), '', 28))
        g.append(T(1440, y - 30, b, 'tl a-fade', 'e', D(1.3), '', 36))
        g.append(f'<circle cx="11" cy="{y}" r="9" class="ring a-pop"/>')
        g.append(f'<path id="tr{k}" d="M22 {y}H1406" class="ln a-draw" pathLength="1" style="--t:1.4s;{D(.2)};stroke-width:3.5px"/>')
        g.append(tri(1436, y, 'r', 13, 'dot', 1.4))
        for j, (reg, x, when, what) in enumerate(facts):
            dl = .6 + j * .5
            dot = (f'<g class="{reg}"><circle cx="{x}" cy="{y}" r="10" class="fc a-pop" style="{D(dl)}"/></g>' if reg
                   else f'<circle cx="{x}" cy="{y}" r="10" class="dot a-pop" style="{D(dl)}"/>')
            g.append(dot)
            g.append(T(x - 10, y + 40, when, 'tb a-fade', '', D(dl + .1)))
            g.append(T(x - 10, y + 70, what, 't2 tk a-fade', '', D(dl + .2)))
        g.append(f'<circle r="6" class="run" fill="var(--paper)" stroke="var(--ink)" stroke-width="2.5" data-run="#tr{k}" data-cycle="4200" data-dur="3600" data-wait="2200"/>')
        g.append('</g>')
    g.append('<g data-s="3">' + T(0, 590, '以上是这两周的三个方面：能力、模型、应用。谢谢。', 'tl a-fade') + '</g>')
    return scene('s9', 3, 3, '走向：三个已经能看到的变化',
                 '只列已经发生的事，和当事人公开说过的预期。蓝点是国外的事，橙点是国内的事。',
                 ''.join(g),
                 '来源：OpenAI、Anthropic、Google 的官方页面；Sierra 官方博客；36氪（11-24）；21经济网对 Meta 三季度业绩会的报道。工信部新规一条来自媒体转述。',
                 [(0, '最后看走向，有三个已经能看到的变化。第一，从小范围走向大范围：9 月的产品只给付费用户，或者要排队；11 月 17 日，Google 直接向六个国家的数亿用户免费开放。'),
                  (1, '第二，从各做各的走向定规则：国内有工信部 11 月 6 日的新规，国外有 11 月 13 日的个人智能体协议。'),
                  (2, '第三，成本还很高，但都在往下压：现在给每个用户配一台云电脑，每月的硬成本接近 50 美元；扎克伯格的预期是，未来一年成本效率提升十倍以上。'),
                  (3, '以上就是这两周 AI 前沿的三个方面：能力、模型和应用。我的汇报就到这里。')],
                 '三条从左到右的箭头。一：从付费、排队、小范围，到免费、大范围。二：从各做各的，到定协议、立规矩。三：从成本高，到成本往下压。每条箭头上标了对应的事实。')


# ---------------------------------------------------------------- assemble
def fonts_css():
    import base64
    out = []
    for w, f in ((400, 'b500.woff2'), (600, 'b600.woff2')):
        b = base64.b64encode(open(os.path.join(ROOT, 'fonts', f), 'rb').read()).decode()
        out.append('@font-face{font-family:"Barlow SC";font-style:normal;font-weight:%d;font-display:block;'
                   'src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:U+0020-007E,U+00A0-00FF}' % (w, b))
    return '\n'.join(out)


def main():
    scenes = [s0(), s1(), s2(), s3(), s4(), s5(), s6(), s7(), s8(), s9()]
    css = rd(SRC, 'style.css').replace('/*FONTS*/', fonts_css())
    js = rd(SRC, 'app.js')
    body = f'''<div class="deck">
<main class="stage">
<nav class="rail" aria-label="进度"><div class="parts"><span data-p="1">能力</span><span data-p="2">模型</span><span data-p="3">应用</span><i aria-hidden="true"></i></div><span class="pg"><span class="steps" aria-hidden="true"></span><span><b id="pgn">1</b> / <span id="pgt">{len(scenes)}</span></span></span></nav>
{chr(10).join(scenes)}
<div class="nav"><button id="b-prev" type="button" aria-label="上一步"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M10 3L5 8l5 5"/></svg></button><button id="b-next" type="button" aria-label="下一步"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg></button></div>
<aside class="notes-panel" aria-label="讲稿" hidden></aside>
<div class="bar" aria-hidden="true"><i></i></div>
</main>
</div>
<div class="tip" role="tooltip" hidden></div>'''
    title = 'AI 前沿进展汇报'
    fragment = (f'<title>{title}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
                f'<style>\n{css}\n</style>\n{body}\n<script>\n{js}\n</script>\n')
    standalone = (f'<!doctype html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
                  f'<meta name="viewport" content="width=device-width,initial-scale=1">\n<title>{title}</title>\n'
                  f'<style>\n{css}\n</style>\n</head>\n<body>\n{body}\n<script>\n{js}\n</script>\n</body>\n</html>\n')
    with open(OUT_FRAGMENT, 'w', encoding='utf-8') as f:
        f.write(fragment)
    with open(OUT_STANDALONE, 'w', encoding='utf-8') as f:
        f.write(standalone)
    allhtml = '\n'.join(scenes)
    notes = ''.join(re.findall(r'<p data-n="\d+">(.*?)</p>', allhtml))
    han = len(re.findall(r'[一-鿿]', notes))
    steps = sum(int(x) for x in re.findall(r'data-steps="(\d+)"', allhtml))
    print('fragment', OUT_FRAGMENT, len(fragment.encode()) // 1024, 'KB')
    print('standalone', OUT_STANDALONE, len(standalone.encode()) // 1024, 'KB')
    print(f'{len(scenes)} screens, {steps} builds, {len(scenes) + steps - 1} presses; notes: {han} han characters')


if __name__ == '__main__':
    main()
