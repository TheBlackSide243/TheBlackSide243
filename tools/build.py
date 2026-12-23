#!/usr/bin/env python3
"""Generates the animated SVGs of the profile README into ../assets.

Run:  python tools/build.py
Everything is plain SVG with CSS/SMIL animation: no scripts, no external files,
so it works inside a GitHub README.
"""
import os
import random
import re
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets')
ICONS = os.path.join(ROOT, 'icons')
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,'SF Mono','Cascadia Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace"

CYAN, PINK = '#2fe6ff', '#ff4fa3'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def save(name, svg):
    svg = re.sub(r'\n\s*', '\n', svg).strip() + '\n'
    xml.dom.minidom.parseString(svg.encode('utf-8'))  # must be well-formed
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(f'{name:26s}{len(svg) / 1024:6.1f} KB')


def rr(x, y, w, h, r):
    """Rounded rectangle as a path (so pathLength and dashes behave everywhere)."""
    return (f'M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}'
            f'A{r} {r} 0 0 1 {x + w - r} {y + h}H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}'
            f'V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z')


def swap_text(x, y, vals, dur, attrs, begin='0s'):
    """Several texts in the same place, shown one after the other."""
    n, out = len(vals), ''
    for i, v in enumerate(vals):
        ops = ';'.join('1' if j == i else '0' for j in range(n))
        out += (f'<text x="{x}" y="{y}" {attrs} opacity="{1 if i == 0 else 0}">{esc(v)}'
                f'<animate attributeName="opacity" calcMode="discrete" values="{ops}" dur="{dur}s" '
                f'begin="{begin}" repeatCount="indefinite"/></text>')
    return out


def digit_strip(x, y, size, digits, dur, fill, cid, weight='400'):
    """One digit that steps through `digits`, like a mechanical counter."""
    lh = round(size * 1.4, 1)
    vals = ';'.join(f'0 {-i * lh:.1f}' for i in range(len(digits)))
    texts = ''.join(f'<text x="0" y="{i * lh:.1f}">{d}</text>' for i, d in enumerate(digits))
    return (f'<g transform="translate({x},{y})"><clipPath id="{cid}">'
            f'<rect x="-1" y="{-size * .86:.1f}" width="{size * .72:.1f}" height="{size * 1.12:.1f}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><g font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{fill}">'
            f'{texts}<animateTransform attributeName="transform" type="translate" calcMode="discrete" '
            f'values="{vals}" dur="{dur}s" repeatCount="indefinite"/></g></g></g>')


def chips_row(items, x0, y0, maxw, acc):
    out, x, y = '', x0, y0
    for t in items:
        tw = len(t) * 7.3
        w = tw + 24
        if x + w > x0 + maxw:
            x, y = x0, y + 34
        out += (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="26" rx="13" fill="#fff" fill-opacity=".05" '
                f'stroke="{acc}" stroke-opacity=".4"/>'
                f'<text x="{x + 12:.1f}" y="{y + 17.5}" font-family="{MONO}" font-size="12" fill="#cdd4ea" '
                f'textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(t)}</text>')
        x += w + 8
    return out


# --------------------------------------------------------------------------- hero

# Single-stroke capital letters, cap height 100: (width, path). Drawn as neon tubes.
GL = {
    'T': (70, 'M0 0H70M35 0V100'),
    'H': (70, 'M0 0V100M70 0V100M0 50H70'),
    'E': (66, 'M66 0H0V100H66M0 50H52'),
    'B': (70, 'M0 0V100M0 0H40A23 23 0 0 1 40 46H0M0 46H43A27 27 0 0 1 43 100H0'),
    'L': (60, 'M0 0V100H60'),
    'A': (74, 'M0 100L37 0L74 100M13 64H61'),
    'C': (68, 'M66 18A35 35 0 0 0 0 35V65A35 35 0 0 0 66 82'),
    'K': (68, 'M0 0V100M66 0L0 58M24 37L68 100'),
    'S': (66, 'M62 18C62 6 50 0 33 0C14 0 3 10 3 25C3 42 18 46 33 50C50 54 64 59 64 75C64 90 52 100 33 100C15 100 3 93 2 80'),
    'I': (0, 'M0 0V100'),
    'D': (70, 'M0 0H25A45 50 0 0 1 25 100H0Z'),
    '2': (66, 'M4 24C4 8 18 0 34 0C52 0 64 10 64 26C64 42 52 52 38 64L2 100H66'),
    '4': (72, 'M54 100V0L0 68H72'),
    '3': (66, 'M4 14C10 5 20 0 33 0C50 0 62 9 62 24C62 38 50 47 30 48C52 49 66 58 66 74C66 90 52 100 33 100C18 100 7 94 2 84'),
}

HERO_CSS = """
.st{fill:#dfe6ff;animation:tw 4.5s ease-in-out infinite}
.s1{animation-delay:-1.1s}.s2{animation-delay:-2.3s}.s3{animation-delay:-3.4s}
@keyframes tw{0%,100%{opacity:.15}50%{opacity:.95}}
.tA{animation:on 2.4s steps(1) 0s 1 both}
.tB{animation:on 2.4s steps(1) .7s 1 both,buzz 8s steps(1) 5s infinite}
@keyframes on{0%{opacity:0}8%{opacity:1}12%{opacity:.15}20%{opacity:1}26%{opacity:.35}34%{opacity:1}100%{opacity:1}}
@keyframes buzz{0%,100%{opacity:1}2%{opacity:.3}4%{opacity:1}6%{opacity:.55}8%{opacity:1}52%{opacity:1}53%{opacity:.4}55%{opacity:1}}
.cur{animation:bl .9s steps(2) infinite}
@keyframes bl{50%{opacity:0}}
.halo{animation:hl 6s ease-in-out infinite}
@keyframes hl{0%,100%{opacity:.8}50%{opacity:1}}
"""


