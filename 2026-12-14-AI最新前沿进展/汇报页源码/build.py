#!/usr/bin/env python3
"""Assemble the talk page (9 screens): inline-SVG scenes + embedded media + style + script -> artifact fragment and standalone HTML."""
import base64, math, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
MEDIA = os.path.join(ROOT, 'media')
OUT_FRAGMENT = os.path.join(ROOT, '线上版片段.html')
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
OUT_STANDALONE = ARGS[0] if ARGS else os.path.join(ROOT, 'standalone.html')
# The clips and sample files in media/ are other people's work and stay on the presenter's machine.
# With --public, or when media/ is absent, each one is replaced by a note and a link to where it came from.
PUBLIC = '--public' in sys.argv or not os.path.isdir(MEDIA)
QWEN_BLOG = 'https://www.alibabacloud.com/blog/qwen-svg-unified-vision-language-audio-generation-via-pure-code-representation_603875'
NB3_BLOG = 'https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/'
SOURCES = {
    'tennis.mp4': ('OpenAI 官方发布页上的网球视频', 'https://openai.com/index/introducing-gpt-6-3-astra/'),
    'lineagt.mp4': ('X 上 @skirano 发布的赛车游戏视频', 'https://x.com/skirano/status/2131468244158726622'),
    'tea.mp4': ('Qwen 官方博客上的茶场景视频', QWEN_BLOG),
    'butterfly.svg': ('Qwen 官方样例：蝴蝶', QWEN_BLOG),
    'spring.svg': ('Qwen 官方样例：《春晓》', QWEN_BLOG),
    'nb3_edit.mp4': ('Google 官方博客上的演示', NB3_BLOG),
    'nb3_text.mp4': ('Google 官方博客上的演示', NB3_BLOG),
}


def rd(*p):
    with open(os.path.join(*p), encoding='utf-8') as f:
        return f.read()


