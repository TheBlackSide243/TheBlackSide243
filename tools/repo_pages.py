#!/usr/bin/env python3
"""Generates the animated SVGs for the README of each app repo, in the style of the profile.

Run:  python tools/repo_pages.py <folder with the repos checked out> [repo ...]
The scene of each hero is in repo_scenes.py.
Each repo gets docs/readme/: hero.svg (one per language of its READMEs), ticker.svg, rule.svg (where the README has a separator),
btn-download.svg, footer.svg and, where one README holds two languages, h-it.svg and h-en.svg.
Plain SVG with CSS/SMIL animation, as in build.py: no scripts, no external files.
"""
import math
import os
import random
import re
import sys
import xml.dom.minidom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B  # noqa: E402
import repo_scenes as SC  # noqa: E402

MONO, SANS, PINK, CYAN = B.MONO, B.SANS, B.PINK, B.CYAN
esc, rr = B.esc, B.rr

# The letters the profile sign did not need. Single stroke, cap height 100: (width, path).
GL = dict(B.GL)
GL.update({
    '0': (66, 'M33 0C13 0 3 18 3 50C3 82 13 100 33 100C53 100 63 82 63 50C63 18 53 0 33 0Z'),
    'P': (64, 'M0 100V0H38A26 26 0 0 1 38 52H0'),
    'R': (68, 'M0 100V0H38A25 25 0 0 1 38 50H0M34 50L68 100'),
    'O': (72, 'M36 0C14 0 2 20 2 50C2 80 14 100 36 100C58 100 70 80 70 50C70 20 58 0 36 0Z'),
    'Q': (72, 'M36 0C14 0 2 20 2 50C2 80 14 100 36 100C58 100 70 80 70 50C70 20 58 0 36 0ZM46 72L74 104'),
    'U': (68, 'M0 0V66A34 34 0 0 0 68 66V0'),
    'N': (70, 'M0 100V0L70 100V0'),
    'M': (84, 'M0 100V0L42 62L84 0V100'),
    'W': (96, 'M0 0L22 100L48 26L74 100L96 0'),
    'V': (74, 'M0 0L37 100L74 0'),
    'X': (70, 'M0 0L70 100M70 0L0 100'),
    'Y': (72, 'M0 0L36 52L72 0M36 52V100'),
    'F': (62, 'M62 0H0V100M0 50H48'),
    'G': (70, 'M68 20A35 35 0 0 0 0 35V65A35 35 0 0 0 70 65V52H40'),
})
SPACE, GAP = 46, 26


def mix(a, b, t):
    """A colour between two hex colours."""
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}' for i in (0, 2, 4))


def save(folder, name, svg):
    svg = re.sub(r'\n\s*', '\n', svg).strip() + '\n'
    xml.dom.minidom.parseString(svg.encode('utf-8'))  # must be well-formed
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(f'  {name:22s}{len(svg) / 1024:6.1f} KB')


# --------------------------------------------------------------------------- hero

def sign(word):
    """The two halves of a name as neon tubes: 'SKI |APEX' lights 'SKI' and 'APEX' apart."""
    first = len(word.split('|')[0])
    plain = word.replace('|', '')
    xs, x = [], 0
    for ch in plain:
        xs.append(x)
        x += (SPACE if ch == ' ' else GL[ch][0] + GAP)
    total = x - GAP
    s = min(930 / total, .78)
    tw = total * s
    parts = ['', '']
    for i, ch in enumerate(plain):
        if ch != ' ':
            parts[0 if i < first else 1] += f'<path transform="translate({xs[i]},0)" d="{GL[ch][1]}"/>'
    return parts, s, (1200 - tw) / 2, 46 + (78 - 100 * s) / 2, total + 140


