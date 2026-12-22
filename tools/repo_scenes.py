#!/usr/bin/env python3
"""The scene behind each app's name: what makes the hero of one repo different from the next.

Every scene is a function (cfg, folder) -> dict made with base(): what to keep of the common
scene (mountains, road, car, the colour of the grid) and the SVG it adds behind the ground
(back), on the ground (floor) and in front of everything but the sign (front).
"""
import os
import random
import re

import build as B

MONO, SANS, PINK, CYAN = B.MONO, B.SANS, B.PINK, B.CYAN
esc = B.esc
W, H, HZ = 1200, 540, 360
GREEN, AMBER, VIOLET, YELLOW = '#3DFFA2', '#FFB020', '#A78BFA', '#FDE047'
DARK = '#0a0c1c'
# The same curve the lines of the ground follow, so what stands on it moves with it.
F = [0, .0411, .0909, .189, .3617, .6552, 1]
KT = '0;.3;.5;.7;.85;.95;1'
GROUND_S = 4.2


def base(**kw):
    d = dict(mountains=True, road=True, car=True, vl=True, grid='#ff3df0', gnd=('#17072e', '#04030a'),
             defs='', css='', back='', floor='', front='')
    d.update(kw)
    return d


def neon(d, col, w=2.2, fo=.1, extra=''):
    """A shape as a neon tube: a wide soft stroke under a thin bright one."""
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w * 3.2:.1f}" stroke-opacity=".22" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="{col}" fill-opacity="{fo}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def panel(x, y, w, h, acc, title=''):
    t = (f'<text x="{x + 14}" y="{y + 21}" font-family="{MONO}" font-size="11.5" fill="{acc}" letter-spacing="1.8">{esc(title)}</text>'
         if title else '')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#05050e" fill-opacity=".93"/>'
            f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="{acc}" stroke-opacity=".5"/>'
            f'<path d="M{x + w - 26} {y + 10}H{x + w - 10}V{y + 26}" fill="none" stroke="{acc}" stroke-width="1.6" stroke-linecap="round"/>' + t)


def mono(x, y, s, size, fill, weight='400', anchor='start', ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}">{esc(s)}</text>')


def number(x, y, size, cols, fill, cid, weight='700'):
    """A number in fixed columns: a column is a character, or (digits, seconds) for one that keeps changing."""
    out = ''
    for i, c in enumerate(cols):
        cx = round(x + i * size * .6, 1)
        if isinstance(c, str):
            out += f'<text x="{cx}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(c)}</text>'
        else:
            out += B.digit_strip(cx, y, size, list(c[0]), c[1], fill, f'{cid}{i}', weight)
    return out


def bob(dy=4, dur=5, begin=0):
    return (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-dy};0 0" dur="{dur}s" begin="-{begin}s" '
            f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"/>')


def embed(path, x, y, size, r, pid):
    """An icon.svg of an app placed in the scene, its ids renamed so two icons can live together."""
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<\?xml.*?\?>', '', s)
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    inner = re.search(r'<svg[^>]*>(.*)</svg>', s, flags=re.S).group(1)
    for i in set(re.findall(r'id="([^"]+)"', inner)):
        inner = (inner.replace(f'id="{i}"', f'id="{pid}-{i}"').replace(f'url(#{i})', f'url(#{pid}-{i})')
                 .replace(f'href="#{i}"', f'href="#{pid}-{i}"'))
    return (f'<clipPath id="{pid}c"><rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r}"/></clipPath>',
            f'<g clip-path="url(#{pid}c)"><svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}">{inner}</svg></g>'
            f'<rect x="{x + .75}" y="{y + .75}" width="{size - 1.5}" height="{size - 1.5}" rx="{r - .75}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.5"/>')


# --------------------------------------------------------------------------- road (the profile's own)

def road(cfg, folder):
    return base()


# --------------------------------------------------------------------------- Ski Apex