def hero():
    W, H, HZ = 1200, 540, 360
    rnd = random.Random(243)
    stars = ''.join(
        f'<circle class="st s{i % 4}" cx="{rnd.uniform(8, 1192):.0f}" cy="{rnd.uniform(6, 335):.0f}" '
        f'r="{rnd.choice([.7, .9, 1.1, 1.4, 1.7])}"/>' for i in range(90))

    # --- neon sign
    word, gap = 'THEBLACKSIDE243', 26
    xs, x = [], 0
    for ch in word:
        xs.append(x)
        x += GL[ch][0] + gap
    total = x - gap
    tw = 930
    s = tw / total
    tx = (W - tw) / 2
    gA = ''.join(f'<path transform="translate({xs[i]},0)" d="{GL[c][1]}"/>' for i, c in enumerate(word) if i < 12)
    gB = ''.join(f'<path transform="translate({xs[i]},0)" d="{GL[c][1]}"/>' for i, c in enumerate(word) if i >= 12)

    # --- sun slits
    bars = ''
    for k in range(6):
        y0, y1 = 292 + k * 14, 292 + (k + 1) * 14
        h0, h1 = 1.5 + k * 1.7, 1.5 + (k + 1) * 1.7
        bars += (f'<rect x="480" width="240" y="{y0}" height="{h0:.1f}" fill="#000">'
                 f'<animate attributeName="y" from="{y0}" to="{y1}" dur="1.8s" repeatCount="indefinite"/>'
                 f'<animate attributeName="height" from="{h0:.1f}" to="{h1:.1f}" dur="1.8s" repeatCount="indefinite"/></rect>')

    # --- perspective grid
    vlines = ''.join(f'<line x1="600" y1="{HZ}" x2="{600 + i * 105}" y2="{H}"/>' for i in range(-18, 19))
    f = [0, .0411, .0909, .189, .3617, .6552, 1]  # 1/z perspective curve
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

    # --- typed tagline
    phrases = ['> apps for iPhone and Apple Watch', '> tools for Windows gaming', '> firmware for ESP32']
    cw, n, CY = 12.6, 3, 13.5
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
        clips += (f'<clipPath id="tc{i}"><rect x="{x0:.1f}" y="140" height="34" width="0">'
                  f'<animate attributeName="width" dur="{CY}s" repeatCount="indefinite" values="{wv}" keyTimes="{kts}"/></rect></clipPath>')
        typed += (f'<g opacity="{op[0][1]}"><animate attributeName="opacity" dur="{CY}s" repeatCount="indefinite" calcMode="discrete" '
                  f'values="{";".join(str(v) for _, v in op)}" keyTimes="{";".join(f"{t:.4f}" for t, _ in op)}"/>'
                  f'<text x="{x0:.1f}" y="164" font-family="{MONO}" font-size="21" fill="#dfe4ff" textLength="{wpx:.1f}" '
                  f'clip-path="url(#tc{i})">{esc(p)}</text>'
                  f'<rect class="cur" y="146" width="11" height="24" fill="{PINK}" x="{x0 + 5:.1f}">'
                  f'<animate attributeName="x" dur="{CY}s" repeatCount="indefinite" values="{cv}" keyTimes="{kts}"/></rect></g>')

    # --- chairlift cabins on the left mountain
    cabins = ''.join(
        f'<rect x="-3" y="1" width="6" height="5" rx="1" fill="#ffd98a"><animateMotion dur="10s" begin="-{k * 2.5}s" '
        f'repeatCount="indefinite" path="M118 348L203 220"/></rect>' for k in range(4))

    car = f'''
    <g transform="translate(600,530)">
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

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="TheBlackSide243: apps for iPhone and Apple Watch, tools for Windows gaming, firmware for ESP32">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="{HZ}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#03040c"/><stop offset=".5" stop-color="#0b0a24"/><stop offset=".82" stop-color="#27104c"/><stop offset="1" stop-color="#6a1a6c"/>
  </linearGradient>
  <linearGradient id="gnd" x1="0" y1="{HZ}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#17072e"/><stop offset="1" stop-color="#04030a"/>
  </linearGradient>
  <linearGradient id="fade" x1="0" y1="{HZ}" x2="0" y2="{HZ + 60}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#17072e"/><stop offset="1" stop-color="#17072e" stop-opacity="0"/>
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
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{CYAN}"/>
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
  <filter id="nb" x="-5%" y="-70%" width="110%" height="240%"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="b3" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b6" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="b10" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="b2" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter>
  <mask id="sm" maskUnits="userSpaceOnUse" x="480" y="180" width="240" height="240"><circle cx="600" cy="300" r="110" fill="#fff"/>{bars}</mask>
  <clipPath id="r"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="gc"><rect y="{HZ}" width="{W}" height="{H - HZ}"/></clipPath>
  <g id="gA">{gA}</g><g id="gB">{gB}</g>
  {clips}
  <style>{HERO_CSS}</style>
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
  <path d="M0 {HZ}V318L50 300L110 246L150 272L205 214L262 280L300 266L352 318L400 336L455 {HZ}Z" fill="url(#mt)"/>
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

  <path d="M118 348L203 220" stroke="#fff" stroke-opacity=".3" stroke-width="1"/>
  {cabins}

  <path id="skirun" d="M1010 198C1000 216 1030 228 1016 248C1004 266 1042 278 1024 300C1012 318 1048 332 1034 358" fill="none" stroke="#d9f7ff" stroke-width="1.6" stroke-dasharray="3 4" stroke-linecap="round" opacity=".85"/>
  <circle cx="1010" cy="196" r="4" fill="none" stroke="{CYAN}" stroke-width="1.5">
    <animate attributeName="r" values="3;11" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="1010" cy="196" r="2.6" fill="{CYAN}"/>
  <circle r="3" fill="#fff"><animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#skirun"/></animateMotion></circle>

  <rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#gnd)"/>
  <g clip-path="url(#gc)">
    <g stroke="#ff3df0" stroke-width="1.3" opacity=".55">{vlines}</g>
    <g fill="#ff3df0" opacity=".7">{hlines}</g>
    <path d="M597 {HZ}H603L850 {H}H350Z" fill="#05040c" opacity=".86"/>
    <path d="M588 {HZ}H612L700 {H}H500Z" fill="url(#refl)"/>
    <g stroke="{CYAN}" stroke-linecap="round">
      <path d="M598 {HZ}L350 {H}M602 {HZ}L850 {H}" stroke-width="7" opacity=".16"/>
      <path d="M598 {HZ}L350 {H}M602 {HZ}L850 {H}" stroke-width="2.2"/>
    </g>
    <rect y="{HZ}" width="{W}" height="60" fill="url(#fade)"/>
  </g>
  <rect y="{HZ - 3}" width="{W}" height="6" fill="#ff7ad1" opacity=".7" filter="url(#b3)"/>
  <rect y="{HZ - .6}" width="{W}" height="1.2" fill="#ffd3f0" opacity=".8"/>
  {car}

  <g transform="translate({tx:.1f},46) scale({s:.4f})" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g class="tA">
      <use href="#gA" stroke="#12c8ff" stroke-width="22" opacity=".7" filter="url(#nb)"/>
      <use href="#gA" stroke="{CYAN}" stroke-width="9.5"/>
      <use href="#gA" stroke="#f3ffff" stroke-width="3.4"/>
    </g>
    <g class="tB">
      <use href="#gB" stroke="#ff2f92" stroke-width="22" opacity=".75" filter="url(#nb)"/>
      <use href="#gB" stroke="{PINK}" stroke-width="9.5"/>
      <use href="#gB" stroke="#fff3f8" stroke-width="3.4"/>
    </g>
  </g>
  {typed}

  <rect width="{W}" height="{H}" fill="url(#scan)"/>
  <rect width="{W}" height="{H}" fill="url(#vig)"/>
</g>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="21.5" fill="none" stroke="#fff" stroke-opacity=".1" stroke-width="1.5"/>
</svg>'''
    save('hero.svg', svg)


# --------------------------------------------------------------------------- strips