def icon_tile(cfg, folder):
    """The icon of the app where the homepage has the picture: in front of the sun."""
    acc = cfg['acc']
    size, cx, cy = 124, 600, 290
    x, y, r = cx - size / 2, cy - size / 2, 28
    if cfg['icon'] == 'ios':
        s = open(os.path.join(folder, 'icon.svg'), encoding='utf-8').read()
        s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
        s = re.sub(r'<\?xml.*?\?>', '', s)
        vb = re.search(r'viewBox="([^"]+)"', s).group(1)
        inner = re.search(r'<svg[^>]*>(.*)</svg>', s, flags=re.S).group(1)
        for i in set(re.findall(r'id="([^"]+)"', inner)):
            inner = inner.replace(f'id="{i}"', f'id="i-{i}"').replace(f'url(#{i})', f'url(#i-{i})')
            inner = inner.replace(f'href="#{i}"', f'href="#i-{i}"')
        art = f'<g clip-path="url(#icc)"><svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}">{inner}</svg></g>'
    else:
        k = size / 60
        art = (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}" fill="url(#icbg)"/>'
               f'<path transform="translate({x},{y}) scale({k:.4f})" d="{cfg["icon"]}" fill="none" stroke="{acc}" '
               f'stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
    defs = (f'<clipPath id="icc"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}"/></clipPath>'
            f'<linearGradient id="icbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1e3c"/><stop offset="1" stop-color="#0b0d1c"/></linearGradient>')
    body = f'''<g>
      <rect x="{x - 9}" y="{y - 9}" width="{size + 18}" height="{size + 18}" rx="{r + 9}" fill="#05040c" opacity=".55"/>
      <rect x="{x - 4}" y="{y - 4}" width="{size + 8}" height="{size + 8}" rx="{r + 4}" fill="none" stroke="{acc}" stroke-width="7" opacity=".55" filter="url(#b6)"/>
      {art}
      <rect x="{x + .75}" y="{y + .75}" width="{size - 1.5}" height="{size - 1.5}" rx="{r - .75}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.5"/>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="5s" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"/>
    </g>'''
    return defs, body


def typed_lines(phrases, cursor):
    cw, n, CY = 12.6, len(phrases), 4.5 * len(phrases)
    typed = clips = ''
    for i, p in enumerate(phrases):
        wpx = len(p) * cw
        x0 = 600 - wpx / 2
        a, b = i / n, (i + 1) / n
        pts = [(a, 0), (a + .30 / n, wpx), (b - .16 / n, wpx), (b - .03 / n, 0)]
        if a > 0:
            pts = [(0, 0)] + pts
        pts += [(1, 0)]
        kts = ';'.join(f'{t:.4f}' for t, _ in pts)
        wv = ';'.join(f'{v:.1f}' for _, v in pts)
        cv = ';'.join(f'{x0 + v + 5:.1f}' for _, v in pts)
        op = [(0, 1 if a == 0 else 0)] + ([(a, 1)] if a > 0 else []) + ([(b, 0)] if b < 1 else [])
        opv = ';'.join(str(v) for _, v in op)
        opk = ';'.join(f'{t:.4f}' for t, _ in op)
        clips += (f'<clipPath id="tc{i}"><rect x="{x0:.1f}" y="140" height="34" width="0">'
                  f'<animate attributeName="width" dur="{CY}s" repeatCount="indefinite" values="{wv}" keyTimes="{kts}"/></rect></clipPath>')
        typed += (f'<g opacity="{op[0][1]}"><animate attributeName="opacity" dur="{CY}s" repeatCount="indefinite" calcMode="discrete" '
                  f'values="{opv}" keyTimes="{opk}"/>'
                  f'<text x="{x0:.1f}" y="164" font-family="{MONO}" font-size="21" fill="#dfe4ff" textLength="{wpx:.1f}" '
                  f'clip-path="url(#tc{i})">{esc(p)}</text>'
                  f'<rect class="cur" y="146" width="11" height="24" fill="{cursor}" x="{x0 + 5:.1f}">'
                  f'<animate attributeName="x" dur="{CY}s" repeatCount="indefinite" values="{cv}" keyTimes="{kts}"/></rect></g>')
    return clips, typed


CAR = '''
    <g transform="translate(600,532) scale(.86)">
      <ellipse cx="0" cy="3" rx="165" ry="14" fill="#ff1f4b" opacity=".3" filter="url(#b10)"/>
      <ellipse cx="0" cy="0" rx="128" ry="7" fill="#000" opacity=".8" filter="url(#b3)"/>
      <g>
        <rect x="-113" y="-27" width="26" height="27" rx="6" fill="#020206"/>
        <rect x="87" y="-27" width="26" height="27" rx="6" fill="#020206"/>
        <ellipse cx="-99" cy="-82" rx="10" ry="5.5" fill="#0b0a18"/>
        <ellipse cx="99" cy="-82" rx="10" ry="5.5" fill="#0b0a18"/>
        <path d="M-108 -12L-112 -38Q-113 -62 -100 -68L-84 -74Q-74 -102 -62 -106Q0 -114 62 -106Q74 -102 84 -74L100 -68Q113 -62 112 -38L108 -12Z" fill="url(#carb)"/>
        <path d="M-72 -76Q-64 -98 -55 -100Q0 -106 55 -100Q64 -98 72 -76Z" fill="url(#carw)"/>
        <path d="M-100 -68L-84 -74Q-74 -102 -62 -106Q0 -114 62 -106Q74 -102 84 -74L100 -68" fill="none" stroke="url(#rim)" stroke-width="1.8" stroke-linejoin="round"/>
        <g fill="#ff1f4b" filter="url(#b6)">
          <rect x="-108" y="-62" width="58" height="11" rx="5.5"/><rect x="50" y="-62" width="58" height="11" rx="5.5"/>
          <rect x="-50" y="-58" width="100" height="3"/>
        </g>
        <rect x="-107" y="-61" width="56" height="9" rx="4.5" fill="#ff2a4f"/>
        <rect x="51" y="-61" width="56" height="9" rx="4.5" fill="#ff2a4f"/>
        <rect x="-101" y="-58.5" width="44" height="2.6" rx="1.3" fill="#ffd9df"/>
        <rect x="57" y="-58.5" width="44" height="2.6" rx="1.3" fill="#ffd9df"/>
        <rect x="-51" y="-57.6" width="102" height="2.2" fill="#ff4a68" opacity=".85"/>
        <rect x="-22" y="-45" width="44" height="13" rx="2" fill="#c9cede" opacity=".85"/>
        <rect x="-76" y="-23" width="152" height="11" rx="3" fill="#020208"/>
        <circle cx="-52" cy="-17.5" r="4.2" fill="#15151f" stroke="#3a3a4a"/>
        <circle cx="52" cy="-17.5" r="4.2" fill="#15151f" stroke="#3a3a4a"/>
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -1.3;0 0" dur=".46s" repeatCount="indefinite"/>
      </g>
    </g>'''


def hero(folder, out, name, cfg, phrases, label):
    W, H, HZ = 1200, 540, 360
    acc, acc2 = cfg['acc'], cfg['acc2']
    rnd = random.Random(sum(map(ord, cfg['sign'])))
    stars = ''.join(
        f'<circle class="st s{i % 4}" cx="{rnd.uniform(8, 1192):.0f}" cy="{rnd.uniform(6, 335):.0f}" '
        f'r="{rnd.choice([.7, .9, 1.1, 1.4, 1.7])}"/>' for i in range(90))
    (gA, gB), s, tx, ty, glow = sign(cfg['sign'])  # glow: a blur region wide enough for a short word

    bars = ''
    for k in range(6):
        y0, y1 = 292 + k * 14, 292 + (k + 1) * 14
        h0, h1 = 1.5 + k * 1.7, 1.5 + (k + 1) * 1.7
        bars += (f'<rect x="480" width="240" y="{y0}" height="{h0:.1f}" fill="#000">'
                 f'<animate attributeName="y" from="{y0}" to="{y1}" dur="1.8s" repeatCount="indefinite"/>'
                 f'<animate attributeName="height" from="{h0:.1f}" to="{h1:.1f}" dur="1.8s" repeatCount="indefinite"/></rect>')

    vlines = ''.join(f'<line x1="600" y1="{HZ}" x2="{600 + i * 105}" y2="{H}"/>' for i in range(-18, 19))
    f = [0, .0411, .0909, .189, .3617, .6552, 1]
    kt = '0;.3;.5;.7;.85;.95;1'
    ys = ';'.join(f'{HZ + (H - HZ) * v:.1f}' for v in f)
    hs = ';'.join(f'{.5 + 2.4 * v:.2f}' for v in f)
    N, D = 14, 4.2
    hlines = ''
    for i in range(N):
        b = f'-{i * D / N:.2f}s'
        hlines += (f'<rect x="0" width="{W}" y="{HZ}" height="1">'
                   f'<animate attributeName="y" values="{ys}" keyTimes="{kt}" dur="{D}s" begin="{b}" repeatCount="indefinite"/>'
                   f'<animate attributeName="height" values="{hs}" keyTimes="{kt}" dur="{D}s" begin="{b}" repeatCount="indefinite"/></rect>')

    clips, typed = typed_lines(phrases, acc2)
    icon_defs, icon = icon_tile(cfg, folder)

    sc = SC.SCENES[cfg.get('scene', 'road')](cfg, folder)
    grid = (f'<g stroke="{sc["grid"]}" stroke-width="1.3" opacity=".55">{vlines}</g>' if sc['vl'] else '') \
        + f'<g fill="{sc["grid"]}" opacity=".7">{hlines}</g>'
    near = f'''  <path d="M0 {HZ}V318L50 300L110 246L150 272L205 214L262 280L300 266L352 318L400 336L455 {HZ}Z" fill="url(#mt)"/>
  <path d="M745 {HZ}L800 338L850 300L905 262L940 284L1010 196L1062 262L1100 244L1150 292L1200 306V{HZ}Z" fill="url(#mt)"/>
  <g fill="url(#face)">
    <path d="M205 214L262 280L250 {HZ}H200Z"/><path d="M110 246L150 272L146 {HZ}H106Z"/><path d="M300 266L352 318L400 336L455 {HZ}H300Z"/>
    <path d="M1010 196L940 284L952 {HZ}H1016Z"/><path d="M905 262L850 300L800 338L745 {HZ}H900Z"/><path d="M1100 244L1062 262L1070 {HZ}H1104Z"/>
  </g>
  <g fill="none" stroke="url(#ridge)" stroke-linejoin="round">
    <g stroke-width="5" opacity=".5" filter="url(#b2)">
      <path d="M0 318L50 300L110 246L150 272L205 214L262 280L300 266L352 318L400 336L455 {HZ}"/>
      <path d="M745 {HZ}L800 338L850 300L905 262L940 284L1010 196L1062 262L1100 244L1150 292L1200 306"/>
    </g>
    <g stroke-width="1.7">
      <path d="M0 318L50 300L110 246L150 272L205 214L262 280L300 266L352 318L400 336L455 {HZ}"/>
      <path d="M745 {HZ}L800 338L850 300L905 262L940 284L1010 196L1062 262L1100 244L1150 292L1200 306"/>
    </g>
  </g>
''' if sc['mountains'] else ''
    road = f'''    <path d="M597 {HZ}H603L850 {H}H350Z" fill="#05040c" opacity=".86"/>
    <path d="M588 {HZ}H612L700 {H}H500Z" fill="url(#refl)"/>
    <g stroke="{acc}" stroke-linecap="round">
      <path d="M598 {HZ}L350 {H}M602 {HZ}L850 {H}" stroke-width="7" opacity=".16"/>
      <path d="M598 {HZ}L350 {H}M602 {HZ}L850 {H}" stroke-width="2.2"/>
    </g>
''' if sc['road'] else ''

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#03040c"/><stop offset=".5" stop-color="#0b0a24"/><stop offset=".82" stop-color="#27104c"/><stop offset="1" stop-color="#6a1a6c"/>
  </linearGradient>
  <linearGradient id="gnd" x1="0" y1="{HZ}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{sc['gnd'][0]}"/><stop offset="1" stop-color="{sc['gnd'][1]}"/>
  </linearGradient>
  <linearGradient id="fade" x1="0" y1="{HZ}" x2="0" y2="{HZ + 60}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{sc['gnd'][0]}"/><stop offset="1" stop-color="{sc['gnd'][0]}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="sun" x1="0" y1="190" x2="0" y2="400" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fff27a"/><stop offset=".45" stop-color="#ff9a3c"/><stop offset="1" stop-color="#ff2d95"/>
  </linearGradient>
  <radialGradient id="halo" cx="600" cy="320" r="330" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ff2d95" stop-opacity=".55"/><stop offset=".5" stop-color="#b02bd0" stop-opacity=".16"/><stop offset="1" stop-color="#b02bd0" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="mt" x1="0" y1="190" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#13123a"/><stop offset="1" stop-color="#060610"/>
  </linearGradient>
  <linearGradient id="face" x1="0" y1="190" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ff5fb0" stop-opacity=".34"/><stop offset="1" stop-color="#ff5fb0" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="ridge" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="{acc}"/><stop offset=".5" stop-color="{acc2}"/><stop offset="1" stop-color="{acc}"/>
  </linearGradient>
  <linearGradient id="refl" x1="0" y1="{HZ}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ff8a5c" stop-opacity=".5"/><stop offset="1" stop-color="#ff2d95" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="carb" x1="0" y1="-114" x2="0" y2="-12" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#241a42"/><stop offset=".45" stop-color="#0d0b1c"/><stop offset="1" stop-color="#040409"/>
  </linearGradient>
  <linearGradient id="carw" x1="0" y1="-106" x2="0" y2="-76" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ff8a5c" stop-opacity=".55"/><stop offset="1" stop-color="#3a1a5c" stop-opacity=".9"/>
  </linearGradient>
  <linearGradient id="rim" x1="0" y1="-114" x2="0" y2="-66" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ffb37a"/><stop offset="1" stop-color="#ff4fa3" stop-opacity=".2"/>
  </linearGradient>
  <linearGradient id="shoot" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".16"/></pattern>
  <filter id="nb" filterUnits="userSpaceOnUse" x="-70" y="-70" width="{glow:.0f}" height="240"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="b3" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b6" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b10" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="b2" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>
  <mask id="sm" maskUnits="userSpaceOnUse" x="480" y="180" width="240" height="240"><circle cx="600" cy="300" r="110" fill="#fff"/>{bars}</mask>
  <clipPath id="r"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="gc"><rect y="{HZ}" width="{W}" height="{H - HZ}"/></clipPath>
  <g id="gA">{gA}</g><g id="gB">{gB}</g>
  {clips}
  {icon_defs}
  {sc['defs']}
  <style>{B.HERO_CSS}{sc['css']}</style>
</defs>
<g clip-path="url(#r)">
  <rect width="{W}" height="{HZ}" fill="url(#sky)"/>
  {stars}
  <g opacity="0">
    <rect x="-90" y="-1" width="90" height="2" rx="1" fill="url(#shoot)" transform="rotate(18)"/>
    <animateMotion id="ssm" begin="3s;ssm.end+11s" dur="1.1s" path="M250 30L560 131" fill="freeze"/>
    <animate attributeName="opacity" begin="ssm.begin" dur="1.1s" values="0;1;1;0" keyTimes="0;.15;.7;1"/>
  </g>
  <circle class="halo" cx="600" cy="320" r="330" fill="url(#halo)"/>
  <circle cx="600" cy="300" r="110" fill="url(#sun)" mask="url(#sm)"/>

  <path d="M0 {HZ}V300L60 262L120 290L190 236L250 278L300 256L360 300L420 318L470 340L520 352H700L760 330L820 300L870 270L930 292L990 240L1060 284L1120 250L1200 290V{HZ}Z" fill="#1d1247"/>
  {near}
  {sc['back']}

  <rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#gnd)"/>
  <g clip-path="url(#gc)">
    {grid}
    {road}
    {sc['floor']}
    <rect y="{HZ}" width="{W}" height="60" fill="url(#fade)"/>
  </g>
  <rect y="{HZ - 3}" width="{W}" height="6" fill="#ff7ad1" opacity=".7" filter="url(#b3)"/>
  <rect y="{HZ - .6}" width="{W}" height="1.2" fill="#ffd3f0" opacity=".8"/>
  {icon}
  {CAR if sc['car'] else ''}
  {sc['front']}

  <g transform="translate({tx:.1f},{ty:.1f}) scale({s:.4f})" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g class="tA">
      <use href="#gA" stroke="{acc}" stroke-width="22" opacity=".7" filter="url(#nb)"/>
      <use href="#gA" stroke="{acc}" stroke-width="9.5"/>
      <use href="#gA" stroke="{mix(acc, '#ffffff', .88)}" stroke-width="3.4"/>
    </g>
    <g class="tB">
      <use href="#gB" stroke="{acc2}" stroke-width="22" opacity=".75" filter="url(#nb)"/>
      <use href="#gB" stroke="{acc2}" stroke-width="9.5"/>
      <use href="#gB" stroke="{mix(acc2, '#ffffff', .88)}" stroke-width="3.4"/>
    </g>
  </g>
  {typed}

  <rect width="{W}" height="{H}" fill="url(#scan)"/>
  <rect width="{W}" height="{H}" fill="url(#vig)"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="21.5" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="1.5"/>
</svg>'''
    save(out, name, svg)


# --------------------------------------------------------------------------- strips

def ticker(out, items, acc, acc2):
    W, H = 1200, 50
    cw = 12.4
    seq, x = '', 0
    for i, t in enumerate(items):
        tw = len(t) * cw
        seq += (f'<text x="{x:.1f}" y="31" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(t)}</text>'
                f'<path d="M{x + tw + 23:.1f} 20l5 5l-5 5l-5 -5z" fill="{acc2 if i % 2 else acc}"/>')
        x += tw + 46
    per = x
    reps = max(2, math.ceil(W / per) + 1)  # a short list still has to fill the strip while it slides
    uses = ''.join(f'<use href="#seq" x="{k * per:.1f}"/>' for k in range(reps))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(' · '.join(items))}">
<defs>
  <linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mk"><rect width="{W}" height="{H}" fill="url(#m)"/></mask>
  <g id="seq" font-family="{MONO}" font-size="17" fill="#aeb6d6" letter-spacing="1">{seq}</g>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="#0a0b18"/>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".08" stroke-width="1.5"/>
<g mask="url(#mk)"><g>
  {uses}
  <animateTransform attributeName="transform" type="translate" from="0 0" to="{-per:.1f} 0" dur="{per / 62:.0f}s" repeatCount="indefinite"/>
</g></g>
</svg>'''
    save(out, 'ticker.svg', svg)


def header(out, fname, idx, title, note, acc, acc2):
    W, H = 1200, 64
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<defs>
  <linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{acc}"/><stop offset=".55" stop-color="{acc2}"/><stop offset="1" stop-color="{acc2}" stop-opacity="0"/></linearGradient>
  <linearGradient id="bg" x1="0" x2="1"><stop offset="0" stop-color="#10122a"/><stop offset="1" stop-color="#090a16"/></linearGradient>
  <clipPath id="c"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect y="{H - 3}" width="{W}" height="3" fill="url(#l)" opacity=".8"/>
  <rect y="{H - 3}" width="140" height="3" fill="#fff" opacity=".9">
    <animate attributeName="x" values="-140;{W}" dur="4.5s" repeatCount="indefinite"/>
  </rect>
</g>
<text x="24" y="40" font-family="{MONO}" font-size="17" fill="{acc2}" letter-spacing="2">{esc(idx)}</text>
<text x="70" y="42" font-family="{SANS}" font-size="29" font-weight="700" fill="#f4f6ff">{esc(title)}</text>
<text x="{W - 24}" y="40" text-anchor="end" font-family="{MONO}" font-size="15" fill="#7f88a8" letter-spacing="1">{esc(note)}</text>
</svg>'''
    save(out, fname, svg)


def rule(out, acc, acc2):
    """A thin line of light for above each section: the headings themselves stay text."""
    W, H = 1200, 8
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="">
<defs>
  <linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{acc}"/><stop offset=".55" stop-color="{acc2}"/><stop offset="1" stop-color="{acc2}" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect y="2.5" width="{W}" height="3" rx="1.5"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect y="2.5" width="{W}" height="3" fill="url(#l)" opacity=".8"/>
  <rect y="2.5" width="140" height="3" fill="#fff" opacity=".9">
    <animate attributeName="x" values="-140;{W}" dur="4.5s" repeatCount="indefinite"/>
  </rect>
</g>
</svg>'''
    save(out, 'rule.svg', svg)


def button(out, fname, text, acc, acc2, arrow='down'):
    W, H = 420, 84
    tw = len(text) * 15.2
    x0 = (W - tw - 44) / 2
    frame = rr(2, 2, W - 4, H - 4, 22)
    shape, move = (('M0 -12V10M-9 2L0 11L9 2', '0 -3;0 4;0 -3') if arrow == 'down'
                   else ('M-11 0H11M3 -9L12 0L3 9', '-3 0;4 0;-3 0'))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(text.title())}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14173a"/><stop offset="1" stop-color="#090a16"/></linearGradient>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{acc}"/><stop offset="1" stop-color="{acc2}"/></linearGradient>
  <radialGradient id="gl" cx="{W / 2}" cy="{H}" r="{W * .6}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{acc}" stop-opacity=".3"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>
  <clipPath id="c"><path d="{frame}"/></clipPath>