def ski(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    cabins = ''.join(
        f'<rect x="-3" y="1" width="6" height="5" rx="1" fill="#ffd98a"><animateMotion dur="10s" begin="-{k * 2.5}s" '
        f'repeatCount="indefinite" path="M118 348L203 220"/></rect>' for k in range(4))
    back = f'''<path d="M118 348L203 220" stroke="#fff" stroke-opacity=".3" stroke-width="1"/>{cabins}
    <path id="skirun" d="M1010 198C1000 216 1030 228 1016 248C1004 266 1042 278 1024 300C1012 318 1048 332 1034 358" fill="none" stroke="#d9f7ff" stroke-width="1.6" stroke-dasharray="3 4" stroke-linecap="round" opacity=".85"/>
    <circle cx="1010" cy="196" r="4" fill="none" stroke="{acc}" stroke-width="1.5">
      <animate attributeName="r" values="3;11" dur="2.2s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="1010" cy="196" r="2.6" fill="{acc}"/>
    <circle r="3" fill="#fff"><animateMotion dur="5.5s" repeatCount="indefinite"><mpath href="#skirun"/></animateMotion></circle>'''

    # the gates of a slalom, coming up the slope with the ground
    gates = ''
    for i in range(4):
        side = -1 if i % 2 == 0 else 1
        col = acc if side < 0 else acc2
        tv = ';'.join(f'{600 + side * (24 + 300 * v):.1f} {HZ + (H - HZ + 40) * v:.1f}' for v in F)
        sv = ';'.join(f'{.1 + 1.7 * v:.3f}' for v in F)
        beg = f'-{i * GROUND_S / 4:.2f}s'
        flag = f'<rect x="{0 if side < 0 else -17}" y="-46" width="17" height="13" rx="2" fill="{col}" fill-opacity=".9"/>'
        gates += (f'<g><animateTransform attributeName="transform" type="translate" values="{tv}" keyTimes="{KT}" dur="{GROUND_S}s" begin="{beg}" repeatCount="indefinite"/>'
                  f'<g><animateTransform attributeName="transform" type="scale" values="{sv}" keyTimes="{KT}" dur="{GROUND_S}s" begin="{beg}" repeatCount="indefinite"/>'
                  f'<path d="M0 0V-46" stroke="{col}" stroke-width="7" stroke-opacity=".25" stroke-linecap="round"/>'
                  f'<path d="M0 0V-46" stroke="{col}" stroke-width="2.6" stroke-linecap="round"/>{flag}</g></g>')
    floor = f'<path d="M566 {HZ}H634L980 {H}H220Z" fill="#cfe9ff" opacity=".06"/>{gates}'

    rnd = random.Random(7)
    flakes = ''.join(
        f'<circle class="fl" cx="{rnd.uniform(10, 1190):.0f}" cy="0" r="{rnd.choice([1.1, 1.5, 1.9, 2.4])}" '
        f'style="animation-duration:{rnd.uniform(7, 15):.1f}s;animation-delay:-{rnd.uniform(0, 15):.1f}s;opacity:{rnd.choice([.35, .5, .7])}"/>'
        for _ in range(34))
    swing = 'keyTimes="0;.5;1" dur="3.8s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"'
    skier = f'''<g transform="translate(600,508)"><g>
      <animateTransform attributeName="transform" type="translate" values="-110 0;110 0;-110 0" {swing}/>
      <g><animateTransform attributeName="transform" type="rotate" values="16;-16;16" {swing}/>
        <g transform="scale(1.85)">
          <path d="M-14 2L-18 30M14 2L18 30" stroke="url(#trail)" stroke-width="4.5" stroke-linecap="round"/>
          <ellipse cx="0" cy="3" rx="32" ry="5" fill="{acc}" opacity=".4" filter="url(#b6)"/>
          <path d="M-27 -41L-45 8M27 -41L45 8" stroke="#cfe9ff" stroke-width="1.4" stroke-linecap="round"/>
          <path d="M-21 0L-13 -30Q-12 -41 0 -41Q12 -41 13 -30L21 0H9L4 -21H-4L-9 0Z" fill="{DARK}" stroke="{acc}" stroke-width="1.5" stroke-linejoin="round"/>
          <path d="M-15 -63L-29 -50L-27 -41M15 -63L29 -50L27 -41" fill="none" stroke="{acc}" stroke-width="9.6" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M-15 -63L-29 -50L-27 -41M15 -63L29 -50L27 -41" fill="none" stroke="{DARK}" stroke-width="6.8" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M-15 -33Q-21 -53 -16 -68Q0 -78 16 -68Q21 -53 15 -33Q0 -28 -15 -33Z" fill="{DARK}" stroke="{acc}" stroke-width="1.5" stroke-linejoin="round"/>
          <path d="M-9 -60H9M-10 -52H10" stroke="{acc2}" stroke-width="1.6" stroke-linecap="round" opacity=".9"/>
          <circle cx="0" cy="-84" r="11.5" fill="{DARK}" stroke="{acc}" stroke-width="1.5"/>
          <path d="M-11 -86Q0 -80 11 -86" fill="none" stroke="{acc2}" stroke-width="2.8" stroke-linecap="round"/>
          <path d="M-22 1H-8M8 1H22" stroke="{acc}" stroke-width="3.2" stroke-linecap="round"/>
        </g>
      </g>
    </g></g>'''
    hud = (panel(36, 440, 196, 78, acc, 'SPEED · KM/H')
           + number(50, 504, 36, [('67787', 5), ('41826', 2.5)], '#f4f8ff', 'sp')
           + mono(218, 490, 'MAX', 11, '#7f88a8', anchor='end', ls=1.4) + mono(218, 506, '96', 15, acc2, '700', 'end')
           + panel(968, 440, 196, 78, acc, 'ALTITUDE · M')
           + number(982, 504, 36, ['2', ('4433', 8), ('8520', 4), ('0505', 2)], '#f4f8ff', 'al')
           + f'<path d="M1136 478V504M1128 496L1136 505L1144 496" fill="none" stroke="{acc2}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
             f'<animateTransform attributeName="transform" type="translate" values="0 -3;0 3;0 -3" dur="1.4s" repeatCount="indefinite"/></path>')
    return base(
        road=False, car=False, grid='#8fe3ff', gnd=('#10204a', '#03050d'),
        defs=f'<linearGradient id="trail" x1="0" y1="0" x2="0" y2="36" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{acc}"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient>',
        css='.fl{fill:#eaf6ff;animation:fall linear infinite}@keyframes fall{from{transform:translateY(-10px)}to{transform:translateY(560px)}}',
        back=back, floor=floor, front=flakes + skier + hud)


# --------------------------------------------------------------------------- TrackLap

def track(cfg, folder):
    acc = cfg['acc']
    lights = ''
    for i in range(5):
        lights += (f'<circle cx="{564 + i * 18}" cy="371" r="4.2" fill="#ff2a4f" opacity=".15">'
                   f'<animate attributeName="opacity" calcMode="discrete" values=".15;1;.15" keyTimes="0;{.12 * (i + 1):.2f};.72" dur="6s" repeatCount="indefinite"/></circle>')
    gantry = (f'<path d="M530 412V364H670V412" fill="none" stroke="#2a2d4a" stroke-width="5" stroke-linejoin="round"/>'
              f'<path d="M530 412V364H670V412" fill="none" stroke="{acc}" stroke-width="1.2" stroke-opacity=".7" stroke-linejoin="round"/>'
              f'<rect x="548" y="362" width="104" height="18" rx="5" fill="#05050e" stroke="#3a3d5c"/>{lights}')
    # the line of start and finish, coming up the road with the ground
    ys = ';'.join(f'{HZ + (H - HZ) * v:.1f}' for v in F)
    hs = ';'.join(f'{1 + 13 * v:.2f}' for v in F)
    line = (f'<rect x="0" width="{W}" y="{HZ}" height="1" fill="url(#chk)" clip-path="url(#roadc)">'
            f'<animate attributeName="y" values="{ys}" keyTimes="{KT}" dur="{GROUND_S}s" repeatCount="indefinite"/>'
            f'<animate attributeName="height" values="{hs}" keyTimes="{KT}" dur="{GROUND_S}s" repeatCount="indefinite"/></rect>')
    hud = (panel(36, 440, 216, 78, acc, 'LAP 7 · LIVE')
           + number(50, 504, 34, ['1', ':', '2', ('3345', 8), '.', ('0369258147', 2), ('0123456789', .5)], '#f4f8ff', 'lp')
           + panel(948, 440, 216, 78, GREEN, 'DELTA · BEST LAP')
           + number(962, 504, 34, ['-', '0', '.', ('1101', 8), ('4298', 4), ('2075', 2)], GREEN, 'dl')
           + f'<rect x="962" y="510" width="188" height="3" rx="1.5" fill="#fff" fill-opacity=".1"/>'
             f'<rect x="1056" y="510" width="40" height="3" rx="1.5" fill="{GREEN}"><animate attributeName="width" values="40;64;28;52;40" dur="6s" repeatCount="indefinite"/></rect>')
    return base(
        defs=(f'<pattern id="chk" width="24" height="24" patternUnits="userSpaceOnUse"><rect width="24" height="24" fill="#f4f6ff"/>'
              f'<rect width="12" height="12" fill="#0a0b18"/><rect x="12" y="12" width="12" height="12" fill="#0a0b18"/></pattern>'
              f'<clipPath id="roadc"><path d="M597 {HZ}H603L850 {H}H350Z"/></clipPath>'),
        floor=line, back=gantry, front=hud)


# --------------------------------------------------------------------------- ShadowWear

TEE = 'M-30 24L-50 38L-41 53L-29 46V112H29V46L41 53L50 38L30 24Q0 40 -30 24Z'
HOODIE = 'M-30 24L-49 42L-46 104L-34 101V118H34V101L46 104L49 42L30 24L10 31L0 48L-10 31ZM0 48V118M-18 84H18'
PANTS = 'M-23 24H23L29 130H8L0 62L-8 130H-29ZM-23 34H23'
DRESS = 'M-15 24L-22 58L-42 128H42L22 58L15 24Q0 38 -15 24ZM-22 58H22'
COAT = 'M-28 24L-46 40L-50 126H-34L-32 62L-30 132H30L32 62L34 126H50L46 40L28 24L8 34L0 56L-8 34ZM0 56V132'
SKIRT = 'M-20 24H20L40 96H-40ZM-20 32H20'


def wear(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']

    def rack(x0, items):
        out = (f'<path d="M{x0} {HZ}V200H{x0 + 380}V{HZ}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="2.4" stroke-linejoin="round"/>'
               f'<path d="M{x0} 200H{x0 + 380}" stroke="{acc}" stroke-width="2" stroke-opacity=".8"/>')
        for i, (d, col) in enumerate(items):
            x = x0 + 70 + i * 120
            out += (f'<g transform="translate({x},200)"><g>'
                    f'<animateTransform attributeName="transform" type="rotate" values="-2.5;2.5;-2.5" dur="{4 + i * .7:.1f}s" begin="-{i * 1.3:.1f}s" '
                    f'calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" repeatCount="indefinite"/>'
                    f'<path d="M0 0V9M-32 25L0 9L32 25" fill="none" stroke="#dfe4ff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                    f'{neon(d, col, 2.1, .13)}</g></g>')
        return out
    back = (rack(52, [(TEE, acc), (PANTS, CYAN), (HOODIE, acc2)])
            + rack(768, [(DRESS, YELLOW), (COAT, acc), (SKIRT, VIOLET)]))
    case = f'''<g transform="translate(600,530)">
      <ellipse cx="0" cy="2" rx="110" ry="10" fill="{acc}" opacity=".3" filter="url(#b10)"/>
      <ellipse cx="0" cy="0" rx="86" ry="6" fill="#000" opacity=".8" filter="url(#b3)"/>
      <g>
        <path d="M-22 -100V-116Q-22 -126 -12 -126H12Q22 -126 22 -116V-100" fill="none" stroke="{acc}" stroke-width="5" stroke-linecap="round"/>
        <rect x="-74" y="-100" width="148" height="94" rx="15" fill="{DARK}"/>
        <rect x="-74" y="-100" width="148" height="94" rx="15" fill="{acc}" fill-opacity=".1" stroke="{acc}" stroke-width="2.4"/>
        <path d="M-74 -62H74" stroke="{acc}" stroke-width="1.4" stroke-opacity=".6"/>
        <path d="M-38 -100V-6M38 -100V-6" stroke="{acc2}" stroke-width="5" stroke-opacity=".85"/>
        <rect x="-12" y="-70" width="24" height="16" rx="4" fill="#dfe4ff" fill-opacity=".9"/>
        <circle cx="-50" cy="-2" r="6" fill="#020206" stroke="#3a3a4a" stroke-width="1.5"/><circle cx="50" cy="-2" r="6" fill="#020206" stroke="#3a3a4a" stroke-width="1.5"/>
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -1.4;0 0" dur=".5s" repeatCount="indefinite"/>
      </g>
    </g>'''
    return base(mountains=False, car=False, back=back, front=case)


# --------------------------------------------------------------------------- Quaderno Appunti

def notes(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']

    def doodle(d, col, delay, w=2.6):
        return (f'<path class="dw" pathLength="1000" d="{d}" fill="none" stroke="{col}" stroke-width="{w * 3:.1f}" stroke-opacity=".2" stroke-linecap="round" stroke-linejoin="round" style="animation-delay:-{delay}s"/>'
                f'<path class="dw" pathLength="1000" d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" style="animation-delay:-{delay}s"/>')
    hand = "'Segoe Script','Bradley Hand','Snell Roundhand','Comic Sans MS',cursive"
    back = (
        # a graph on the left, a star, an underlined word
        doodle('M96 338V208M96 338H292M88 218L96 206L104 218M282 330L294 338L282 346', '#dfe4ff', 0, 2)
        + doodle('M100 318C128 226 152 226 180 286S236 332 286 232', acc, 1.5, 3)
        + doodle('M372 208L382 232L408 234L388 251L395 277L372 262L349 277L356 251L336 234L362 232Z', acc2, 3)
        + f'<text x="330" y="322" font-family="{hand}" font-size="30" fill="{CYAN}" opacity=".95">f(x)</text>'
        + doodle('M324 336C344 330 356 342 376 336S404 330 420 337', CYAN, 4.5, 2.2)
        # a bulb on the right, a triangle, the formula under it
        + doodle('M840 262A30 30 0 1 1 876 262V276H840ZM844 286H872M848 296H868M858 200V186M812 216L800 206M904 216L916 206', acc, 2, 2.4)
        + doodle('M964 318V226L1104 318ZM964 302H980V318', '#dfe4ff', 3.5, 2.2)
        + f'<text x="952" y="212" font-family="{hand}" font-size="28" fill="{acc2}" opacity=".95">a² + b² = c²</text>')
    line = 'M408 486C440 460 462 512 494 486S548 460 580 486S634 512 666 486S720 460 760 490'
    # the red margin of the page, the line the pencil writes, the pencil
    floor = (f'<path d="M600 {HZ}L250 {H}" stroke="{acc2}" stroke-width="7" stroke-opacity=".18"/>'
             f'<path d="M600 {HZ}L250 {H}" stroke="{acc2}" stroke-width="2.2"/>')
    pencil = f'''<g>
      <path d="{line}" pathLength="1000" fill="none" stroke="{acc}" stroke-width="10" stroke-opacity=".22" stroke-linecap="round" stroke-dasharray="1000">
        <animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;.62;1" dur="6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="1;1;0" keyTimes="0;.9;1" dur="6s" repeatCount="indefinite"/></path>
      <path d="{line}" pathLength="1000" fill="none" stroke="{acc}" stroke-width="3.6" stroke-linecap="round" stroke-dasharray="1000">
        <animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;.62;1" dur="6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="1;1;0" keyTimes="0;.9;1" dur="6s" repeatCount="indefinite"/></path>
      <g>
        <animateMotion path="{line}" keyPoints="0;1;1" keyTimes="0;.62;1" calcMode="linear" dur="6s" repeatCount="indefinite"/>
        <g transform="rotate(32)">
          <path d="M0 0L-10 -26H10Z" fill="#ffd9a0"/><path d="M0 0L-3.8 -10H3.8Z" fill="#1b1b28"/>
          <rect x="-10" y="-134" width="20" height="108" fill="url(#pen)"/>
          <path d="M-3.4 -134V-26M3.4 -134V-26" stroke="#000" stroke-opacity=".18"/>
          <rect x="-10" y="-146" width="20" height="12" fill="#c9cede"/><path d="M-10 -142H10M-10 -138H10" stroke="#7f88a8"/>
          <rect x="-10" y="-162" width="20" height="16" rx="5" fill="{acc2}"/>
          <path d="M0 0L-10 -26V-146M0 0L10 -26V-146" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1"/>
        </g>
      </g>
    </g>'''
    return base(
        mountains=False, road=False, car=False, vl=False, grid='#8fa8ff', gnd=('#171a3c', '#05050d'),
        defs=f'<linearGradient id="pen" x1="-10" y1="0" x2="10" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#b98d00"/><stop offset=".45" stop-color="{acc}"/><stop offset="1" stop-color="#e5a50a"/></linearGradient>',
        css=('.dw{stroke-dasharray:1000;animation:dw 9s linear infinite}'
             '@keyframes dw{0%{stroke-dashoffset:1000;opacity:1}30%{stroke-dashoffset:0}86%{stroke-dashoffset:0;opacity:1}96%,100%{stroke-dashoffset:0;opacity:0}}'),
        back=back, floor=floor, front=pencil)


# --------------------------------------------------------------------------- MyGarage

def garage(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    odo = ''
    cols = ['0', '8', '7', ('4445', 12), ('3890', 6), ('2581470369', 3)]
    for i, c in enumerate(cols):
        x = 52 + i * 31
        odo += f'<rect x="{x}" y="472" width="27" height="36" rx="5" fill="#fff" fill-opacity=".06" stroke="#fff" stroke-opacity=".14"/>'
        if isinstance(c, str):
            odo += mono(x + 13.5, 499, c, 26, '#f4f8ff', '700', 'middle')
        else:
            odo += B.digit_strip(x + 5.7, 499, 26, list(c[0]), c[1], acc2 if i == 5 else '#f4f8ff', f'od{i}', '700')
    rows = ''
    for i, (name, val, col) in enumerate([('SERVICE', 'OK', GREEN), ('TYRES', 'OK', GREEN), ('ROAD TAX', '12 D', acc2)]):
        y = 475 + i * 17
        rows += (f'<circle cx="958" cy="{y - 4}" r="3.4" fill="{col}"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" begin="-{i * .8}s" repeatCount="indefinite"/></circle>'
                 + mono(970, y, name, 12.5, '#cdd4ea', ls=1.2) + mono(1150, y, val, 12.5, col, '700', 'end', 1.2))
    hud = panel(36, 440, 216, 78, acc, 'ODOMETER · KM') + odo + panel(938, 432, 226, 86, acc, 'DUE DATES') + rows
    return base(front=hud)


# --------------------------------------------------------------------------- PerfOverlay Supreme

def perf(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    x, y = 40, 196
    rows = ''
    for i, (lab, a, b) in enumerate([('GPU', '64°', '98%'), ('CPU', '58°', '44%'), ('RAM', '14.2', 'GB')]):
        yy = y + 26 + i * 21
        rows += mono(x + 14, yy, lab, 14, acc2, '700') + mono(x + 104, yy, a, 14, '#f4f8ff', '700', 'end') + mono(x + 164, yy, b, 14, '#f4f8ff', '700', 'end')
    overlay = (panel(x, y, 200, 122, acc) + rows + mono(x + 14, y + 106, 'FPS', 14, acc, '700')
               + number(x + 62, y + 108, 26, ['1', ('3344', 4), ('9617', 2)], acc, 'fp')
               + mono(x + 164, y + 106, '7.2ms', 11.5, '#aab2c8', anchor='end'))
    rnd = random.Random(11)
    pts, n = [], 26
    for i in range(n):
        spike = 30 if i in (7, 19) else 0
        pts.append(46 - rnd.uniform(0, 9) - spike)
    seq = pts + pts + pts[:1]
    d = 'M' + 'L'.join(f'{i * 8} {v:.1f}' for i, v in enumerate(seq))
    gx, gy, gw, gh = 948, 440, 216, 78
    graph = (panel(gx, gy, gw, gh, acc, 'FRAMETIME · MS')
             + f'<g transform="translate({gx + 8},{gy + 22})"><clipPath id="ftc"><rect width="{gw - 16}" height="52"/></clipPath>'
               f'<path d="M0 26H{gw - 16}M0 46H{gw - 16}" stroke="#fff" stroke-opacity=".08"/>'
               f'<g clip-path="url(#ftc)"><g><path d="{d}" fill="none" stroke="{acc}" stroke-width="1.8" stroke-linejoin="round"/>'
               f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{-n * 8} 0" dur="5s" repeatCount="indefinite"/></g></g></g>')
    low = (panel(36, 440, 216, 78, acc2, '1% LOW · AVG')
           + number(50, 504, 34, ['1', '0', ('8798', 6)], '#f4f8ff', 'lo') + mono(124, 504, '/', 26, '#7f88a8')
           + number(146, 504, 34, ['1', '3', ('6857', 3)], acc2, 'av'))
    return base(front=overlay + graph + low)


# --------------------------------------------------------------------------- SteamImporter

def steam(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    pills = ''
    for i, name in enumerate(['Xbox', 'Epic', 'GOG', 'Battle.net', 'Ubisoft', '.exe']):
        x, y = 56 + (i % 2) * 140, 212 + (i // 2) * 44
        pills += (f'<g><rect x="{x}" y="{y}" width="126" height="32" rx="16" fill="#05050e" fill-opacity=".8" stroke="{acc}" stroke-opacity=".65" stroke-width="1.4"/>'
                  + mono(x + 63, y + 21, name, 14, '#dfe4ff', anchor='middle')
                  + f'<animate attributeName="opacity" values=".55;1;.55" dur="3s" begin="-{i * .5}s" repeatCount="indefinite"/></g>')
    flow = ''
    for x0, x1 in ((336, 520), (680, 790)):
        flow += (f'<path d="M{x0} 276H{x1}" stroke="{acc}" stroke-width="2.4" stroke-dasharray="7 9" stroke-linecap="round">'
                 f'<animate attributeName="stroke-dashoffset" from="16" to="0" dur=".7s" repeatCount="indefinite"/></path>'
                 f'<path d="M{x1 - 9} 268L{x1 + 1} 276L{x1 - 9} 284" fill="none" stroke="{acc}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    tiles = ''
    cols = [acc, acc2, PINK, AMBER, GREEN, '#2dd4bf', '#f472b6', '#60a5fa']
    for i, col in enumerate(cols):
        x, y = 808 + (i % 4) * 68, 200 + (i // 4) * 80
        a = .06 + i * .085
        tiles += (f'<g opacity="0"><rect x="{x}" y="{y}" width="58" height="72" rx="8" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-width="1.8"/>'
                  f'<rect x="{x + 8}" y="{y + 52}" width="{24 + (i * 7) % 18}" height="5" rx="2.5" fill="{col}"/>'
                  f'<circle cx="{x + 29}" cy="{y + 26}" r="11" fill="none" stroke="{col}" stroke-width="1.6" stroke-opacity=".8"/>'
                  f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{a:.3f};{a + .04:.3f};.93;1" dur="9s" repeatCount="indefinite"/></g>')
    pad = f'''<g transform="translate(600,478)">
      <ellipse cx="0" cy="58" rx="120" ry="9" fill="{acc}" opacity=".28" filter="url(#b10)"/>
      <g>
        <path d="M-62 -36H62Q86 -36 92 -10L102 34Q105 56 86 56Q73 56 63 42L51 26H-51L-63 42Q-73 56 -86 56Q-105 56 -102 34L-92 -10Q-86 -36 -62 -36Z" fill="{DARK}"/>
        {neon('M-62 -36H62Q86 -36 92 -10L102 34Q105 56 86 56Q73 56 63 42L51 26H-51L-63 42Q-73 56 -86 56Q-105 56 -102 34L-92 -10Q-86 -36 -62 -36Z', acc, 2.4, .08)}
        <path d="M-58 -16V4M-68 -6H-48" stroke="#dfe4ff" stroke-width="5" stroke-linecap="round"/>
        <circle cx="58" cy="-18" r="5" fill="{acc2}"/><circle cx="72" cy="-6" r="5" fill="{PINK}"/><circle cx="44" cy="-6" r="5" fill="{GREEN}"/><circle cx="58" cy="6" r="5" fill="{AMBER}"/>
        <circle cx="-24" cy="12" r="9" fill="none" stroke="#dfe4ff" stroke-width="2"/><circle cx="24" cy="12" r="9" fill="none" stroke="#dfe4ff" stroke-width="2"/>
        <rect x="-9" y="-22" width="18" height="5" rx="2.5" fill="{acc}"/>
        {bob(5, 4)}
      </g>
    </g>'''
    return base(mountains=False, car=False, back=pills + flow + tiles, front=pad)


# --------------------------------------------------------------------------- Decky Manager

def decky(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    x, y = 70, 212
    status = (panel(x, y, 280, 118, acc)
              + f'<circle cx="{x + 22}" cy="{y + 27}" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
              + mono(x + 36, y + 32, 'Decky Loader', 15, '#f4f8ff', '700') + mono(x + 236, y + 32, 'running', 12.5, GREEN, anchor='end')
              + mono(x + 16, y + 62, 'Auto-update', 12.5, '#aab2c8')
              + f'<rect x="{x + 16}" y="{y + 72}" width="248" height="7" rx="3.5" fill="#fff" fill-opacity=".1"/>'
                f'<rect x="{x + 16}" y="{y + 72}" width="0" height="7" rx="3.5" fill="{acc}"><animate attributeName="width" values="0;248;248;0" keyTimes="0;.7;.95;1" dur="5s" repeatCount="indefinite"/></rect>'
              + ''.join(f'<rect x="{x + 16 + i * 84}" y="{y + 90}" width="76" height="18" rx="9" fill="none" stroke="{acc}" stroke-opacity=".5"/>'
                        + mono(x + 54 + i * 84, y + 103, t, 10.5, '#cdd4ea', anchor='middle') for i, t in enumerate(['70 KB', 'no deps', 'EN / IT'])))
    # the plug that goes into its socket
    plug = f'''<g transform="translate(0,270)">
      <rect x="1040" y="-44" width="70" height="88" rx="14" fill="#05050e" fill-opacity=".85" stroke="{acc2}" stroke-width="2.2"/>
      <rect x="1052" y="-22" width="16" height="8" rx="3" fill="{acc2}" fill-opacity=".5"/><rect x="1052" y="14" width="16" height="8" rx="3" fill="{acc2}" fill-opacity=".5"/>
      <circle cx="1040" cy="0" r="10" fill="none" stroke="#fff" stroke-width="2" opacity="0">
        <animate attributeName="r" values="6;34" keyTimes="0;1" dur="4s" begin="1.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values=".9;0;0" keyTimes="0;.25;1" dur="4s" begin="1.6s" repeatCount="indefinite"/></circle>
      <g>
        <animateTransform attributeName="transform" type="translate" values="-150 0;0 0;0 0;-150 0" keyTimes="0;.4;.85;1" dur="4s" calcMode="spline" keySplines=".5 0 .3 1;0 0 1 1;.5 0 .5 1" repeatCount="indefinite"/>
        <path d="M814 0H960" stroke="{acc}" stroke-width="9" stroke-opacity=".2" stroke-linecap="round"/><path d="M814 0H960" stroke="{acc}" stroke-width="3.4" stroke-linecap="round"/>
        <path d="M1016 -22H1038M1016 18H1038" stroke="#dfe4ff" stroke-width="7" stroke-linecap="round"/>
        <rect x="958" y="-36" width="60" height="72" rx="16" fill="{DARK}"/>
        <rect x="958" y="-36" width="60" height="72" rx="16" fill="{acc}" fill-opacity=".14" stroke="{acc}" stroke-width="2.4"/>
        <path d="M974 -14V14M988 -14V14M1002 -14V14" stroke="{acc}" stroke-width="2" stroke-opacity=".7" stroke-linecap="round"/>
      </g>
    </g>'''
    tiles = ''
    for i in range(6):
        tx, ty = -84 + (i % 3) * 58, -30 + (i // 3) * 38
        col = acc if i % 2 == 0 else acc2
        a = .05 + i * .11
        tiles += (f'<rect x="{tx}" y="{ty}" width="52" height="32" rx="6" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".45"/>'
                  f'<rect x="{tx}" y="{ty}" width="52" height="32" rx="6" fill="{col}" opacity="0">'
                  f'<animate attributeName="opacity" values="0;0;.75;.75;0" keyTimes="0;{a:.2f};{a + .05:.2f};.9;1" dur="7s" repeatCount="indefinite"/></rect>')
    deck = f'''<g transform="translate(600,466)">
      <ellipse cx="0" cy="72" rx="190" ry="11" fill="{acc}" opacity=".28" filter="url(#b10)"/>
      <g>
        <rect x="-186" y="-64" width="372" height="128" rx="44" fill="{DARK}"/>
        <rect x="-186" y="-64" width="372" height="128" rx="44" fill="{acc}" fill-opacity=".07" stroke="{acc}" stroke-width="2.4"/>
        <rect x="-98" y="-52" width="196" height="104" rx="8" fill="#03040a" stroke="#fff" stroke-opacity=".18"/>
        <rect x="-84" y="-44" width="60" height="6" rx="3" fill="#dfe4ff" fill-opacity=".7"/><circle cx="80" cy="-41" r="3.5" fill="{GREEN}"/>
        {tiles}
        <circle cx="-142" cy="-20" r="16" fill="none" stroke="#dfe4ff" stroke-width="2.2"/><circle cx="-142" cy="-20" r="6" fill="#dfe4ff" fill-opacity=".5"/>
        <path d="M-142 16V40M-154 28H-130" stroke="#dfe4ff" stroke-width="6" stroke-linecap="round"/>
        <circle cx="142" cy="26" r="14" fill="none" stroke="#dfe4ff" stroke-width="2.2"/><circle cx="142" cy="26" r="5" fill="#dfe4ff" fill-opacity=".5"/>
        <circle cx="142" cy="-36" r="5" fill="{acc2}"/><circle cx="156" cy="-22" r="5" fill="{acc}"/><circle cx="128" cy="-22" r="5" fill="{AMBER}"/><circle cx="142" cy="-8" r="5" fill="{GREEN}"/>
        {bob(4, 4.5)}
      </g>
    </g>'''
    return base(mountains=False, car=False, back=status + plug, front=deck)


# --------------------------------------------------------------------------- feather-repo

def feather(cfg, folder):
    acc, acc2 = cfg['acc'], cfg['acc2']
    defs = back = ''
    spots = [('skiapex-ios', 128), ('TrackLap', 290), ('shadowwear-ios', 810), ('quaderno-appunti-ios', 972)]
    for i, (repo, x) in enumerate(spots):
        path = os.path.join(os.path.dirname(folder), repo, 'icon.svg')
        if not os.path.exists(path):
            continue
        d, body = embed(path, x, 226, 100, 23, f'k{i}')
        defs += d
        back += (f'<g><rect x="{x - 6}" y="220" width="112" height="112" rx="29" fill="#05040c" opacity=".55"/>'
                 f'<rect x="{x - 3}" y="223" width="106" height="106" rx="26" fill="none" stroke="{acc if i % 2 == 0 else acc2}" stroke-width="6" opacity=".5" filter="url(#b6)"/>'
                 f'{body}{bob(7, 4 + i * .6, i * 1.1)}</g>')
    vane = 'M0 -92C32 -64 38 -12 17 46L0 66L-17 46C-38 -12 -32 -64 0 -92Z'
    barbs = ''.join(f'M0 {-66 + k * 22}L{20 + (k % 2) * 4} {-80 + k * 22}M0 {-66 + k * 22}L{-20 - (k % 2) * 4} {-80 + k * 22}' for k in range(5))
    fe = f'''<g transform="translate(600,456)">
      <ellipse cx="0" cy="74" rx="96" ry="8" fill="{acc}" opacity=".28" filter="url(#b10)">
        <animate attributeName="rx" values="96;70;96" dur="5s" repeatCount="indefinite"/></ellipse>
      <g>
        <animateTransform attributeName="transform" type="translate" values="-26 -6;26 6;-26 -6" keyTimes="0;.5;1" dur="5s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
        <g><animateTransform attributeName="transform" type="rotate" values="36;14;36" keyTimes="0;.5;1" dur="5s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
          <path d="{vane}" fill="{DARK}"/>{neon(vane, acc, 2.4, .12)}
          <path d="{barbs}" fill="none" stroke="{acc}" stroke-width="1.5" stroke-opacity=".75" stroke-linecap="round"/>
          <path d="M0 -92V100" stroke="{acc2}" stroke-width="7" stroke-opacity=".25" stroke-linecap="round"/>
          <path d="M0 -92V100" stroke="{acc2}" stroke-width="2.6" stroke-linecap="round"/>
        </g>
      </g>
    </g>'''
    return base(mountains=False, car=False, defs=defs, back=back, front=fe)


SCENES = dict(road=road, ski=ski, track=track, wear=wear, notes=notes, garage=garage, perf=perf,
              steam=steam, decky=decky, feather=feather)