def ticker():
    W, H = 1200, 50
    items = ['SWIFT', 'SWIFTUI', 'WATCHOS', 'PENCILKIT', 'C++', 'WIN32', 'ETW', 'C#', 'POWERSHELL', 'ESP32',
             'BLUETOOTH LE', '10 HZ GPS', 'CLOUDFLARE WORKERS', 'SELF-HOSTED']
    cw = 12.4
    seq, x = '', 0
    for i, t in enumerate(items):
        tw = len(t) * cw
        seq += (f'<text x="{x:.1f}" y="31" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(t)}</text>'
                f'<path d="M{x + tw + 23:.1f} 20l5 5l-5 5l-5 -5z" fill="{PINK if i % 2 else CYAN}"/>')
        x += tw + 46
    per = x
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(' · '.join(items))}">
<defs>
  <linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mk"><rect width="{W}" height="{H}" fill="url(#m)"/></mask>
  <g id="seq" font-family="{MONO}" font-size="17" fill="#aeb6d6" letter-spacing="1">{seq}</g>
</defs>
<rect width="{W}" height="{H}" rx="14" fill="#0a0b18"/>
<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".08" stroke-width="1.5"/>
<g mask="url(#mk)"><g>
  <use href="#seq"/><use href="#seq" x="{per:.1f}"/>
  <animateTransform attributeName="transform" type="translate" from="0 0" to="{-per:.1f} 0" dur="34s" repeatCount="indefinite"/>
</g></g>
</svg>'''
    save('ticker.svg', svg)


def header(fname, idx, title, note):
    W, H = 1200, 64
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<defs>
  <linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="{PINK}"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>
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
<text x="24" y="40" font-family="{MONO}" font-size="17" fill="{PINK}" letter-spacing="2">{idx}</text>
<text x="70" y="42" font-family="{SANS}" font-size="29" font-weight="700" fill="#f4f6ff">{esc(title)}</text>
<text x="{W - 24}" y="40" text-anchor="end" font-family="{MONO}" font-size="15" fill="#7f88a8" letter-spacing="1">{esc(note)}</text>
</svg>'''
    save(fname, svg)


def footer():
    W, H = 1200, 84
    import math
    def wave(amp, per, ph, y0):
        pts = []
        for x in range(0, W * 2 + 1, 12):
            pts.append(f'{x} {y0 + amp * math.sin((x / per) * 2 * math.pi + ph):.1f}')
        return 'M' + 'L'.join(pts)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="">
<defs>
  <linearGradient id="m" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mk"><rect width="{W}" height="{H}" fill="url(#m)"/></mask>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="#0a0b18"/>
<g mask="url(#mk)" fill="none" stroke-linecap="round">
  <g><path d="{wave(14, 300, 0, 42)}" stroke="{CYAN}" stroke-width="2.2"/>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-600 0" dur="6s" repeatCount="indefinite"/></g>
  <g><path d="{wave(10, 400, 1.3, 42)}" stroke="{PINK}" stroke-width="2.2" opacity=".85"/>
    <animateTransform attributeName="transform" type="translate" from="-800 0" to="0 0" dur="9s" repeatCount="indefinite"/></g>
  <g><path d="{wave(6, 200, 2.2, 42)}" stroke="#fff" stroke-width="1.2" opacity=".35"/>
    <animateTransform attributeName="transform" type="translate" from="0 0" to="-600 0" dur="4s" repeatCount="indefinite"/></g>
</g>
</svg>'''
    save('footer.svg', svg)


# --------------------------------------------------------------------------- cards

def ios_icon(repo):
    s = open(os.path.join(ICONS, repo + '.svg'), encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<\?xml.*?\?>', '', s)
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    inner = re.search(r'<svg[^>]*>(.*)</svg>', s, flags=re.S).group(1)
    for i in set(re.findall(r'id="([^"]+)"', inner)):
        inner = inner.replace(f'id="{i}"', f'id="i-{i}"').replace(f'url(#{i})', f'url(#i-{i})')
        inner = inner.replace(f'href="#{i}"', f'href="#i-{i}"')
    return (f'<g clip-path="url(#x-ic)"><svg x="26" y="26" width="60" height="60" viewBox="{vb}">{inner}</svg></g>'
            f'<rect x="26.5" y="26.5" width="59" height="59" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".16"/>')


def glyph_icon(d, acc):
    return (f'<rect x="26" y="26" width="60" height="60" rx="14" fill="url(#x-icbg)"/>'
            f'<rect x="26.5" y="26.5" width="59" height="59" rx="13.5" fill="none" stroke="{acc}" stroke-opacity=".55"/>'
            f'<path transform="translate(26,26)" d="{d}" fill="none" stroke="{acc}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>')


def card(fname, w, acc, acc2, icon, title, tag, desc, viz, chips=None, beam=0.0, cta=None):
    h = 300
    wide = w > 600
    vx, vy, vw, vh = (566, 26, w - 592, 248) if wide else (26, 168, 508, 108)
    desc_svg = ''.join(
        f'<text x="26" y="{122 + i * 24}" font-family="{SANS}" font-size="17" fill="#aab2c8">{esc(t)}</text>'
        for i, t in enumerate(desc))
    chips_svg = chips_row(chips, 26, 174, 508, acc) if chips else ''
    cta_svg = ''
    if cta:
        tw = len(cta) * 8.6
        cta_svg = (f'<text x="26" y="268" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{acc}" letter-spacing="1.4" '
                   f'textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs">{esc(cta)}</text>'
                   f'<g transform="translate({36 + tw:.1f},263.5)"><path d="M0 0H18M11 -6L18 0L11 6" fill="none" stroke="{acc}" stroke-width="2.2" '
                   f'stroke-linecap="round" stroke-linejoin="round"><animateTransform attributeName="transform" type="translate" '
                   f'values="0 0;7 0;0 0" dur="1.4s" repeatCount="indefinite"/></path></g>')
    frame = rr(1, 1, w - 2, h - 2, 23)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}: {esc(' '.join(desc))}">
<defs>
  <linearGradient id="x-bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#12142c"/><stop offset="1" stop-color="#090a16"/></linearGradient>
  <radialGradient id="x-gl" cx="{w}" cy="0" r="{420 if not wide else 620}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{acc}" stop-opacity=".2"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient>
  <linearGradient id="x-bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{acc}" stop-opacity=".75"/><stop offset=".45" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="{acc2}" stop-opacity=".5"/></linearGradient>
  <linearGradient id="x-icbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1a1e3c"/><stop offset="1" stop-color="#0b0d1c"/></linearGradient>
  <pattern id="x-dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#fff" fill-opacity=".05"/></pattern>
  <clipPath id="x-card"><path d="{rr(0, 0, w, h, 24)}"/></clipPath>
  <clipPath id="x-viz"><rect width="{vw}" height="{vh}" rx="14"/></clipPath>
  <clipPath id="x-ic"><rect x="26" y="26" width="60" height="60" rx="14"/></clipPath>
</defs>
<g clip-path="url(#x-card)">
  <rect width="{w}" height="{h}" fill="url(#x-bg)"/>
  <rect width="{w}" height="{h}" fill="url(#x-dots)"/>
  <rect width="{w}" height="{h}" fill="url(#x-gl)"/>
</g>
<path d="{frame}" fill="none" stroke="url(#x-bd)" stroke-width="1.5"/>
<path d="{frame}" fill="none" stroke="{acc}" stroke-width="6" stroke-opacity=".22" stroke-linecap="round" pathLength="1000" stroke-dasharray="120 880">
  <animate attributeName="stroke-dashoffset" from="1000" to="0" dur="7s" begin="-{beam}s" repeatCount="indefinite"/></path>
<path d="{frame}" fill="none" stroke="#fff" stroke-width="1.8" stroke-opacity=".9" stroke-linecap="round" pathLength="1000" stroke-dasharray="60 940">
  <animate attributeName="stroke-dashoffset" from="970" to="-30" dur="7s" begin="-{beam}s" repeatCount="indefinite"/></path>
{icon}
<text x="102" y="55" font-family="{SANS}" font-size="28" font-weight="700" fill="#f5f7ff">{esc(title)}</text>
<text x="103" y="79" font-family="{MONO}" font-size="12.5" fill="{acc}" letter-spacing="1.6">{esc(tag)}</text>
{desc_svg}
{chips_svg}
{cta_svg}
<g transform="translate({vx},{vy})">
  <rect width="{vw}" height="{vh}" rx="14" fill="#060711"/>
  <g clip-path="url(#x-viz)">{viz}</g>
  <rect x=".5" y=".5" width="{vw - 1}" height="{vh - 1}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".08"/>
</g>
</svg>'''
    save(fname, svg)


def viz_ski(acc):
    rnd = random.Random(7)
    x, d = 14, 'M14 92'
    for _ in range(5):
        top = rnd.randint(16, 36)
        bot = rnd.randint(82, 96)
        x += 30
        d += f'L{x} {top}'
        dy = (bot - top) / 3
        for k in range(3):
            y1, y2 = top + dy * k, top + dy * (k + 1)
            d += f'C{x + 8} {y1:.0f} {x + 10} {y2:.0f} {x + 18} {y2:.0f}'
            x += 18
    snow = ''.join(
        f'<circle cx="{rnd.randint(8, 430)}" cy="0" r="{rnd.choice([1, 1.3, 1.6])}" fill="#fff" opacity=".55" '
        f'style="animation:fall {rnd.uniform(4, 8):.1f}s linear -{rnd.uniform(0, 8):.1f}s infinite"/>' for _ in range(16))
    return f'''
<defs><linearGradient id="v-a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{acc}" stop-opacity=".38"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient>
<style>@keyframes fall{{from{{transform:translateY(-6px)}}to{{transform:translateY(116px)}}}}</style></defs>
<g stroke="#fff" stroke-opacity=".06"><path d="M0 28H440M0 60H440M0 92H440"/></g>
{snow}
<g>
  <path d="{d}L{x} 108L14 108Z" fill="url(#v-a)" opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;.5;.7;1" dur="9s" repeatCount="indefinite"/></path>
  <path d="{d}" fill="none" stroke="{acc}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">
    <animate attributeName="stroke-dashoffset" values="1;0;0" keyTimes="0;.66;1" dur="9s" repeatCount="indefinite"/></path>
  <circle r="8" fill="{acc}" opacity=".3"><animateMotion dur="9s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.66;1" calcMode="linear" path="{d}"/></circle>
  <circle r="3.4" fill="#fff"><animateMotion dur="9s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.66;1" calcMode="linear" path="{d}"/></circle>
  <animate attributeName="opacity" values="1;1;0" keyTimes="0;.95;1" dur="9s" repeatCount="indefinite"/>
</g>
<path d="M444 10V98" stroke="#fff" stroke-opacity=".08"/>
<text x="496" y="28" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="#7f88a8" letter-spacing="1">TOP SPEED</text>
{swap_text(496, 66, ['64', '71', '78', '82', '75'], 9, f'text-anchor="end" font-family="{SANS}" font-size="34" font-weight="700" fill="#fff"')}
<text x="496" y="84" text-anchor="end" font-family="{MONO}" font-size="11" fill="{acc}">km/h</text>
'''


def viz_track(acc):
    tr = ('M75 86L40 84C18 83 14 52 34 44L86 26C104 20 112 34 124 40C140 48 150 20 176 18'
          'C208 16 222 44 204 58C192 67 170 60 160 72C150 86 130 89 110 88Z')
    sect = ''
    for i, (c, kt) in enumerate([('#b65cff', '0;.22;.333'), ('#32d74b', '0;.22;.667'), ('#ffd60a', None)]):
        x = 250 + i * 84
        anim = (f'<animate attributeName="opacity" calcMode="discrete" values="1;0;1" keyTimes="{kt}" dur="6s" repeatCount="indefinite"/>'
                if kt else '<animate attributeName="opacity" calcMode="discrete" values="1;0" keyTimes="0;.22" dur="6s" repeatCount="indefinite"/>')
        sect += (f'<rect x="{x}" y="76" width="78" height="9" rx="3" fill="#1b1e30"/>'
                 f'<rect x="{x}" y="76" width="78" height="9" rx="3" fill="{c}">{anim}</rect>'
                 f'<text x="{x}" y="100" font-family="{MONO}" font-size="9.5" fill="#7f88a8">S{i + 1}</text>')
    return f'''
<path d="{tr}" fill="none" stroke="#1d2036" stroke-width="10" stroke-linejoin="round"/>
<path d="{tr}" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="1" stroke-dasharray="3 5"/>
<path d="M75 79V93" stroke="#fff" stroke-width="2.4"/>
<path d="{tr}" fill="none" stroke="{acc}" stroke-width="3.2" stroke-linecap="round" pathLength="100" stroke-dasharray="16 84">
  <animate attributeName="stroke-dashoffset" from="16" to="-84" dur="6s" repeatCount="indefinite"/></path>
<circle r="8" fill="{acc}" opacity=".3"><animateMotion dur="6s" repeatCount="indefinite" path="{tr}"/></circle>
<circle r="3.8" fill="#fff"><animateMotion dur="6s" repeatCount="indefinite" path="{tr}"/></circle>
<circle cx="253" cy="18" r="3" fill="#ff453a"><animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>
<text x="262" y="22" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1">LAP 7 · LIVE</text>
<text x="250" y="60" font-family="{MONO}" font-size="30" fill="#fff" textLength="54" lengthAdjust="spacingAndGlyphs">1:2</text>
{digit_strip(304, 60, 30, '012345', 6, '#fff', 'd-s')}
<text x="322" y="60" font-family="{MONO}" font-size="30" fill="#fff">.</text>
{digit_strip(340, 60, 30, '0123456789', 1, '#fff', 'd-t')}
{digit_strip(358, 60, 30, '0369258147', .5, '#fff', 'd-h')}
<g><rect x="402" y="38" width="94" height="27" rx="7" fill="#32d74b" fill-opacity=".14" stroke="#32d74b" stroke-opacity=".7"/>
  <text x="449" y="57" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="700" fill="#32d74b">-0.214</text>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.22;.3;1" dur="6s" repeatCount="indefinite"/></g>
{sect}
'''


def viz_wear(acc):
    tee = 'M-13 -11L-6 -13Q0 -8 6 -13L13 -11L19 -4L13 0L11 -2V12H-11V-2L-13 0L-19 -4Z'
    pants = 'M-9 -13H9L12 13H3L0 -3L-3 13H-12Z'
    shoe = 'M-16 8V-4Q-10 -4 -6 -9L2 -1Q13 1 16 5V8Z'
    cols = [['#ece6d4', '#4a8fd6', '#d9534f', '#8d93a6', '#86b35f', '#e7b043'],
            ['#4a78b3', '#c2bba8', '#6a7084', '#9a6a48', '#35a596', '#d0d3dc'],
            ['#f4f4f4', '#e0605c', '#9aa0b3', '#e7b043', '#5a9ae6', '#86b35f']]
    P, n = 62, 6
    per = P * n
    rows = ''
    for r, (g, cs) in enumerate(zip([tee, pants, shoe], cols)):
        y = 5 + r * 34
        items = ''.join(
            f'<g transform="translate({k * P + 27},{y + 15})"><rect x="-27" y="-15" width="54" height="30" rx="9" fill="#11142a" '
            f'stroke="#fff" stroke-opacity=".07"/><path d="{g}" transform="scale(.9)" fill="{cs[k % n]}"/></g>'
            for k in range(n * 3))
        sign, base = (1, -per) if r == 1 else (-1, 0)
        vals, kts = [], []
        for j in range(n):
            vals += [base + sign * P * j] * 2
            kts += [j / n, j / n + .55 / n]
        vals.append(base + sign * per)
        kts.append(1)
        rows += (f'<g transform="translate(-83,0)"><g>{items}<animateTransform attributeName="transform" type="translate" '
                 f'calcMode="spline" keySplines="{";".join(["0 0 1 1", ".6 0 .2 1"] * n)}" '
                 f'values="{";".join(f"{v} 0" for v in vals)}" keyTimes="{";".join(f"{t:.4f}" for t in kts)}" '
                 f'dur="10s" begin="-{r * .9:.1f}s" repeatCount="indefinite"/></g></g>')
    return f'''
<defs>
  <linearGradient id="w-l" x1="0" x2="1"><stop offset="0" stop-color="#060711"/><stop offset=".35" stop-color="#060711" stop-opacity=".85"/><stop offset="1" stop-color="#060711" stop-opacity="0"/></linearGradient>
  <linearGradient id="w-r" x1="1" x2="0"><stop offset="0" stop-color="#060711"/><stop offset=".35" stop-color="#060711" stop-opacity=".85"/><stop offset="1" stop-color="#060711" stop-opacity="0"/></linearGradient>
</defs>
{rows}
<rect width="190" height="108" fill="url(#w-l)"/><rect x="318" width="190" height="108" fill="url(#w-r)"/>
<rect x="222" y="1.5" width="64" height="105" rx="13" fill="{acc}" fill-opacity=".07" stroke="{acc}" stroke-width="1.8">
  <animate attributeName="stroke-opacity" values="1;.45;1" dur="2.4s" repeatCount="indefinite"/></rect>
<g font-family="{MONO}" font-size="9.5" fill="#7f88a8" letter-spacing="1"><text x="14" y="23">TOP</text><text x="14" y="57">BOTTOM</text><text x="14" y="91">SHOES</text></g>
'''


def scribble(rnd, x, y, maxx):
    d = ''
    while x < maxx - 50:
        d += f'M{x:.0f} {y}'
        for _ in range(rnd.randint(2, 6)):
            t = rnd.choice('eeelnnaa')
            if t == 'e':
                d += 'c4 -1 10 -12 5 -12c-6 0 -5 12 5 12'
            elif t == 'l':
                d += 'c4 -2 11 -24 5 -24c-6 0 -5 24 5 24'
            elif t == 'n':
                d += 'c0 -8 2 -12 5 -12c4 0 5 6 5 12'
            else:
                d += 'c-1 -7 1 -11 5 -11c4 0 5 4 4 8c-1 3 -5 4 -6 0c1 2 4 4 7 3'
            x += 10
        d += 'q3 0 5 -3'
        x += 5 + rnd.randint(9, 14)
    return d


def viz_notes(acc):
    rnd = random.Random(11)
    d = scribble(rnd, 46, 33, 480) + scribble(rnd, 46, 63, 450) + scribble(rnd, 46, 93, 270)
    T = 11
    return f'''
<g stroke="#fff" stroke-opacity=".07"><path d="M0 38H508M0 68H508M0 98H508"/></g>
<path d="M34 0V108" stroke="#ff5d73" stroke-opacity=".45"/>
<g>
  <rect x="160" y="47" width="0" height="21" rx="3" fill="{acc}" fill-opacity=".32">
    <animate attributeName="width" values="0;0;128;128" keyTimes="0;.63;.70;1" dur="{T}s" repeatCount="indefinite"/></rect>
  <path d="{d}" fill="none" stroke="#eef1fa" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1">
    <animate attributeName="stroke-dashoffset" values="1;1;0;0" keyTimes="0;.02;.60;1" dur="{T}s" repeatCount="indefinite"/></path>
  <g opacity="0">
    <g transform="rotate(32)"><path d="M0 0L-3.2 -8H3.2Z" fill="#f1d9b5"/><path d="M0 0L-1.2 -3H1.2Z" fill="#222"/>
      <rect x="-3.2" y="-30" width="6.4" height="22" fill="{acc}"/><rect x="-3.2" y="-35" width="6.4" height="5" rx="1.5" fill="#ff8fa3"/></g>
    <animateMotion dur="{T}s" repeatCount="indefinite" keyPoints="0;0;1;1" keyTimes="0;.02;.60;1" calcMode="linear" path="{d}"/>
    <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.02;.60;.63;1" dur="{T}s" repeatCount="indefinite"/>
  </g>
  <g opacity="0">
    <rect x="372" y="8" width="124" height="24" rx="12" fill="#11142a" stroke="{acc}" stroke-opacity=".7"/>
    <circle cx="387" cy="19" r="4.2" fill="none" stroke="{acc}" stroke-width="1.6"/><path d="M390 22.2L393.5 25.7" stroke="{acc}" stroke-width="1.6" stroke-linecap="round"/>
    <text x="400" y="24" font-family="{MONO}" font-size="10.5" fill="#e9ecf5">found in ink</text>
    <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;.72;.76;1" dur="{T}s" repeatCount="indefinite"/>
  </g>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.94;.98;1" dur="{T}s" repeatCount="indefinite"/>
</g>
'''


def viz_perf(acc, acc2):
    rnd = random.Random(5)

    def hills(base, amp, per, n=10):
        ys = [base + rnd.uniform(-amp, amp) for _ in range(n)]
        pts = [f'{(i * per / n):.0f} {ys[i % n]:.0f}' for i in range(n * 3 + 1)]
        return 'M' + 'L'.join(pts) + f'V248H0Z'

    P = 252
    ft = []
    for i in range(43):
        y = 210 + rnd.uniform(-3, 3)
        if i in (9, 23, 24, 36):
            y -= rnd.uniform(12, 20)
        ft.append(y)
    ft[42] = ft[0]
    line = 'M' + 'L'.join(f'{k * 6} {ft[k % 42] if k % 42 else ft[0]:.1f}' for k in range(42 * 3 + 1))
    stars = ''.join(f'<circle cx="{rnd.randint(0, 534)}" cy="{rnd.randint(0, 120)}" r="1" fill="#fff" opacity="{rnd.uniform(.2, .7):.2f}"/>' for _ in range(26))
    lab = f'font-family="{MONO}" font-size="13.5"'
    return f'''
<defs>
  <linearGradient id="p-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#081326"/><stop offset=".7" stop-color="#1b1238"/><stop offset="1" stop-color="#3a1640"/></linearGradient>
  <clipPath id="p-g"><rect x="22" y="190" width="490" height="38"/></clipPath>
</defs>
<rect width="534" height="248" fill="url(#p-sky)"/>
{stars}
<g><path d="{hills(150, 18, 300)}" fill="#141c38"/><animateTransform attributeName="transform" type="translate" from="0 0" to="-300 0" dur="40s" repeatCount="indefinite"/></g>
<g><path d="{hills(184, 14, 320)}" fill="#0b1022"/><animateTransform attributeName="transform" type="translate" from="0 0" to="-320 0" dur="16s" repeatCount="indefinite"/></g>
<g stroke="#fff" stroke-opacity=".7" stroke-width="1.6" stroke-linecap="round"><path d="M360 96h-9M378 96h9M369 87v-9M369 105v9"/><circle cx="369" cy="96" r="1.4" fill="#fff"/></g>
<rect x="14" y="12" width="232" height="100" rx="9" fill="#000" fill-opacity=".6"/>
<g {lab}>
  <text x="26" y="34" fill="{acc2}">GPU</text><text x="70" y="34" fill="#fff">64°</text>{swap_text(112, 34, ['98%', '97%', '99%', '98%'], 2.4, f'{lab} fill="#fff"')}<text x="160" y="34" fill="#8fd3ff">7.9 GB</text>
  <text x="26" y="54" fill="{acc2}">CPU</text><text x="70" y="54" fill="#fff">58°</text>{swap_text(112, 54, ['41%', '38%', '44%', '40%', '43%'], 3, f'{lab} fill="#fff"')}<text x="160" y="54" fill="#8fd3ff">5.1 GHz</text>
  <text x="26" y="74" fill="{acc2}">RAM</text><text x="70" y="74" fill="#fff">14.2 GB</text>
  <text x="26" y="100" fill="{acc}">FPS</text>
</g>
{swap_text(70, 102, ['142', '144', '139', '141', '143', '138'], 3, f'font-family="{MONO}" font-size="25" font-weight="700" fill="{acc}"')}
{swap_text(136, 100, ['7.0 ms', '6.9 ms', '7.2 ms', '7.1 ms', '7.0 ms', '7.2 ms'], 3, f'font-family="{MONO}" font-size="12" fill="#b7bfd6"')}
<rect x="386" y="14" width="134" height="24" rx="12" fill="#000" fill-opacity=".5" stroke="{acc}" stroke-opacity=".5"/>
<circle cx="400" cy="26" r="3.2" fill="{acc}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="410" y="30" font-family="{MONO}" font-size="10.5" fill="#dfe6f5">ETW · no injection</text>
<rect x="14" y="168" width="506" height="66" rx="9" fill="#000" fill-opacity=".55"/>
<text x="24" y="184" font-family="{MONO}" font-size="9.5" fill="#7f88a8" letter-spacing="1">FRAMETIME</text>
<text x="510" y="184" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="#7f88a8">ms</text>
<g clip-path="url(#p-g)"><g transform="translate(22,0)"><g>
  <path d="{line}" fill="none" stroke="{acc}" stroke-width="1.8" stroke-linejoin="round"/>
  <animateTransform attributeName="transform" type="translate" from="0 0" to="-{P} 0" dur="5s" repeatCount="indefinite"/></g></g></g>
'''


def viz_steam(acc, acc2):
    rnd = random.Random(3)
    pills = ''
    for i, p in enumerate(['Xbox', 'Epic', 'GOG', 'Battle.net', 'Ubisoft', '.exe']):
        x, y = 10 + (i % 2) * 74, 9 + (i // 2) * 33
        pills += (f'<g><rect x="{x}" y="{y}" width="68" height="24" rx="12" fill="{acc}" fill-opacity=".09" stroke="{acc}" stroke-opacity=".5"/>'
                  f'<text x="{x + 34}" y="{y + 16}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="#d9ecfb">{p}</text>'
                  f'<animate attributeName="opacity" values=".5;1;.5" dur="3s" begin="-{i * .5}s" repeatCount="indefinite"/></g>')
    order = list(range(12))
    rnd.shuffle(order)
    tiles = ''
    for k, idx in enumerate(order):
        c, r = idx % 6, idx // 6
        x, y = 258 + c * 40, 13 + r * 44
        t = .08 + k * .052
        hue = (idx * 47 + 200) % 360
        tiles += (f'<rect x="{x}" y="{y}" width="32" height="38" rx="5" fill="none" stroke="#fff" stroke-opacity=".12" stroke-dasharray="3 3"/>'
                  f'<g opacity="0"><rect x="{x}" y="{y}" width="32" height="38" rx="5" fill="hsl({hue},62%,46%)"/>'
                  f'<rect x="{x}" y="{y}" width="32" height="19" rx="5" fill="#fff" fill-opacity=".16"/>'
                  f'<rect x="{x + 5}" y="{y + 28}" width="{rnd.randint(12, 22)}" height="3.5" rx="1.75" fill="#fff" fill-opacity=".8"/>'
                  f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{t:.3f};{t + .03:.3f};.92;.97;1" dur="10s" repeatCount="indefinite"/></g>'
                  f'<rect x="{x}" y="{y}" width="32" height="38" rx="5" fill="#fff" opacity="0">'
                  f'<animate attributeName="opacity" values="0;0;.85;0;0" keyTimes="0;{t:.3f};{t + .012:.3f};{t + .07:.3f};1" dur="10s" repeatCount="indefinite"/></rect>')
    return f'''
{pills}
<g fill="none" stroke="{acc}" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="4 6">
  <path d="M160 21C204 21 196 54 236 54"/><path d="M160 54H236"/><path d="M160 87C204 87 196 54 236 54"/>
  <animate attributeName="stroke-dashoffset" from="20" to="0" dur=".7s" repeatCount="indefinite"/>
</g>
<path d="M232 48L240 54L232 60" fill="none" stroke="{acc}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="248" y="5" width="252" height="98" rx="10" fill="#0b0e1f" stroke="{acc}" stroke-opacity=".3"/>
{tiles}
'''


def viz_decky(acc):
    T = 8
    sparks = ''.join(
        f'<path d="M438 54l{dx} {dy}" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'
        for dx, dy in [(-8, -18), (2, -22), (-14, -8), (-8, 18), (2, 22), (-14, 8)])
    return f'''
<defs><linearGradient id="k-b" x1="0" x2="1"><stop offset="0" stop-color="{acc}"/><stop offset="1" stop-color="#7df9e6"/></linearGradient></defs>
<circle cx="22" cy="21" r="4.5" fill="#6b7288"/>
<circle cx="22" cy="21" r="4.5" fill="#32d74b" opacity="0"><animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;.4" dur="{T}s" repeatCount="indefinite"/></circle>
<g opacity="0"><circle cx="22" cy="21" r="4.5" fill="none" stroke="#32d74b" stroke-width="1.5">
  <animate attributeName="r" values="4.5;12" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="1.6s" repeatCount="indefinite"/></circle>
  <animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;.4" dur="{T}s" repeatCount="indefinite"/></g>
<text x="36" y="26" font-family="{SANS}" font-size="14.5" font-weight="600" fill="#f1f4fb">Decky Loader</text>
<g font-family="{MONO}" font-size="11" text-anchor="end">
  <text x="318" y="25" fill="#7f88a8">stopped<animate attributeName="opacity" calcMode="discrete" values="1;0" keyTimes="0;.4" dur="{T}s" repeatCount="indefinite"/></text>
  <text x="318" y="25" fill="#32d74b" opacity="0">running<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;.4" dur="{T}s" repeatCount="indefinite"/></text>
</g>
<text x="14" y="55" font-family="{SANS}" font-size="13" fill="#aab2c8">Auto-update</text>
<rect x="104" y="46" width="214" height="9" rx="4.5" fill="#1b1e30"/>
<rect x="104" y="46" width="0" height="9" rx="4.5" fill="url(#k-b)">
  <animate attributeName="width" values="0;0;214;214;0" keyTimes="0;.42;.74;.96;1" dur="{T}s" repeatCount="indefinite"/></rect>
<g font-family="{MONO}" font-size="10" fill="#7f88a8">
  <text x="104" y="71">waiting for Steam…<animate attributeName="opacity" calcMode="discrete" values="1;0" keyTimes="0;.42" dur="{T}s" repeatCount="indefinite"/></text>
  <text x="104" y="71" opacity="0">downloading update…<animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;.42;.74" dur="{T}s" repeatCount="indefinite"/></text>
  <text x="104" y="71" opacity="0" fill="{acc}">up to date<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;.74" dur="{T}s" repeatCount="indefinite"/></text>
</g>
{chips_row(['70 KB exe', 'no dependencies', 'EN / IT'], 14, 78, 320, acc).replace('height="26" rx="13"', 'height="22" rx="11"').replace('font-size="12"', 'font-size="10.5"')}
<rect x="438" y="28" width="54" height="52" rx="11" fill="#11142a" stroke="{acc}" stroke-opacity=".6" stroke-width="1.5"/>
<rect x="446" y="43" width="16" height="5" rx="2" fill="#000"/><rect x="446" y="60" width="16" height="5" rx="2" fill="#000"/>
<circle cx="465" cy="54" r="30" fill="none" stroke="{acc}" stroke-width="2" opacity="0">
  <animate attributeName="r" values="30;30;44;44" keyTimes="0;.4;.58;1" dur="{T}s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="0;0;.7;0;0" keyTimes="0;.4;.41;.58;1" dur="{T}s" repeatCount="indefinite"/></circle>
<g>
  <path d="M376 54C356 54 364 94 346 100V112" fill="none" stroke="#3a4060" stroke-width="5" stroke-linecap="round"/>
  <rect x="416" y="43" width="18" height="5" rx="1.5" fill="#e3e9f7"/><rect x="416" y="60" width="18" height="5" rx="1.5" fill="#e3e9f7"/>
  <rect x="374" y="34" width="42" height="40" rx="10" fill="url(#k-b)"/>
  <rect x="382" y="42" width="6" height="24" rx="3" fill="#000" fill-opacity=".18"/>
  <animateTransform attributeName="transform" type="translate" calcMode="spline" keySplines="0 0 1 1;.6 0 .3 1;0 0 1 1;.4 0 .6 1"
    values="0 0;0 0;22 0;22 0;0 0" keyTimes="0;.22;.4;.94;1" dur="{T}s" repeatCount="indefinite"/>
</g>
<g opacity="0">{sparks}<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.395;.41;.5;1" dur="{T}s" repeatCount="indefinite"/></g>
'''


def viz_gym(acc, acc2):
    rows = [('Chest', .86, 'fatigued', '#ff9f0a'), ('Back', .64, 'trained', '#32d74b'), ('Legs', .28, 'detrained', '#6b7aa8'),
            ('Shoulders', .72, 'trained', '#32d74b'), ('Arms', .92, 'fatigued', '#ff9f0a'), ('Core', .5, 'trained', '#32d74b')]
    T = 10
    bars = ''
    for i, (name, lv, st, col) in enumerate(rows):
        y = 46 + i * 31
        t0 = .03 + i * .03
        bars += (f'<text x="18" y="{y + 9}" font-family="{SANS}" font-size="13" fill="#cfd5e8">{name}</text>'
                 f'<rect x="98" y="{y}" width="170" height="10" rx="5" fill="#1b1e30"/>'
                 f'<rect x="98" y="{y}" width="0" height="10" rx="5" fill="{col}">'
                 f'<animate attributeName="width" values="0;0;{170 * lv:.0f};{170 * lv:.0f};0" keyTimes="0;{t0:.2f};{t0 + .14:.2f};.96;1" '
                 f'calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1;0 0 1 1;.4 0 .6 1" dur="{T}s" repeatCount="indefinite"/></rect>'
                 f'<text x="278" y="{y + 9}" font-family="{MONO}" font-size="10" fill="{col}">{st}</text>')
    week = ''
    for i, hgt in enumerate([30, 46, 6, 52, 38, 60, 24]):
        x = 381 + i * 20
        week += (f'<rect class="wk" x="{x}" y="{222 - hgt}" width="11" height="{hgt}" rx="3" fill="{acc if i != 5 else acc2}" '
                 f'style="animation-delay:{i * .12:.2f}s"/>'
                 f'<text x="{x + 5.5}" y="238" text-anchor="middle" font-family="{MONO}" font-size="9" fill="#7f88a8">{"MTWTFSS"[i]}</text>')
    C = 2 * 3.14159 * 44
    return f'''
<defs><style>.wk{{transform-box:fill-box;transform-origin:50% 100%;animation:wk {T}s cubic-bezier(.2,.8,.2,1) infinite}}
@keyframes wk{{0%{{transform:scaleY(0)}}14%{{transform:scaleY(1)}}94%{{transform:scaleY(1)}}100%{{transform:scaleY(0)}}}}</style></defs>
<text x="18" y="27" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">MUSCLE STATUS</text>
{bars}
<path d="M352 14V234" stroke="#fff" stroke-opacity=".07"/>
<text x="446" y="27" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">REST TIMER</text>
<circle cx="446" cy="92" r="44" fill="none" stroke="#1b1e30" stroke-width="8"/>
<circle cx="446" cy="92" r="44" fill="none" stroke="{acc}" stroke-width="8" stroke-linecap="round" transform="rotate(-90 446 92)" stroke-dasharray="{C:.1f}">
  <animate attributeName="stroke-dashoffset" from="0" to="{C:.1f}" dur="{T}s" repeatCount="indefinite"/></circle>
<text x="417.2" y="101" font-family="{MONO}" font-size="24" font-weight="700" fill="#fff" textLength="43.2" lengthAdjust="spacingAndGlyphs">0:0</text>
{digit_strip(460.4, 101, 24, '9876543210', T, '#fff', 'g-d', '700')}
<text x="446" y="166" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">THIS WEEK</text>
{week}
'''


def viz_garage(acc, acc2, t=None):
    """Km left to the next service counting down, the plan, the deadlines, and the garage door going up."""
    L = {
        'next': 'NEXT SERVICE', 'togo': 'km to go',
        'sub': ['≈ 9 May at your usual pace', 'almost there: book the garage', 'service logged, counter reset'],
        'plan': 'MAINTENANCE PLAN',
        'rows': [('Brake pads', 'in 16 200 km'), ('Timing belt', 'in 7 months'), ('Tyres', 'in 9 800 km')],
        'due': 'DEADLINES',
        'dues': [('Inspection', '12 Mar'), ('Insurance', '41 days'), ('Road tax', '8 days')],
        'paid': 'paid',
    }
    L.update(t or {})
    GOOD, BAD = '#34d399', '#ff6b81'
    T = 12

    def at(x, y, items, attrs):
        """Texts in the same place: each one shows from its moment (0..1) until the next one's."""
        out = ''
        for i, (t0, inner) in enumerate(items):
            t1 = items[i + 1][0] if i + 1 < len(items) else 1
            if i == 0:
                vals, kts = '1;0', f'0;{t1}'
            elif t1 >= 1:
                vals, kts = '0;1', f'0;{t0}'
            else:
                vals, kts = '0;1;0', f'0;{t0};{t1}'
            out += (f'<text x="{x}" y="{y}" {attrs} opacity="{1 if i == 0 else 0}">{inner}'
                    f'<animate attributeName="opacity" calcMode="discrete" values="{vals}" keyTimes="{kts}" '
                    f'dur="{T}s" repeatCount="indefinite"/></text>')
        return out

    left = [(0, '6 400', acc), (.15, '4 900', acc), (.30, '3 100', acc), (.45, '1 500', acc2), (.60, '300', BAD), (.78, '15 000', GOOD)]
    big = at(18, 70, [(t0, f'<tspan font-family="{MONO}" font-size="34" font-weight="700" fill="{col}">{km}</tspan>'
                           f'<tspan dx="9" font-family="{SANS}" font-size="13" fill="#7f88a8">{esc(L["togo"])}</tspan>')
                      for t0, km, col in left], '')
    sub = at(18, 90, [(0, f'<tspan fill="#aab2c8">{esc(L["sub"][0])}</tspan>'),
                      (.60, f'<tspan fill="{BAD}">{esc(L["sub"][1])}</tspan>'),
                      (.78, f'<tspan fill="{GOOD}">{esc(L["sub"][2])}</tspan>')], f'font-family="{SANS}" font-size="12"')
    rows = ''
    for i, ((name, when), lv, col) in enumerate(zip(L['rows'], (.46, .88, .67), (GOOD, acc2, GOOD))):
        y, t0 = 152 + i * 28, .04 + i * .04
        rows += (f'<text x="18" y="{y + 9}" font-family="{SANS}" font-size="13" fill="#cfd5e8">{esc(name)}</text>'
                 f'<rect x="128" y="{y}" width="104" height="8" rx="4" fill="#1b1e30"/>'
                 f'<rect x="128" y="{y}" width="0" height="8" rx="4" fill="{col}">'
                 f'<animate attributeName="width" values="0;0;{104 * lv:.0f};{104 * lv:.0f};0" keyTimes="0;{t0:.2f};{t0 + .1:.2f};.97;1" '
                 f'calcMode="spline" keySplines="0 0 1 1;.2 .7 .2 1;0 0 1 1;.4 0 .6 1" dur="{T}s" repeatCount="indefinite"/></rect>'
                 f'<text x="242" y="{y + 9}" font-family="{MONO}" font-size="10" fill="{col}">{esc(when)}</text>')
    dues = ''
    for i, ((name, when), col) in enumerate(zip(L['dues'], (acc2, GOOD, BAD))):
        y = 161 + i * 28
        dues += f'<text x="374" y="{y}" font-family="{SANS}" font-size="13" fill="#cfd5e8">{esc(name)}</text>'
        if i < 2:
            dues += (f'<circle cx="362" cy="{y - 4.5}" r="3.5" fill="{col}"/>'
                     f'<text x="522" y="{y}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{col}">{esc(when)}</text>')
        else:  # paid halfway: the deadline turns green
            dues += (f'<circle cx="362" cy="{y - 4.5}" r="3.5" fill="{BAD}"><animate attributeName="fill" calcMode="discrete" '
                     f'values="{BAD};{GOOD}" keyTimes="0;.5" dur="{T}s" repeatCount="indefinite"/></circle>'
                     + at(522, y, [(0, f'<tspan fill="{BAD}">{esc(when)}</tspan>'), (.5, f'<tspan fill="{GOOD}">{esc(L["paid"])}</tspan>')],
                          f'text-anchor="end" font-family="{MONO}" font-size="10"')
                     + f'<path d="M{522 - len(L["paid"]) * 6 - 15} {y - 4}l3 3l5.5 -6.5" fill="none" stroke="{GOOD}" stroke-width="1.7" '
                       f'stroke-linecap="round" stroke-linejoin="round" opacity="0"><animate attributeName="opacity" calcMode="discrete" '
                       f'values="0;1" keyTimes="0;.5" dur="{T}s" repeatCount="indefinite"/></path>')
    slats = ''.join(f'<path d="M352 {y}H672"/>' for y in (440, 518, 596, 674, 752))
    return f'''
<defs>
  <linearGradient id="gr-glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{acc}" stop-opacity=".34"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient>
  <clipPath id="gr-door"><rect x="300" y="412" width="424" height="392"/></clipPath>
</defs>
<text x="18" y="27" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">{esc(L["next"])}</text>
{big}
{sub}
<rect x="18" y="102" width="312" height="8" rx="4" fill="#1b1e30"/>
<rect x="18" y="102" width="179" height="8" rx="4" fill="{acc}">
  <animate attributeName="width" values="179;210;247;281;306;312;0;0" keyTimes="0;.15;.3;.45;.6;.775;.8;1" dur="{T}s" repeatCount="indefinite"/>
  <animate attributeName="fill" calcMode="discrete" values="{acc};{acc2};{BAD};{GOOD}" keyTimes="0;.45;.6;.78" dur="{T}s" repeatCount="indefinite"/></rect>
<path d="M18 124H330" stroke="#fff" stroke-opacity=".07"/>
<text x="18" y="141" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">{esc(L["plan"])}</text>
{rows}
<path d="M346 14V234" stroke="#fff" stroke-opacity=".07"/>
<g transform="translate(363,-22) scale(.16)">
  <path d="M150 800H874" stroke="#fff" stroke-opacity=".14" stroke-width="12" stroke-linecap="round"/>
  <path d="M332 560H692L780 860H244Z" fill="url(#gr-glow)" opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.24;.32;.88;.94" dur="{T}s" repeatCount="indefinite"/></path>
  <path d="M386 690L414 618Q422 600 442 600H582Q602 600 610 618L638 690" fill="none" stroke="#f2f5f9" stroke-width="34" stroke-linejoin="round" stroke-linecap="round"/>
  <rect x="362" y="680" width="300" height="104" rx="30" fill="#f2f5f9"/>
  <rect x="392" y="776" width="60" height="44" rx="12" fill="#f2f5f9"/>
  <rect x="572" y="776" width="60" height="44" rx="12" fill="#f2f5f9"/>
  <g fill="{acc}"><circle cx="420" cy="732" r="20"/><circle cx="604" cy="732" r="20"/>
    <animate attributeName="fill" calcMode="discrete" values="#59606e;{acc};#59606e" keyTimes="0;.28;.9" dur="{T}s" repeatCount="indefinite"/></g>
  <g clip-path="url(#gr-door)"><g>
    <rect x="322" y="412" width="380" height="384" fill="#141826"/>
    <g fill="none" stroke="{acc}" stroke-opacity=".55" stroke-width="40" stroke-linecap="round">{slats}</g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -234;0 -234;0 0" keyTimes="0;.08;.26;.9;1"
      calcMode="spline" keySplines="0 0 1 1;.4 0 .2 1;0 0 1 1;.4 0 .2 1" dur="{T}s" repeatCount="indefinite"/></g></g>
  <path d="M196 468L512 236L828 468" fill="none" stroke="{acc}" stroke-width="60" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M276 430V800M748 430V800" fill="none" stroke="{acc}" stroke-width="60" stroke-linecap="round"/>
</g>
<text x="358" y="141" font-family="{MONO}" font-size="10" fill="#7f88a8" letter-spacing="1.2">{esc(L["due"])}</text>
{dues}
'''


def cards():
    card('card-mygarage.svg', 1126, '#FF4B2B', '#FFBE2E', ios_icon('mygarage-ios'), 'MyGarage', 'IPHONE · IPAD · YOUR OWN SERVER',
         ['Your garage in your pocket: services, repairs, deadlines', 'and what every car and bike really costs you.'],
         viz_garage('#FF4B2B', '#FFBE2E'),
         chips=['service plan by km or months', 'invoices & photos', 'cost per km', 'spec sheet by local AI', 'night & day looks'],
         beam=4.8, cta='SEE IT ON GITHUB')
    card('card-skiapex.svg', 560, '#5CCFFF', '#EAF6FF', ios_icon('skiapex-ios'), 'Ski Apex', 'IPHONE · APPLE WATCH',
         ['Every run, lift, top speed and vertical metre of your', 'ski day, with your friends live on the map.'],
         viz_ski('#5CCFFF'), beam=0)
    card('card-tracklap.svg', 560, '#22D3EE', '#67E8F9', ios_icon('TrackLap'), 'TrackLap', 'IPHONE · ESP32 · BLUETOOTH',
         ['Lap timer for track days: laps, sectors and live delta', 'from a 10 Hz GPS on any ESP32.'],
         viz_track('#22D3EE'), beam=3.5)
    card('card-shadowwear.svg', 560, '#FF7A2E', '#FFB36B', ios_icon('shadowwear-ios'), 'ShadowWear', 'IPHONE · WEB',
         ['Your wardrobe in your pocket: outfits, packing lists', 'and a stylist that tells you what to wear today.'],
         viz_wear('#FF7A2E'), beam=1.7)
    card('card-appunti.svg', 560, '#FDE047', '#E5A50A', ios_icon('quaderno-appunti-ios'), 'Quaderno Appunti', 'IPHONE · IPAD · APPLE PENCIL',
         ['Handwritten notes with Apple Pencil: notebooks, PDFs', 'and search inside your own handwriting.'],
         viz_notes('#FDE047'), beam=5.2)
    card('card-perfoverlay.svg', 1126, '#3DFFA2', '#FFB020',
         glyph_icon('M14 44V32M24 44V22M34 44V36M44 44V16M10 48H50', '#3DFFA2'), 'PerfOverlay Supreme', 'WINDOWS 10 / 11 · C++',
         ['FPS, frame time, CPU, GPU, VRAM and temperatures over', 'your game. A single exe, no injection.'],
         viz_perf('#3DFFA2', '#FFB020'),
         chips=['per-game profiles', 'RTSS-style layout editor', 'RivaTuner presets', 'overlay store', 'EN / IT'], beam=2.4, cta='DOWNLOAD ON GITHUB')
    card('card-steamimporter.svg', 560, '#66C0F4', '#9B8CFF',
         glyph_icon('M30 12V34M21 26L30 35L39 26M14 38V47H46V38', '#66C0F4'), 'SteamImporter', 'WINDOWS · POWERSHELL',
         ['Adds Xbox, Epic, GOG, Battle.net, Ubisoft and any .exe', 'to your Steam library, artwork included. Undo anytime.'],
         viz_steam('#66C0F4', '#9B8CFF'), beam=4.4)
    card('card-decky.svg', 560, '#2DD4BF', '#7DF9E6',
         glyph_icon('M23 11V21M37 11V21M17 21H43V29A13 13 0 0 1 17 29ZM30 42V50', '#2DD4BF'), 'Decky Manager', 'WINDOWS · C#',
         ['Installs, runs and auto-updates Decky Loader inside', 'Steam Big Picture. One tiny exe, zero dependencies.'],
         viz_decky('#2DD4BF'), beam=.8)
    card('card-opengym.svg', 1126, '#A78BFA', '#F472B6',
         glyph_icon('M12 30H48M16 21V39M22 16V44M38 16V44M44 21V39', '#A78BFA'), 'openGym', 'OPEN SOURCE · I CONTRIBUTE',
         ['Open-source gym tracker by Duarte Santos: routines,', 'workouts and which muscles are trained or fatigued.'],
         viz_gym('#A78BFA', '#F472B6'),
         chips=['iPhone + Apple Watch', 'Android APK', 'FitNotes / Strong / Hevy import', 'self-host or phone only'], beam=6, cta='SEE THE PROJECT ON GITHUB')


if __name__ == '__main__':
    hero()
    ticker()
    header('h-ios.svg', '01', 'iPhone & iPad', '5 APPS · SWIFTUI')
    header('h-windows.svg', '02', 'Windows', '3 TOOLS · GAMING')
    header('h-selfhosted.svg', '03', 'Self-hosted', 'YOUR DATA, YOUR SERVER')
    footer()
    cards()