</defs>
<path d="{frame}" fill="url(#bg)"/>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#gl)"/></g>
<path d="{frame}" fill="none" stroke="url(#bd)" stroke-width="2"/>
<path d="{frame}" fill="none" stroke="#fff" stroke-width="2" stroke-opacity=".9" stroke-linecap="round" pathLength="1000" stroke-dasharray="70 930">
  <animate attributeName="stroke-dashoffset" from="1000" to="0" dur="5s" repeatCount="indefinite"/></path>
<text x="{x0:.1f}" y="51" font-family="{MONO}" font-size="22" font-weight="700" fill="#f4f6ff" letter-spacing="2.4" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(text)}</text>
<g transform="translate({x0 + tw + 30:.1f},43)"><path d="{shape}" fill="none" stroke="{acc}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
  <animateTransform attributeName="transform" type="translate" values="{move}" dur="1.4s" repeatCount="indefinite"/></path></g>
</svg>'''
    save(out, fname, svg)


def footer(out, acc, acc2):
    W, H = 1200, 84

    def wave(amp, per, ph, y0):
        return 'M' + 'L'.join(f'{x} {y0 + amp * math.sin((x / per) * 2 * math.pi + ph):.1f}' for x in range(0, W * 2 + 1, 12))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="">
<defs>
  <linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mk"><rect width="{W}" height="{H}" fill="url(#m)"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="#0a0b18"/>
<g mask="url(#mk)" fill="none" stroke-linecap="round">
  <g><path d="{wave(14, 300, 0, 42)}" stroke="{acc}" stroke-width="2.2"/>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-600 0" dur="6s" repeatCount="indefinite"/></g>
  <g><path d="{wave(10, 400, 1.3, 42)}" stroke="{acc2}" stroke-width="2.2" opacity=".85"/>
    <animateTransform attributeName="transform" type="translate" from="-800 0" to="0 0" dur="9s" repeatCount="indefinite"/></g>
  <g><path d="{wave(6, 200, 2.2, 42)}" stroke="#fff" stroke-width="1.2" opacity=".35"/>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-600 0" dur="4s" repeatCount="indefinite"/></g>
</g>
</svg>'''
    save(out, 'footer.svg', svg)