def data_uri(name, mime):
    with open(os.path.join(MEDIA, name), 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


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


def ov(x, y, w, h, inner, s, e=None, cls='', attrs=''):
    """An HTML layer placed over the figure, in the figure's own 1440 x 600 coordinates."""
    ee = f' data-e="{e}"' if e is not None else ''
    if PUBLIC:
        cls, attrs = cls + ' pub', ''
    return (f'<div class="ov a-fade {cls}" data-s="{s}"{ee}{attrs} '
            f'style="left:{x / 14.4:.3f}%;top:{y / 6:.3f}%;width:{w / 14.4:.3f}%;height:{h / 6:.3f}%">{inner}</div>')


def placeholder(name):
    label, url = SOURCES[name]
    return f'<div class="ph"><p>这段素材没有放进公开仓库</p><a href="{url}" target="_blank" rel="noopener">{label} ↗</a></div>'


def picture(name):
    if PUBLIC:
        return placeholder(name)
    return f'<img alt="" src="{data_uri(name, "image/svg+xml")}">'


def video(name, sound=False):
    if PUBLIC:
        return placeholder(name)
    snd = '<span class="snd">点一下开声音</span>' if sound else ''
    return f'<video data-auto muted loop playsinline preload="auto" src="{data_uri(name, "video/mp4")}"></video>{snd}'


def scene(sid, part, steps, head, sub, fig, src, notes, aria, extra='', overlay=''):
    subh = f'<p class="sub">{sub}</p>' if sub else ''
    nh = ''.join(f'<p data-n="{n}">{t}</p>' for n, t in notes)
    return f'''<section class="scene" id="{sid}" data-part="{part}" data-steps="{steps}">
<header class="hd"><h2>{head}</h2>{subh}</header>
<figure class="fig"><div class="cvs"><svg viewBox="0 0 1440 600" role="img" aria-label="{aria}">{fig}</svg>{overlay}</div>{extra}<figcaption class="src">{src}</figcaption></figure>
<aside class="notes">{nh}</aside>
</section>'''


def ecurve(ox, oy, sx, sy, a=-4.0, b=1.0, xmax=2.75):
    """The two pieces of y^2 = x^3 + ax + b as path data: a closed oval and an open branch."""
    f = lambda x: x ** 3 + a * x + b
    runs, cur = [], []
    n = int((xmax + 2.3) / 0.02)
    for i in range(n + 1):
        x = -2.3 + i * 0.02
        v = f(x)
        if v >= 0:
            cur.append((x, math.sqrt(v)))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    out = []
    for k, run in enumerate(runs):
        if k < len(runs) - 1:
            pts = [(x, -y) for x, y in run] + [(x, y) for x, y in reversed(run)]
            close = 'Z'
        else:
            pts = [(x, -y) for x, y in reversed(run)] + [(x, y) for x, y in run]
            close = ''
        out.append('M' + 'L'.join(f'{ox + sx * x:.1f} {oy + sy * y:.1f}' for x, y in pts) + close)
    return out


# ---------------------------------------------------------------- mini figures (cover)
def mini_curve(base=0.0):
    oval, branch = ecurve(180, 78, 50, 19)
    return ('<svg viewBox="0 0 400 150" aria-hidden="true">'
            f'<path d="M4 78H396" class="ax a-fade" style="{D(base)}"/>'
            f'<path d="{oval}" class="ln a-draw" pathLength="1" style="--t:1.1s;{D(base + .1)};stroke-width:3px"/>'
            f'<path d="{branch}" class="ln a-draw" pathLength="1" style="--t:1.1s;{D(base + .5)};stroke-width:3px"/>'
            f'<circle cx="296" cy="43" r="8.5" class="dot a-pop" style="{D(base + 1.3)}"/>'
            '</svg>')


def mini_bars(base=0.0):
    o = ['<svg viewBox="0 0 400 150" aria-hidden="true">']
    for i, (v, c) in enumerate([(65, 'intl'), (64, 'intl'), (62, 'intl'), (47, 'cn'), (47, 'cn')]):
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


def mini_layers(base=0.0):
    o = ['<svg viewBox="0 0 400 150" aria-hidden="true">']
    for i, (x, y) in enumerate(((40, 52), (84, 32), (128, 12))):
        o.append(f'<rect x="{x}" y="{y}" width="210" height="92" rx="12" class="box a-pop" style="{D(base + .15 + i * .15)};stroke-width:3px"/>')
    o.append(f'<circle cx="290" cy="58" r="13" class="dot a-pop" style="{D(base + .8)}"/>')
    o.append('</svg>')
    return ''.join(o)


def mini_team(base=0.0):
    o = ['<svg viewBox="0 0 400 150" aria-hidden="true">']
    people = [(60, 40), (60, 120), (150, 78), (330, 44), (330, 118)]
    for i, (x, y) in enumerate(people):
        o.append(f'<path d="M{x} {y}L240 80" class="ax a-draw" pathLength="1" style="--t:.5s;{D(base + .3 + i * .08)}"/>')
    for i, (x, y) in enumerate(people):
        o.append(f'<circle cx="{x}" cy="{y}" r="13" class="ring a-pop" style="{D(base + .1 + i * .08)};stroke-width:3px"/>')
    o.append(f'<circle cx="240" cy="80" r="17" class="dot a-pop" style="{D(base + .7)}"/>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- 0 cover
def s0():
    items = [
        (mini_curve(.9), '能力', 'AI 找到了密码学的弱点'),
        (mini_bars(1.1), '模型', '最新对比、GPT-6.3、Qwen-SVG'),
        (mini_layers(1.3), '应用', 'Nano Banana 3：图片只改一处'),
        (mini_loop('mloop0', 1.5), 'RSI', '让 AI 参与研发下一代 AI'),
    ]
    lis = ''.join(
        f'<li data-s="0"><i class="rule a-gx" style="--t:1s;{D(.5 + i * .15)}"></i>{svg}'
        f'<h3 class="a-fade" style="{D(.9 + i * .2)}">{h}</h3><p class="a-fade" style="{D(1.0 + i * .2)}">{p}</p></li>'
        for i, (svg, h, p) in enumerate(items))
    return f'''<section class="scene cover" id="s0" data-part="0" data-steps="0">
<h1 class="cv-title" data-s="0"><span class="a-rise">AI 最新前沿进展</span></h1>
<p class="cv-date a-fade" data-s="0" style="{D(.35)}">近两周：2026 年 11 月 30 日至 12 月 13 日</p>
<ol class="cv-toc">{lis}</ol>
<p class="cv-hint"><kbd>→</kbd>或<kbd>空格</kbd>下一步<kbd>←</kbd>上一步<kbd>↓</kbd>跳到下一屏<kbd>N</kbd>讲稿<kbd>F</kbd>全屏</p>
<aside class="notes"><p data-n="0">这次还是讲最近两周的 AI 进展，分四部分：能力、模型、应用，最后讲这两周最受关注的话题，RSI。</p></aside>
</section>'''


# ---------------------------------------------------------------- 1 cryptography
def s1():
    X = (12, 512, 1012)
    g = []
    # step 0: the models find a weakness
    g.append('<g data-s="0">')
    g.append(f'<path d="M{X[0]} 70H{X[1]}" class="ln a-draw" pathLength="1" style="--t:1s;stroke-width:3px"/>')
    g.append(f'<circle cx="{X[0]}" cy="70" r="10" class="dot a-pop"/>')
    g.append(T(0, 38, '10 月、11 月', 'tb a-fade', '', D(.1), '', 28))
    g.append(T(0, 122, 'AI 找到了弱点', 'tl a-fade', '', D(.2)))
    oval, branch = ecurve(150, 246, 50, 24)
    g.append(f'<path d="M0 246H330M150 152V340" class="ax a-fade" style="{D(.3)}"/>')
    g.append(f'<path d="{oval}" class="ln a-draw" pathLength="1" style="--t:1.2s;{D(.4)};stroke-width:3.5px"/>')
    g.append(f'<path d="{branch}" class="ln a-draw" pathLength="1" style="--t:1.2s;{D(.8)};stroke-width:3.5px"/>')
    g.append(T(346, 200, '椭圆曲线', 'tb a-fade', '', D(1.0), '', 22))
    g.append(T(346, 228, 'y² = x³ + ax + b', 't3 a-fade', '', D(1.0)))
    g.append(T(346, 262, '今天大部分网站', 't3 a-fade', '', D(1.1)))
    g.append(T(346, 286, '的加密在用它', 't3 a-fade', '', D(1.1)))
    g.append(f'<circle cx="262" cy="205" r="9" class="pulse intl"/><circle cx="262" cy="205" r="7" class="dot a-pop" style="{D(1.6)}"/>')
    g.append(T(0, 392, 'Anthropic、OpenAI 还没发布的模型，', 'tk a-fade', '', D(1.3), '', 23))
    g.append(T(0, 424, '各自独立发现了现有密码的数学弱点', 'tk a-fade', '', D(1.3), '', 23))
    g.append(T(0, 470, '纽约时报：涉及的是椭圆曲线密码', 't2 a-fade', '', D(1.5)))
    g.append('</g>')
    # step 1: the NSA advisory
    g.append('<g data-s="1">')
    g.append(f'<path d="M{X[1]} 70H{X[2]}" class="ln a-draw" pathLength="1" style="--t:1s;stroke-width:3px"/>')
    g.append(f'<circle cx="{X[1]}" cy="70" r="10" class="dot a-pop"/>')
    g.append(T(500, 38, '12 月 2 日', 'tb a-fade', '', D(.1), '', 28))
    g.append(T(500, 122, '美国国家安全局发通告', 'tl a-fade', '', D(.2)))
    g.append(T(500, 216, '“立即”', 'tn a-fade', '', D(.4), '', 66))
    g.append(T(716, 188, '加速迁移到', 'tb a-fade', '', D(.6), '', 25))
    g.append(T(716, 220, '后量子密码', 'tb a-fade', '', D(.6), '', 25))
    names = ['Amazon', 'Anthropic', 'Apple', 'Cloudflare', 'Google', 'Meta', 'Microsoft', 'OpenAI', 'Oracle']
    for i, nm in enumerate(names):
        x = 500 + (i % 3) * 150
        y = 290 + (i // 3) * 44
        g.append(f'<g class="a-pop" style="{D(1.0 + i * .06)}"><rect x="{x}" y="{y}" width="140" height="34" rx="8" class="cell"/>'
                 + T(x + 70, y + 23, nm, 't3 tk', 'm') + '</g>')
    g.append(T(500, 454, '九家公司当天联合声明：尽快迁移', 'tk a-fade', '', D(1.6), '', 22))
    g.append(T(500, 492, '官方评估：目前不构成立即而广泛的威胁', 't2 a-fade', '', D(1.8)))
    g.append('</g>')
    # step 2: browsers move
    g.append('<g data-s="2">')
    g.append(f'<path d="M{X[2]} 70H1410" class="ln a-draw" pathLength="1" style="--t:.9s;stroke-width:3px"/>' + tri(1436, 70, 'r', 12, 'dot', .8))
    g.append(f'<circle cx="{X[2]}" cy="70" r="10" class="dot a-pop"/>')
    g.append(T(1000, 38, '2027 年 3 月 15 日', 'tb a-fade', '', D(.1), '', 28))
    g.append(T(1000, 122, 'Chrome 开始不认旧证书', 'tl a-fade', '', D(.2)))
    for i in range(100):
        r, c = divmod(i, 10)
        hit = (i * 7 + 3) % 4 == 0
        cls = 'dot' if hit else 'wash2'
        dl = .4 + (i % 10) * .03 + r * .03 + (.6 if hit else 0)
        g.append(f'<rect x="{1000 + c * 26}" y="{160 + r * 26}" width="20" height="20" rx="4" class="{cls} a-pop" style="{D(dl)}"/>')
    g.append(f'<text x="1284" y="248" class="a-fade" style="{D(1.4)}"><tspan class="tn" style="font-size:64px" data-count="25" data-dur="1100" data-delay="1200">25</tspan>'
             '<tspan dx="4" style="font-size:30px;font-weight:600">%</tspan></text>')
    g.append(T(1284, 284, '受信任的网站', 't3 a-fade', '', D(1.5)))
    g.append(T(1284, 308, '证书链要换', 't3 a-fade', '', D(1.5)))
    g.append(T(1000, 462, '链上有 P-256 密钥的证书机构，不再受信任', 'tk a-fade', '', D(1.6), '', 21))
    g.append(T(1000, 500, 'Cloudflare 把全面切换从 2029 年提前到 2027 年', 't2 a-fade', '', D(1.8)))
    g.append('</g>')
    return scene('s1', 1, 2, 'AI 找到了密码学的数学弱点',
                 '',
                 ''.join(g),
                 '来源：九家公司的联合声明；密码工程师 Filippo Valsorda 的解读；Chrome 安全团队；纽约时报。',
                 [(0, '第一部分，能力。上次讲 AI 证明了黎曼猜想，这两周，同样的数学能力落到了密码学上：Anthropic 和 OpenAI 还没发布的模型，各自发现了现有密码的数学弱点。据纽约时报，涉及的是椭圆曲线密码，今天大部分网站都在用。'),
                  (1, '12 月 2 日，美国国家安全局发通告，要求“立即”加速换成后量子密码，九家大公司联合声明支持。官方评估是，目前还不构成立即而广泛的威胁。'),
                  (2, '但动作已经开始：Chrome 宣布，明年 3 月 15 日起不再信任用这类密钥的证书机构，大约四分之一的网站证书链要换。')],
                 '三步：10 月、11 月，AI 找到了椭圆曲线密码的数学弱点；12 月 2 日，美国国家安全局要求立即加速迁移到后量子密码，九家公司联合声明支持；2027 年 3 月 15 日起 Chrome 不再信任这类证书机构，约 25% 的受信任证书链受影响。')


# ---------------------------------------------------------------- 2 comparison chart with expandable vendor line-ups
VENDORS = [
    ('anthropic', 'Anthropic', ('Claude Fable 5.2', 'Anthropic，11-09 发布，作参照', 'intl', 65, 26.54, 41.9, '闭源', 'r-top', False),
     [('Claude Opus 5.5', '9-22', 59, 10.04, 24.9), ('Claude Sonnet 5.5', '9-28', 55, 10.02, 32.3), ('Claude Haiku 5.5', '10-07', 37, 1.87, 14.6)]),
    ('openai', 'OpenAI', ('GPT-6.3 Astra', 'OpenAI，12-11', 'intl', 64, 6.13, 13.0, '闭源', 'r-top', True),
     [('GPT-6.2 Sol', '11-17', 57, 1.01, 10.9), ('GPT-6.1 Terra', '10-26', 51, 0.96, 15.6), ('GPT-6 Luna', '9-22', 28, 0.20, 8.3)]),
    ('google', 'Google', ('Gemini 4 Neon', 'Google，11-18', 'intl', 62, 6.44, 20.7, '闭源', 'r-top', False),
     [('Gemini 4 Carbon', '10-28', 60, 7.76, 27.1), ('Gemini 4 Hydrogen', '11-12', 54, 3.16, 13.7), ('Gemini 4 Argon', '9-30', 51, 7.06, 33.0)]),
    ('minimax', 'MiniMax', ('MiniMax M4', 'MiniMax，12-03', 'cn', 47, 1.74, 32.8, '权重还没有放出', 'r-cn', True), []),
    ('kimi', '月之暗面', ('Kimi K3.1 Pro', '月之暗面，10-23 发布，作参照', 'cn', 47, 3.68, 41.5, '开放权重', 'r-cn', False), []),
    ('zhipu', '智谱', ('GLM-5.4', '智谱，12-02 开放 API', 'cn', 42, 5.08, 13.2, '权重还没有放出', 'r-cn', True), []),
    ('meta', 'Meta', ('Muse Ember 1.1', 'Meta，12-08，小模型', 'intl', 41, 0.08, 8.1, '闭源', 'r-oth', True), []),
    ('ali', '阿里', ('Qwen4-35B-A3B', '阿里，12-04 开源', 'cn', 25, 0.55, 29.4, '开源（Apache-2.0）', 'r-oth', True),
     [('Qwen4-Max', '11-16', 43, 3.27, 19.0)]),
]
ROW_H, XROW_H, ROW_TOP = 66, 40, 50


def bar(x, yc, w, h=20):
    w = max(w, 6)
    return f'M{x} {yc - h / 2:g}h{w - 4:.1f}q4 0 4 4v{h - 8}q0 4 -4 4h-{w - 4:.1f}z'


def s2():
    SX, SK, CX, CK = 380, 6.4, 990, 12.4
    g = ['<g class="chart">']
    g.append('<g data-s="0">')
    g.append(T(SX, 30, '综合评分', 't2 tk tb a-fade'))
    g.append(f'<path d="M{SX} 46V592" class="ax a-draw" pathLength="1" style="--t:.8s"/>')
    g.append(f'<g class="a-fade" style="{D(.3)}"><g class="intl"><rect x="26" y="15" width="16" height="16" rx="3" class="fc"/></g>' + T(50, 30, '国外', 't2')
             + '<g class="cn"><rect x="108" y="15" width="16" height="16" rx="3" class="fc"/></g>' + T(132, 30, '国内', 't2')
             + '<rect x="194" y="12" width="34" height="22" rx="11" class="dot"/>' + T(211, 29, '新', 'wt tb', 'm', '', '', 15)
             + T(236, 30, '这两周新上榜', 't2') + '</g>')
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append(T(CX, 30, '每个任务的平均花费（美元）', 't2 tk tb a-fade'))
    g.append(f'<path d="M{CX} 46V592" class="ax a-draw" pathLength="1" style="--t:.8s"/>')
    g.append('</g>')
    rows_tbl = []
    x47, x64, x65 = SX + 47 * SK, SX + 64 * SK, SX + 65 * SK
    top = ROW_TOP
    for i, (key, vname, (name, sub, reg, score, cost, mins, opn, cls, new), extras) in enumerate(VENDORS):
        yc = top + ROW_H / 2
        top += ROW_H
        tipx = f'{name}|{sub}|综合评分 {score}|每任务成本 {cost:.2f} 美元|每任务耗时 {mins} 分钟|{opn}'
        exp = ' exp' if extras else ''
        attrs = f' data-noadv role="button" aria-expanded="false" aria-label="{name}：展开 {vname} 的其他型号"' if extras else ''
        g.append(f'<g class="row main {cls} {reg}{exp}" data-v="{key}"{attrs} style="transform:translateY({yc:g}px)">')
        if extras:
            g.append(f'<path d="M5 -9l8 7l-8 7" class="chev a-fade" data-s="0" style="{D(.9 + i * .06)}"/>')
        g.append('<g data-s="0">' + T(26, -3, name, 'tb a-fade', '', D(.1 + i * .06)) + T(26, 17, sub, 't4 a-fade', '', D(.15 + i * .06)))
        if new:
            g.append(f'<g class="a-pop" style="{D(.5 + i * .06)}"><rect x="300" y="-22" width="34" height="22" rx="11" class="fc"/>'
                     + T(317, -5.5, '新', 'wt tb', 'm', '', '', 15) + '</g>')
        g.append('</g>')
        g.append(f'<path d="{bar(SX, 0, score * SK)}" class="fc a-gx" data-s="0" style="--t:1s;{D(.25 + i * .07)}"/>')
        g.append(T(SX + score * SK + 10, 8, str(score), 'tb a-fade', '', D(.85 + i * .07), ' data-s="0"', 26))
        g.append(f'<path d="{bar(CX, 0, cost * CK)}" class="fc a-gx" data-s="2" style="--t:1.1s;{D(.2 + i * .07)}"/>')
        g.append(T(CX + max(cost * CK, 6) + 10, 8, f'${cost:.2f}', 'tb a-fade', '', D(.8 + i * .07), ' data-s="2"', 26))
        if key == 'openai':
            g.append(T(x64 + 56, 7, '离第一差 1 分', 't2 tk a-fade', '', D(.3), ' data-s="1"'))
        if key == 'minimax':
            g.append(T(1110, 7, '花费不到 Kimi 的一半', 't2 tk a-fade', '', D(.5), ' data-s="3"'))
        if key == 'kimi':
            g.append('<g data-s="3">')
            g.append(f'<path d="M{x47:.1f} 22H{x65:.1f}M{x47:.1f} 16v12M{x64:.1f} 16v12M{x65:.1f} 16v12" class="ln2 a-draw" pathLength="1" style="--t:.8s;{D(.3)}"/>')
            g.append(T(x65 + 22, 2, '和第一梯队', 't2 tk tb a-fade', '', D(.7)) + T(x65 + 22, 28, '差 17、18 分', 't2 tk tb a-fade', '', D(.7)))
            g.append('</g>')
        if key == 'meta':
            g.append(T(1110, 7, '一个任务只要 8 美分', 't2 tk a-fade', '', D(.3), ' data-s="4"'))
        if key == 'ali':
            g.append(T(1110, 7, '开源，笔记本级的机器能跑', 't2 tk a-fade', '', D(.5), ' data-s="4"'))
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
    table = ('<div class="sr"><table><caption>最新模型对比（Artificial Analysis 榜单，2026-12-13）</caption>'
             '<tr><th>模型</th><th>公司和日期</th><th>综合评分</th><th>每任务成本（美元）</th><th>每任务耗时（分钟）</th><th>开放方式</th></tr>'
             + ''.join(rows_tbl) + '</table></div>')
    return scene('s2', 2, 4, '最新模型对比：评分和花费',
                 'Artificial Analysis 榜单，12 月 13 日',
                 ''.join(g),
                 '来源：Artificial Analysis 榜单，2026-12-13。',
                 [(0, '第二部分是模型，先看最新的对比。数据还是第三方的 Artificial Analysis 榜单，带“新”字的是这两周新上榜的。'),
                  (1, '第一梯队更挤了：Fable 5.2 是 65 分，12 月 11 日发布的 GPT-6.3 Astra 64 分，Gemini 4 Neon 62 分。'),
                  (2, '花费差得很远：同一个任务，Fable 要 26.5 美元，另外两个 6 美元出头。'),
                  (3, '国内，MiniMax 的 M4 追平 Kimi，并列第一，47 分，花费不到一半；和第一梯队还差 17、18 分。'),
                  (4, '便宜的和开源的也在变强：Meta 的小模型 41 分，一个任务 8 美分；阿里开源的 Qwen4-35B，笔记本级的机器就能跑。')],
                 '条形图：八个模型的综合评分和完成一个任务的平均花费，可以展开同一家的其他型号。详细数字见随后的表格。', table)


# ---------------------------------------------------------------- 3 GPT-6.3 Astra
def s3():
    g = []
    items = [
        ('一个月后的修正版', ['“请原谅我们上一个模型。” Sam Altman', '订阅用量是上一代的 3 倍，API 价格不变']),
        ('会看、会听', ['声音和视频直接当输入，不再靠转文字、抽帧', '能听出语气和背景声，看出静帧里看不到的动作']),
        ('持续模式：一个请求，连干 24 小时', ['数学研究难题：67.3% 升到 78.5%', '给 AI 硬件写 kernel：60.8% 升到 76.5%']),
        ('要打的折扣', ['幻觉率 64%，比上一代高 5 个点', '爆款案例多出自内部人，没有人独立复现过']),
    ]
    for k, (title, lines) in enumerate(items):
        y0 = 4 + k * 150
        g.append(f'<g data-s="{k}">')
        g.append(f'<circle cx="9" cy="{y0 + 20}" r="8" class="dot a-pop"/>')
        g.append(T(34, y0 + 30, title, 'tl a-fade', '', D(.1)))
        for j, ln in enumerate(lines):
            g.append(T(34, y0 + 66 + j * 31, ln, 't2 a-fade', '', D(.25 + j * .1)))
        g.append('</g>')
    # step 0, right: OpenAI's own comparison on one coding benchmark
    g.append('<g data-s="0" data-e="1">')
    g.append(T(660, 30, 'OpenAI 自己的对比：一项编程测试（Terminal-Bench 4.1）', 't2 tk tb a-fade', '', D(.3)))
    g.append(T(880, 78, '得分', 't3 a-fade', '', D(.4)) + T(1150, 78, '每个任务的花费', 't3 a-fade', '', D(.4)))
    rows = [('GPT-6.3 Astra', 67.3, 4.40, 'dot'), ('Claude Fable 5.2', 65.8, 49.98, 'dot3'), ('Gemini 4 Neon', 61.2, 5.82, 'dot3')]
    for i, (nm, sc, co, cls) in enumerate(rows):
        y = 124 + i * 70
        dl = .5 + i * .15
        g.append(T(660, y + 8, nm, ('tb' if i == 0 else 'tk') + ' a-fade', '', D(dl), '', 23))
        g.append(f'<path d="{bar(880, y, sc * 2.9, 22)}" class="{cls} a-gx" style="--t:.9s;{D(dl)}"/>')
        g.append(T(880 + sc * 2.9 + 10, y + 8, f'{sc}%', 'tb a-fade', '', D(dl + .5), '', 23))
        g.append(f'<path d="{bar(1150, y, co * 4.4, 22)}" class="{cls} a-gx" style="--t:.9s;{D(dl + .2)}"/>')
        g.append(T(1150 + max(co * 4.4, 6) + 10, y + 8, f'${co:.2f}', 'tb a-fade', '', D(dl + .7), '', 23))
    g.append(T(660, 366, '分数比 Fable 5.2 高，花费约为它的十分之一', 'tl a-fade', '', D(1.4), '', 28))
    g.append('</g>')
    # step 1, right: captions under the tennis clip
    g.append('<g data-s="1" data-e="2">')
    g.append(T(640, 486, '官方案例：一段网球视频', 'tk a-fade', '', D(.4), '', 22))
    g.append(T(640, 518, '它听每一次击球声，看球和人的移动，重建出球的三维轨迹', 't2 a-fade', '', D(.5)))
    g.append(f'<path d="M640 566H1440" class="ax a-draw" pathLength="1" style="--t:.8s;{D(.6)}"/>')
    for i, (x, kind) in enumerate([(676, 1), (742, 0), (836, 1), (902, 0), (1010, 1), (1068, 0), (1166, 1), (1238, 0), (1330, 1), (1392, 0)]):
        g.append(f'<circle cx="{x}" cy="566" r="{8 if kind else 6}" class="{"dot" if kind else "ring"} a-pop" style="{D(.8 + i * .07)};stroke-width:2px"/>')
    g.append(f'<g class="a-fade" style="{D(1.5)}"><circle cx="648" cy="592" r="6" class="dot"/>' + T(662, 598, '击球声', 't4')
             + '<circle cx="738" cy="592" r="5" class="ring" style="stroke-width:2px"/>' + T(752, 598, '落地', 't4')
             + T(1440, 598, '声音时间轴', 't4', 'e') + '</g>')
    g.append('</g>')
    # step 2-3, right: captions under the racing clip
    g.append('<g data-s="2">')
    g.append(T(640, 486, '赛车游戏 Linea GT：8 辆车、8 条赛道、涂装、雨雪、分屏、回放', 'tk a-fade', '', D(.4), '', 22))
    g.append(T(640, 518, '作者说：只给了一个提示词，持续模式跑了 24 小时', 't2 a-fade', '', D(.5)))
    g.append('</g>')
    overlay = (ov(640, 0, 800, 450, video('tennis.mp4', True), 1, 2, attrs=' data-noadv data-sound')
               + ov(640, 0, 800, 450, video('lineagt.mp4'), 2))
    return scene('s3', 2, 3, 'GPT-6.3 Astra：会看、会听，能连干一天',
                 'OpenAI，12 月 11 日发布',
                 ''.join(g),
                 '来源：OpenAI 官方发布页；Artificial Analysis；赛车游戏来自 X 上 @skirano 的帖子。',
                 [(0, '重点看 GPT-6.3 Astra。上一代口碑两极，这是一个月后的修正版。官方的一项编程测试里，它分数比 Fable 高，花费是十分之一。'),
                  (1, '它有两个新能力。第一，会看会听：声音和视频直接当输入。这段网球视频，它靠听击球声、看球的移动，重建出了球的三维轨迹。'),
                  (2, '第二，持续模式：一个请求可以自己连干 24 小时。这个赛车游戏，作者说只给了一句提示词，它做了一整天。'),
                  (3, '也要打折扣：幻觉率 64%，比上一代还高；这些爆款案例多数出自内部人，还没有人独立复现。')],
                 '左侧四点：一个月后的修正版；会看、会听；持续模式，一个请求连干 24 小时；要打的折扣。右侧依次是：官方的编程测试对比，官方的网球视频案例，赛车游戏的片段。',
                 overlay=overlay)


# ---------------------------------------------------------------- 4 Qwen-SVG
def s4():
    g = []
    g.append('<g data-s="0">')
    g.append(T(0, 26, '画面和动作', 'tb a-fade') + T(134, 26, '路径、渐变，加上关键帧', 't3 a-fade', '', D(.1)))
    g.append(T(0, 356, '官方样例：蝴蝶', 't4 a-fade', '', D(.4)))
    g.append(T(560, 26, '文字', 'tb a-fade', '', D(.2)) + T(620, 26, '排版，或按笔顺写书法', 't3 a-fade', '', D(.3)))
    g.append(T(560, 356, '官方样例：《春晓》', 't4 a-fade', '', D(.5)))
    g.append(T(900, 26, '声音', 'tb a-fade', '', D(.4)) + T(960, 26, '也写成代码：一行存一小段时间里的几个频率', 't3 a-fade', '', D(.5)))
    g.append(f'<rect x="900" y="44" width="540" height="92" rx="10" class="wash a-fade" style="{D(.6)}"/>')
    mono = 'font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:19px'
    g.append(T(920, 82, '&lt;cosine at=&quot;9.536s&quot; gainOffsetDb=&quot;-20&quot;', 'tk a-fade', '', D(.7) + ';' + mono))
    g.append(T(920, 112, '        bins=&quot;50:-9&quot;/&gt;', 'tk a-fade', '', D(.7) + ';' + mono, ' xml:space="preserve"'))
    # a waveform assembled from a few cosines (schematic)
    pts = []
    for i in range(0, 541, 3):
        t = i / 540
        env = math.sin(math.pi * t) ** 0.6
        v = (math.cos(2 * math.pi * 9 * t) * .55 + math.cos(2 * math.pi * 23 * t + 1.1) * .3 + math.cos(2 * math.pi * 41 * t + .4) * .15) * env
        pts.append(f'{900 + i:.0f} {196 - v * 38:.1f}')
    g.append(f'<path d="M{"L".join(pts)}" class="ln2 a-draw" pathLength="1" style="--t:1.6s;{D(.9)};stroke-width:2px"/>')
    g.append(f'<text x="900" y="292" class="a-fade" style="{D(1.3)}"><tspan class="tn" data-count="107" data-dur="900" data-delay="1300">107</tspan>'
             '<tspan dx="8" class="t2 tk">行代码，还原出</tspan><tspan dx="8" class="tn" data-count="73168" data-dur="1300" data-delay="1500">73168</tspan>'
             '<tspan dx="8" class="t2 tk">个采样点</tspan></text>')
    g.append(T(900, 326, '文件里自带一小段解码程序，浏览器打开就能播', 't3 a-fade', '', D(1.5)))
    g.append('</g>')
    g.append('<g data-s="1">')
    g.append('<path d="M0 372H1440" class="hair a-fade"/>')
    g.append(T(440, 418, '合在一起：一个 SVG 文件', 'tl a-fade', '', D(.2)))
    g.append(T(440, 456, '角色和茶杯是画面，举杯是动作，台词是字幕，', 't2 tk a-fade', '', D(.35)))
    g.append(T(440, 487, '配音是声音。四样都在同一个文件里。', 't2 tk a-fade', '', D(.35)))
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append(T(980, 418, '它还是研究展示', 'tl a-fade'))
    for j, ln in enumerate(['没有放模型权重、接口和代码', '论文里没有评测分数，也没有和别家比', '官方自己说：SVG 的表达有限，是初步探索']):
        g.append(f'<circle cx="988" cy="{449 + j * 34}" r="4" class="dot3 a-fade" style="{D(.2 + j * .12)}"/>')
        g.append(T(1004, 456 + j * 34, ln, 't2 tk a-fade', '', D(.2 + j * .12)))
    g.append('</g>')
    overlay = (ov(0, 44, 520, 284.5, picture('butterfly.svg'), 0, cls='pic')
               + ov(560, 44, 280, 291.6, picture('spring.svg'), 0, cls='pic')
               + ov(0, 384, 384, 216, video('tea.mp4', True), 1, attrs=' data-noadv data-sound'))
    return scene('s4', 2, 2, 'Qwen-SVG：画面、动作、文字、声音，都写成代码',
                 '阿里 Qwen 团队，12 月 9 日发布的研究',
                 ''.join(g),
                 '来源：Qwen 官方博客、GitHub 仓库和论文。',
                 [(0, '另一个是阿里的 Qwen-SVG。现在的多模态模型输出像素和波形，人没法改局部。它让模型只写代码：画面是路径和渐变，动作是关键帧，文字能排版也能写书法，连声音也写成一行行数字。'),
                  (1, '这些能放进同一个文件：这段 4 秒的动画，角色、动作、字幕、配音，都在一个 SVG 里。'),
                  (2, '要说清楚，它还是研究展示，没有放模型，论文里也没有评测分数。')],
                 '上排三块：画面和动作（蝴蝶动画的样例）、文字（《春晓》书法的样例）、声音（一行代码的例子，107 行代码还原出 73168 个采样点）。下排：茶场景的视频，说明画面、动作、字幕、配音在同一个文件里；以及它是研究展示的三点说明。',
                 overlay=overlay)


# ---------------------------------------------------------------- 5 Nano Banana 3
def s5():
    g = []
    g.append('<g data-s="0">')
    g.append(T(0, 396, '一步一步改：只换背景，只换坐垫，只换外套', 'tl a-fade', '', D(.3), '', 27))
    g.append(T(0, 430, '左：上一版　右：Nano Banana 3', 't3 a-fade', '', D(.4)))
    g.append('</g>')
    g.append('<g data-s="1">')
    g.append(T(900, 396, '图里的字，直接改', 'tl a-fade', '', D(.3), '', 27))
    g.append(T(900, 430, 'SOAP 改成 SODA，泡沫和反光跟着变', 't3 a-fade', '', D(.4)))
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append('<path d="M0 462H1440" class="hair a-fade"/>')
    x = 0
    for i, (c, w) in enumerate((('把一张图拆成图层', 236), ('指定色号和字体', 212), ('透明背景', 140), ('Gemini 里免费', 196))):
        g.append(f'<g class="a-pop" style="{D(.15 + i * .1)}"><rect x="{x}" y="486" width="{w}" height="50" rx="25" class="box" style="stroke-width:2px"/>'
                 + T(x + w / 2, 519, c, 'tb', 'm', '', '', 22) + '</g>')
        x += w + 16
    g.append(T(1440, 520, 'Adobe、Figma 当天接入', 't2 tk a-fade', 'e', D(.6), '', 23))
    g.append('</g>')
    overlay = (ov(0, 0, 860, 349.7, video('nb3_edit.mp4'), 0)
               + ov(900, 0, 465, 348.8, video('nb3_text.mp4'), 1))
    return scene('s5', 3, 2, 'Nano Banana 3：图片可以只改一处了',
                 'Google，12 月 8 日发布',
                 ''.join(g),
                 '来源：Google 官方博客，两段演示也来自官方博客。',
                 [(0, '第三部分，应用。Google 12 月 8 日发布了 Nano Banana 3。以前用 AI 生成图片，想改一处就得整张重来。现在可以一步一步改：只换背景，只换坐垫，只换外套，其余不动。'),
                  (1, '图里的文字也能直接改，泡沫和反光会跟着变。'),
                  (2, '它还能把一张图拆成图层、出透明背景，在 Gemini 里免费用，Adobe 和 Figma 当天就接入了。它和刚才的 Qwen-SVG 是同一个方向：AI 生成的东西，变得可以改了。')],
                 '左：同一张图一步一步改，只换背景、只换坐垫、只换外套，和上一版并排对比。右：把易拉罐上的 SOAP 改成 SODA。下：拆图层、指定色号和字体、透明背景，Gemini 里免费。',
                 overlay=overlay)


# ---------------------------------------------------------------- 6 what RSI is
def s6():
    g = []
    # step 0: the hook
    g.append('<g data-s="0">')
    g.append(T(0, 32, '11 月 30 日，两家头部实验室同一天宣布：给自己限速', 'tl a-fade'))
    g.append(T(0, 86, 'Anthropic', 'tb a-fade', '', D(.3)) + T(132, 86, '下一代模型的训练，推迟至少六周', 't2 tk a-fade', '', D(.35), '', 24))
    g.append(T(760, 86, 'OpenAI', 'tb a-fade', '', D(.5)) + T(858, 86, '提议给超级智能设一个上限', 't2 tk a-fade', '', D(.55), '', 24))
    g.append('</g>')
    # step 1: the loop
    AX, BX, BY, W, H = 30, 410, 316, 230, 92
    ca, cb = AX + W / 2, BX + W / 2
    g.append('<g data-s="1">')
    g.append('<path d="M0 124H1440" class="hair a-fade"/>')
    g.append(T(0, 178, '它们限的是同一件事：RSI，递归自我改进', 'tl a-fade', '', D(.1)))
    g.append(f'<rect x="{AX}" y="{BY}" width="{W}" height="{H}" rx="16" class="box a-fade" style="{D(.3)}"/>' + T(ca, BY + 56, '这一代 AI', 'tb a-fade', 'm', D(.3), '', 28))
    g.append(f'<rect x="{BX}" y="{BY}" width="{W}" height="{H}" rx="16" class="box a-fade" style="{D(.7)}"/>' + T(cb, BY + 56, '下一代 AI', 'tb a-fade', 'm', D(.7), '', 28))
    top = f'M{ca} {BY}C{ca} {BY - 86} {cb} {BY - 86} {cb} {BY - 14}'
    bot = f'M{cb} {BY + H}C{cb} {BY + H + 86} {ca} {BY + H + 86} {ca} {BY + H + 14}'
    g.append(f'<path d="{top}" class="ln a-draw" pathLength="1" style="--t:.7s;{D(.4)};stroke-width:3.5px"/>' + tri(cb, BY - 2, 'd', 9, 'dot', 1.0))
    g.append(f'<path d="{bot}" class="ln a-draw" pathLength="1" style="--t:.7s;{D(1.1)};stroke-width:3.5px"/>' + tri(ca, BY + H + 2, 'u', 9, 'dot', 1.7))
    g.append(T((ca + cb) / 2, BY - 82, '参与研发', 'tb a-fade', 'm', D(.6)))
    g.append(T((ca + cb) / 2, BY + H + 100, '更强了，再来一轮', 'tb a-fade', 'm', D(1.3)))
    loop = (f'M{ca} {BY}C{ca} {BY - 86} {cb} {BY - 86} {cb} {BY}V{BY + H}'
            f'C{cb} {BY + H + 86} {ca} {BY + H + 86} {ca} {BY + H}V{BY}')
    g.append(f'<path id="rsiloop" d="{loop}" class="trk"/>')
    g.append('<circle r="9" class="dot run" data-run="#rsiloop" data-cycle="2600" data-dur="2600" data-wait="2200"/>')
    g.append('</g>')
    # step 2: three levels
    g.append('<g data-s="2">')
    g.append('<path d="M720 150V594" class="hair a-fade"/>')
    g.append(T(770, 250, '走到哪一级了', 't2 a-fade', '', D(.1), '', 23))
    levels = [('当工具', '帮人补全代码', '', ''),
              ('当帮手', '人出主意，AI 写代码、跑实验', '现在', 'dot'),
              ('自己造下一代', '不用人参与，也叫“完全 RSI”', '还没到', 'ring')]
    for i, (a, b, tag, cls) in enumerate(levels):
        y = 316 + i * 100
        dl = .25 + i * .3
        if i == 1:
            g.append(f'<rect x="752" y="{y - 46}" width="688" height="88" rx="14" class="wash a-fade" style="{D(dl)}"/>')
        g.append(f'<circle cx="790" cy="{y - 8}" r="19" class="{"dot" if i == 1 else "ring"} a-pop" style="{D(dl)}"/>'
                 + T(790, y, str(i + 1), ('wt ' if i == 1 else '') + 'tb a-fade', 'm', D(dl), '', 22))
        g.append(T(826, y - 6, a, 'tb a-fade', '', D(dl + .05), '', 27) + T(826, y + 26, b, 't2 a-fade', '', D(dl + .1)))
        if tag:
            w = 96 if len(tag) == 3 else 72
            fill = 'dot' if cls == 'dot' else 'ring'
            g.append(f'<g class="a-pop" style="{D(dl + .3)}"><rect x="{1424 - w}" y="{y - 26}" width="{w}" height="38" rx="19" class="{fill}" style="stroke-width:2px"/>'
                     + T(1424 - w / 2, y, tag, ('wt ' if cls == 'dot' else '') + 'tb', 'm', '', '', 20) + '</g>')
    g.append('</g>')
    return scene('s6', 4, 2, 'RSI：让 AI 参与研发下一代 AI',
                 '',
                 ''.join(g),
                 '来源：Anthropic CEO 的文章；OpenAI CEO 和总裁的文章。',
                 [(0, '第四部分，RSI。先说一件事：11 月 30 日，Anthropic 和 OpenAI 同一天宣布给自己限速。一家把下一代模型的训练推迟六周，一家提议给超级智能设上限。'),
                  (1, '它们限的是同一件事，叫 RSI，递归自我改进。意思很简单：让 AI 参与研发下一代 AI。模型越强，研发越快；研发越快，模型又更强，一圈一圈转起来。'),
                  (2, '它可以分三级。第一级，AI 当工具，帮人补全代码。第二级，AI 当帮手，人出主意，AI 写代码、跑实验，这是现在。第三级，AI 自己造下一代，不用人参与，这还没到。')],
                 '上：11 月 30 日，Anthropic 把下一代模型的训练推迟至少六周，OpenAI 提议给超级智能设上限。左下：循环图，这一代 AI 参与研发下一代 AI，更强了再来一轮。右下：三级，当工具、当帮手（现在）、自己造下一代（还没到）。')


# ---------------------------------------------------------------- 7 where RSI stands now
def s7():
    g = []
    stages = [('出主意', False), ('写代码', True), ('跑实验', True), ('判断结果，定方向', False)]
    BW, GAP, BY, BH = 300, 80, 20, 104
    g.append('<g data-s="0">')
    for i, (lab, ai) in enumerate(stages):
        x = i * (BW + GAP)
        dl = .1 + i * .2
        if ai:
            g.append(f'<rect x="{x}" y="{BY}" width="{BW}" height="{BH}" rx="16" class="dot a-fade" style="{D(dl)}"/>'
                     + T(x + BW / 2, BY + 64, lab, 'wt tb a-fade', 'm', D(dl), '', 30))
        else:
            g.append(f'<rect x="{x + 1.5}" y="{BY + 1.5}" width="{BW - 3}" height="{BH - 3}" rx="16" class="box a-fade" style="{D(dl)}"/>'
                     + T(x + BW / 2, BY + 64, lab, 'tb a-fade', 'm', D(dl), '', 30))
        if i < 3:
            ax = x + BW
            g.append(f'<path d="M{ax + 10} {BY + BH / 2}H{ax + GAP - 20}" class="ln a-draw" pathLength="1" style="--t:.3s;{D(dl + .15)}"/>'
                     + tri(ax + GAP - 8, BY + BH / 2, 'r', 8, 'dot', dl + .3))
        g.append(T(x + BW / 2, BY + BH + 44, 'AI 在干' if ai else '还靠人', ('tb' if ai else 't2') + ' a-fade', 'm', D(dl + .4), '', 26 if ai else 24))
    g.append('</g>')
    # step 1: one number under each of the two stages the AI does
    g.append('<g data-s="1">')
    nums = [(1, '80', '% 以上', '的代码由 AI 写', 'Anthropic，今年 5 月'),
            (2, '79', '%', '的盯训练任务，不用人管', 'OpenAI，今年 10 月')]
    for k, (i, n, unit, what, who) in enumerate(nums):
        cx = i * (BW + GAP) + BW / 2
        dl = .1 + k * .4
        g.append(f'<text x="{cx}" y="262" text-anchor="middle" class="a-fade" style="{D(dl)}"><tspan class="tn" style="font-size:64px" data-count="{n}" data-dur="900" data-delay="{int(dl * 1000)}">{n}</tspan>'
                 f'<tspan dx="4" class="tb" style="font-size:28px">{unit}</tspan></text>')
        g.append(T(cx, 300, what, 'tk a-fade', 'm', D(dl + .2), '', 23))
        g.append(T(cx, 330, who, 't3 a-fade', 'm', D(dl + .3)))
    g.append('</g>')
    # step 2: the result
    g.append('<g data-s="2">')
    g.append('<path d="M0 372H1440" class="hair a-fade"/>')
    g.append(T(0, 424, '结果：研发变快了', 'tl a-fade', '', D(.1)))
    L = 420
    g.append(T(0, 487, '以前的一年', 't2 tk a-fade', '', D(.3), '', 23))
    g.append(f'<path d="{bar(170, 480, L, 30)}" class="dot3 a-gx" style="--t:.7s;{D(.4)}"/>')
    g.append(T(0, 547, '最近这一年', 't2 tk a-fade', '', D(.8), '', 23))
    g.append(f'<path d="{bar(170, 540, L * 2, 30)}" class="dot a-gx" style="--t:1.2s;{D(.9)}"/>')
    g.append(f'<path d="M{170 + L} 520V562" stroke="var(--paper)" stroke-width="3" class="a-fade" style="{D(2.0)}"/>')
    g.append(T(170 + L * 2 + 20, 549, '干了以前两年的活', 'tb a-fade', '', D(2.0), '', 28))
    g.append('</g>')
    return scene('s7', 4, 2, '现在的情况：执行的活，大部分交给了 AI',
                 '',
                 ''.join(g),
                 '来源：Anthropic、OpenAI 公开的内部数据；METR 的评估报告。',
                 [(0, '现在到了哪一步？把研发一个模型的过程分成四段：出主意、写代码、跑实验、判断结果。中间两段，大部分已经交给 AI 了，两头还靠人。'),
                  (1, 'Anthropic 说，它八成以上的代码是 AI 写的。OpenAI 说，盯训练任务这类活，AI 有 79% 不用人管。'),
                  (2, '效果是研发变快了。第三方机构进驻 Anthropic 看了内部数据，结论是：最近这一年，它干了以前两年的活。')],
                 '研发一个模型的四段：出主意、写代码、跑实验、判断结果定方向。中间两段 AI 在干：80% 以上的代码由 AI 写，79% 的盯训练任务不用人管；两头还靠人。结果：最近这一年干了以前两年的活。')


# ---------------------------------------------------------------- 8 why slow down
def s8():
    g = []
    g.append('<g data-s="0">')
    g.append(T(0, 32, '怕的是：两头也交给 AI，圈就闭合了', 'tl a-fade'))
    g.append(f'<path d="M40 392V70" class="ax a-draw" pathLength="1" style="--t:.6s;{D(.2)}"/><path d="M40 392H640" class="ax a-draw" pathLength="1" style="--t:.6s;{D(.2)}"/>')
    g.append(T(52, 88, '速度', 't3 a-fade', '', D(.3)) + T(640, 420, '时间', 't3 a-fade', 'e', D(.3)))
    g.append(f'<path d="M40 380C300 372 470 300 620 92L620 312L40 380Z" class="wash a-fade" style="{D(1.6)}"/>')
    g.append(f'<path d="M40 380L620 312" class="ln a-draw" pathLength="1" style="--t:.9s;{D(.5)};stroke:var(--intl);stroke-width:4px"/>')
    g.append(f'<path id="aifast" d="M40 380C300 372 470 300 620 92" class="ln a-draw" pathLength="1" style="--t:1.1s;{D(.9)};stroke-width:5px"/>')
    g.append('<circle r="8" class="dot run" data-run="#aifast" data-cycle="2800" data-dur="1700" data-hold="600" data-wait="2400" data-ease="in"/>')
    g.append(T(470, 150, 'AI 进步的速度', 'tb a-fade', 'e', D(1.5), '', 24))
    g.append(T(610, 356, '人检查它的速度', 'tb a-fade', 'e', D(1.2), 'fill:var(--intl)', 24))
    g.append('</g>')
    g.append('<g data-s="1">')
    g.append('<path d="M720 6V436" class="hair a-fade"/>')
    g.append(T(770, 32, 'Anthropic 现在的做法', 'tl a-fade'))
    rows = [('6 周', '推迟下一代模型的训练'),
            ('14 天', '新模型训练出来，等这么久再拿去研发下一代'),
            ('60 到 90 天', '建议立法规定的等待期')]
    for i, (n, what) in enumerate(rows):
        y = 118 + i * 104
        dl = .2 + i * .3
        g.append(T(770, y, n, 'tn a-fade', '', D(dl), '', 50))
        g.append(T(770, y + 36, what, 't2 tk a-fade', '', D(dl + .1), '', 22))
    g.append(T(770, 412, 'OpenAI：提议设上限；9 月暂停过最强模型的训练', 't2 a-fade', '', D(1.2)))
    g.append('</g>')
    g.append('<g data-s="2">')
    g.append('<path d="M0 452H1440" class="hair a-fade"/>')
    g.append(T(0, 492, 'Anthropic 自己的经济学家判断', 't2 a-fade', '', D(.1)))
    g.append(T(0, 530, '不限速的话，到 2028 年底，AI 超过最优秀的人，可能性过半', 'tb a-fade', '', D(.2), '', 25))
    g.append(T(770, 492, '也有人不信', 't2 a-fade', '', D(.5)))
    g.append(T(770, 530, 'Meta 的测试：最好的 AI 只有 3.4% 的研究任务达标', 'tb a-fade', '', D(.6), '', 25))
    g.append('</g>')
    g.append('<g data-s="3">' + T(0, 594, '以上是这两周的四个方面：能力、模型、应用、RSI。谢谢。', 'tl a-fade', '', D(.1)) + '</g>')
    return scene('s8', 4, 3, '为什么要限速：怕它快到人来不及检查',
                 '',
                 ''.join(g),
                 '来源：Anthropic CEO 的文章；Anthropic 经济学家的文章；Meta 的评测。',
                 [(0, '那为什么要限速？怕的是：如果两头也交给 AI，这个圈就闭合了。AI 进步的速度，可能超过人检查它的速度。'),
                  (1, '所以 Anthropic 做了两件事：下一代模型的训练推迟六周；新模型训练出来，先等 14 天，再拿去研发下一代。它还建议立法，把这个等待期定成 60 到 90 天。'),
                  (2, '往后会怎样？Anthropic 自己的经济学家判断：不限速的话，到 2028 年底，AI 在大多数脑力工作上超过最优秀的人，可能性过半。也有人不信：Meta 的一项测试里，最好的 AI 只有 3.4% 的研究任务达标。'),
                  (3, '以上就是这两周的四个方面。我的汇报就到这里。')],
                 '左：示意图，AI 进步的速度越来越快，人检查它的速度涨得慢，差距拉大。右：Anthropic 的做法，训练推迟 6 周，新模型先等 14 天，建议立法等 60 到 90 天。下：到 2028 年底 AI 超过最优秀的人的可能性过半；Meta 的测试里最好的 AI 只有 3.4% 的研究任务达标。')


# ---------------------------------------------------------------- assemble
def fonts_css():
    out = []
    for w, f in ((400, 'b500.woff2'), (600, 'b600.woff2')):
        b = base64.b64encode(open(os.path.join(ROOT, 'fonts', f), 'rb').read()).decode()
        out.append('@font-face{font-family:"Barlow SC";font-style:normal;font-weight:%d;font-display:block;'
                   'src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:U+0020-007E,U+00A0-00FF}' % (w, b))
    return '\n'.join(out)


def main():
    scenes = [s0(), s1(), s2(), s3(), s4(), s5(), s6(), s7(), s8()]
    css = rd(SRC, 'style.css').replace('/*FONTS*/', fonts_css())
    js = rd(SRC, 'app.js')
    body = f'''<div class="deck">
<main class="stage">
<nav class="rail" aria-label="进度"><div class="parts"><span data-p="1">能力</span><span data-p="2">模型</span><span data-p="3">应用</span><span data-p="4">RSI</span><i aria-hidden="true"></i></div><span class="pg"><span class="steps" aria-hidden="true"></span><span><b id="pgn">1</b> / <span id="pgt">{len(scenes)}</span></span></span></nav>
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
    print('standalone', OUT_STANDALONE, len(standalone.encode()) // 1024, 'KB', '(公开版，不含素材)' if PUBLIC else '(完整版，含素材)')
    print(f'{len(scenes)} screens, {steps} builds, {len(scenes) + steps - 1} presses; notes: {han} han characters')


if __name__ == '__main__':
    main()