# --------------------------------------------------------------------------- the repos

# scene: the name of its scene in repo_scenes.py. sign: the name on the neon sign, '|' where the second colour starts. heroes: file name -> the
# lines that type themselves under it. both: one README holds Italian and English. buttons: the
# buttons under the hero as (file, text, arrow), one DOWNLOAD where nothing is said.
REPOS = {
    'skiapex-ios': dict(
        buttons=[('btn-testflight.svg', 'TESTFLIGHT', 'right'), ('btn-download.svg', 'DOWNLOAD', 'down')],
        sign='SKI |APEX', acc='#5CCFFF', acc2=PINK, icon='ios', scene='ski', both=True, rule=True,
        label='Ski Apex: il diario delle tue giornate sugli sci, per iPhone e Apple Watch',
        tech=['SWIFTUI', 'IPHONE', 'APPLE WATCH', 'GPS', 'BAROMETER', 'MAPKIT', 'WIDGETS', 'ICLOUD', 'OPENSTREETMAP', 'CLOUDFLARE WORKERS'],
        heroes={'hero.svg': ['> il diario delle tue giornate sugli sci', '> the diary of your days on skis', '> iPhone + Apple Watch']}),
    'TrackLap': dict(
        scene='track', sign='TRACK|LAP', acc='#22D3EE', acc2=PINK, icon='ios',
        label='TrackLap: cronometro da pista per iPhone, con ESP32 e GPS',
        tech=['SWIFTUI', 'IPHONE', 'ANDROID', 'ESP32', 'BLUETOOTH LE', '10 HZ GPS', 'LIVE DELTA', 'SECTORS', 'DRAG'],
        heroes={'hero-it.svg': ['> cronometro da pista per iPhone', '> giri, intermedi e delta in diretta', '> un GPS a 10 Hz su un ESP32'],
                'hero-en.svg': ['> track lap timer for iPhone', '> laps, sectors and a live delta', '> a 10 Hz GPS on any ESP32']}),
    'shadowwear-ios': dict(
        buttons=[('btn-testflight.svg', 'TESTFLIGHT', 'right'), ('btn-download.svg', 'DOWNLOAD', 'down')],
        scene='wear', sign='SHADOW|WEAR', acc='#FF7A2E', acc2=PINK, icon='ios', both=True,
        label="ShadowWear: il tuo armadio sull'iPhone",
        tech=['SWIFTUI', 'IPHONE', 'VISION', 'WEATHER', 'OUTFITS', 'PACKING LISTS', 'SELF-HOSTED SERVER', 'NODE.JS', 'DOCKER', 'OLLAMA'],
        heroes={'hero.svg': ["> il tuo armadio sull'iPhone", '> your wardrobe on your iPhone', '> outfit · meteo · valigia']}),
    'quaderno-appunti-ios': dict(
        buttons=[('btn-testflight.svg', 'TESTFLIGHT', 'right'), ('btn-download.svg', 'DOWNLOAD', 'down')],
        scene='notes', sign='QUADERNO |APPUNTI', acc='#FDE047', acc2=PINK, icon='ios',
        label='Quaderno Appunti: note a mano per iPhone e iPad',
        tech=['SWIFTUI', 'IPHONE', 'IPAD', 'APPLE PENCIL', 'PENCILKIT', 'PDF', 'ICLOUD DRIVE', 'HANDWRITING SEARCH'],
        heroes={'hero.svg': ['> note a mano per iPhone e iPad', '> Apple Pencil, quaderni e PDF', '> cerca dentro la tua scrittura']}),
    'mygarage-ios': dict(
        buttons=[('btn-testflight.svg', 'TESTFLIGHT', 'right'), ('btn-download.svg', 'DOWNLOAD', 'down')], scene='garage', sign='MY|GARAGE', acc='#FF4B2B', acc2='#FFBE2E', icon='ios', both=True,
        label='MyGarage: il garage in tasca',
        tech=['SWIFTUI', 'IPHONE', 'IPAD', 'SELF-HOSTED SERVER', 'NODE.JS', 'DOCKER', 'WEB'],
        heroes={'hero.svg': ['> il garage in tasca', '> the garage in your pocket', '> tagliandi · scadenze · spese']}),
    'perfoverlay-supreme': dict(
        scene='perf', sign='PERFOVERLAY |SUPREME', acc='#3DFFA2', acc2='#FFB020',
        icon='M14 44V32M24 44V22M34 44V36M44 44V16M10 48H50',
        label='PerfOverlay Supreme: overlay delle prestazioni per Windows 10/11',
        tech=['WINDOWS 10 / 11', 'C++', 'WIN32', 'ETW', 'FPS', 'FRAME TIME', '1% LOW', 'CPU', 'GPU', 'VRAM', 'TEMPERATURES', 'NO INJECTION'],
        heroes={'hero-it.svg': ['> overlay delle prestazioni per Windows', '> FPS, frame time, CPU, GPU, temperature', '> un solo exe, niente iniettato nei giochi'],
                'hero-en.svg': ['> performance overlay for Windows', '> FPS, frame time, CPU, GPU, temperatures', '> a single exe, nothing injected into games']}),
    'steamimporter': dict(
        scene='steam', sign='STEAM|IMPORTER', acc='#66C0F4', acc2='#9B8CFF',
        icon='M30 12V34M21 26L30 35L39 26M14 38V47H46V38',
        label='SteamImporter: add non-Steam apps and games to your Steam library',
        tech=['WINDOWS', 'POWERSHELL', 'STEAM', 'XBOX / UWP', 'EPIC', 'GOG', 'BATTLE.NET', 'UBISOFT', 'STEAMGRIDDB'],
        heroes={'hero-it.svg': ['> giochi non Steam nella tua libreria Steam', '> Xbox, Epic, GOG, Battle.net, Ubisoft', '> copertine incluse, annulli quando vuoi'],
                'hero-en.svg': ['> non-Steam games in your Steam library', '> Xbox, Epic, GOG, Battle.net, Ubisoft', '> artwork included, undo anytime']}),
    'decky-loader-windows': dict(
        rule=True, scene='decky', sign='DECKY |MANAGER', acc='#2DD4BF', acc2=PINK,
        icon='M23 11V21M37 11V21M17 21H43V29A13 13 0 0 1 17 29ZM30 42V50',
        label='Decky Manager: Decky Loader for Windows in one tiny exe',
        tech=['WINDOWS 10 / 11', 'C#', 'STEAM BIG PICTURE', 'DECKY LOADER', 'AUTO-UPDATE', '70 KB', 'EN / IT'],
        heroes={'hero-it.svg': ['> Decky Loader dentro Steam su Windows', '> lo installa, lo avvia e lo aggiorna', '> un exe minuscolo, zero dipendenze'],
                'hero-en.svg': ['> Decky Loader inside Steam on Windows', '> installs it, runs it, keeps it updated', '> one tiny exe, zero dependencies']}),
    'feather-repo': dict(
        scene='feather', sign='FEATHER |SOURCE', acc=CYAN, acc2=PINK, both=True, buttons=[],
        icon='M13 13H27V27H13ZM33 13H47V27H33ZM13 33H27V47H13ZM40 33V47M33 40H47',
        label='Le mie app per iPhone in una sorgente per Feather e AltStore',
        tech=['FEATHER', 'ALTSTORE', 'SKI APEX', 'TRACKLAP', 'SHADOWWEAR', 'QUADERNO APPUNTI'],
        heroes={'hero.svg': ['> le mie app per iPhone in una sorgente', '> my iPhone apps in one source', '> Feather · AltStore']}),
}


def build(root, repo):
    cfg = REPOS[repo]
    folder = os.path.join(root, repo)
    out = os.path.join(folder, 'docs', 'readme')
    print(repo)
    for name, phrases in cfg['heroes'].items():
        hero(folder, out, name, cfg, phrases, cfg['label'])
    ticker(out, cfg['tech'], cfg['acc'], cfg['acc2'])
    if cfg.get('rule'):
        rule(out, cfg['acc'], cfg['acc2'])
    for fname, text, arrow in cfg.get('buttons', [('btn-download.svg', 'DOWNLOAD', 'down')]):
        button(out, fname, text, cfg['acc'], cfg['acc2'], arrow)
    footer(out, cfg['acc'], cfg['acc2'])
    if cfg.get('both'):
        header(out, 'h-it.svg', 'IT', 'Italiano', 'LEGGI IN ITALIANO', cfg['acc'], cfg['acc2'])
        header(out, 'h-en.svg', 'EN', 'English', 'READ IN ENGLISH', cfg['acc'], cfg['acc2'])


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for r in (sys.argv[2:] or list(REPOS)):
        build(sys.argv[1], r)
