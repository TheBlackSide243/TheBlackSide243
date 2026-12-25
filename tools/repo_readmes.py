"""Rewrites the top and the bottom of each app README around the generated SVGs.

python -I readmes.py <folder with the repos> [repo ...]
Works from the README as it is in git (git show HEAD:...), so it can be run again.
"""
import subprocess
import sys

ROOT = sys.argv[1]
ME = 'https://github.com/TheBlackSide243'
HOME = 'https://link.tbsgaming.win'
D = 'docs/readme'


def load(repo, name):
    raw = subprocess.run(['git', '-C', f'{ROOT}/{repo}', 'show', f'HEAD:{name}'], capture_output=True, check=True).stdout
    eol = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').replace('\r\n', '\n'), eol


def store(repo, name, text, eol):
    with open(f'{ROOT}/{repo}/{name}', 'w', encoding='utf-8', newline='') as f:
        f.write(text.replace('\n', eol))
    print(f'{repo}/{name}: {text.count(chr(10))} lines')


def swap(text, old, new, count=1):
    if text.count(old) != count:
        raise SystemExit(f'expected {count} of {old[:60]!r}, found {text.count(old)}')
    return text.replace(old, new)


def img(src, alt, width='100%'):
    return f'<p align="center">\n  <img src="{D}/{src}" width="{width}" alt="{alt}">\n</p>'


def badge(label, message, color, logo=None, alt=None):
    def e(s):
        return s.replace('-', '--').replace('_', '__').replace(' ', '%20').replace('/', '%2F').replace('+', '%2B').replace('|', '%7C')
    q = f'?style=flat-square&labelColor=0b0c18' + (f'&logo={logo}&logoColor=white' if logo else '')
    return f'<img alt="{alt or label + " " + message}" src="https://img.shields.io/badge/{e(label)}-{e(message)}-{color}{q}">'


def release(repo, color, label):
    return (f'<a href="{ME}/{repo}/releases/latest"><img alt="{label}" '
            f'src="https://img.shields.io/github/v/release/TheBlackSide243/{repo}?style=flat-square&label={label}&labelColor=0b0c18&color={color}"></a>')


def row(*items):
    return '<p align="center">\n  ' + '\n  '.join(items) + '\n</p>'


def button(href, src, alt, width=270):
    return f'<a href="{href}"><img src="{D}/{src}" width="{width}" alt="{alt}"></a>'


RULE = f'<p align="center"><img src="{D}/rule.svg" width="100%" alt=""></p>'


def foot(line):
    return f'<p align="center"><img src="{D}/footer.svg" width="100%" alt=""></p>\n\n<p align="center">\n  <sub>{line}</sub>\n</p>\n'


FOOT_BOTH = foot(f'Le altre mie app · More of my apps: <a href="{ME}"><b>github.com/TheBlackSide243</b></a> · <a href="{HOME}">link.tbsgaming.win</a>')
FOOT_IT = foot(f'Le altre mie app: <a href="{ME}"><b>github.com/TheBlackSide243</b></a> · <a href="{HOME}">link.tbsgaming.win</a>')
FOOT_EN = foot(f'More of my apps: <a href="{ME}"><b>github.com/TheBlackSide243</b></a> · <a href="{HOME}">link.tbsgaming.win</a>')


def lang_bar(lang):
    name = {'it': 'Italiano', 'en': 'English'}[lang]
    return f'<a name="{name.lower()}"></a>\n{img(f"h-{lang}.svg", name)}'


# --------------------------------------------------------------------------- repos

def skiapex():
    repo, acc = 'skiapex-ios', '5CCFFF'
    t, eol = load(repo, 'README.md')
    head = '\n\n'.join([
        img('hero.svg', 'Ski Apex: il diario delle tue giornate sugli sci, per iPhone e Apple Watch · the diary of your days on skis'),
        img('ticker.svg', 'SwiftUI · iPhone · Apple Watch · GPS · barometro · MapKit · widget · iCloud · OpenStreetMap · Cloudflare Workers'),
        '<p align="center">\n  <b>Il diario delle tue giornate sugli sci, per iPhone.</b><br>\n  <i>The diary of your days on skis, for iPhone.</i>\n</p>',
        row(release(repo, acc, 'Ski%20Apex'),
            badge('iPhone', 'iOS 17+', acc, 'apple'),
            badge('Apple Watch', 'watchOS 10+', acc, 'apple'),
            badge('lingue', 'IT | EN', acc, alt='Italiano e inglese')),
        row(button('https://testflight.apple.com/join/Kszu8FAj', 'btn-testflight.svg', 'TestFlight'),
            button(f'{ME}/{repo}/releases/latest', 'btn-download.svg', 'Download .ipa')),
        '<p align="center">\n  <a href="#italiano"><b>Italiano</b></a> · <a href="#english"><b>English</b></a>\n</p>',
        lang_bar('it'),
    ])
    t = swap(t, '# Ski Apex\n\n**🇮🇹 Il diario delle tue giornate sugli sci, per iPhone.** · **🇬🇧 The diary of your days on skis, for iPhone.**\n\n---\n\n## Italiano\n', head + '\n')
    t = swap(t, '\n## English\n', '\n' + lang_bar('en') + '\n')
    t = swap(t, '\n---\n\n### Build\n', f'\n{RULE}\n\n### Build\n')
    t = t.rstrip('\n') + '\n\n' + FOOT_BOTH
    store(repo, 'README.md', t, eol)


def dl(repo, alt, latest=True):
    return row(button(f'{ME}/{repo}/releases' + ('/latest' if latest else ''), 'btn-download.svg', alt))


def end(t, foot_):
    return t.rstrip('\n') + '\n\n' + foot_


def tracklap():
    repo = 'TrackLap'
    for name, lang, foot_, tick in (('README.md', 'it', FOOT_IT, 'SwiftUI · iPhone · Android · ESP32 · Bluetooth LE · GPS a 10 Hz · delta in diretta · intermedi · drag'),
                                    ('README.en.md', 'en', FOOT_EN, 'SwiftUI · iPhone · Android · ESP32 · Bluetooth LE · 10 Hz GPS · live delta · sectors · drag')):
        t, eol = load(repo, name)
        t = swap(t, f'docs/readme/banner-{lang}.jpg', f'docs/readme/hero-{lang}.svg')
        t = swap(t, '</p>\n\n<p align="center">\n  <b>Italiano</b>' if lang == 'it' else '</p>\n\n<p align="center">\n  <a href="README.md">Italiano</a>',
                 '</p>\n\n' + img('ticker.svg', tick) + ('\n\n<p align="center">\n  <b>Italiano</b>' if lang == 'it' else '\n\n<p align="center">\n  <a href="README.md">Italiano</a>'))
        marker = '\n**TrackLap** '
        t = swap(t, marker, '\n' + dl(repo, 'Download', latest=False) + '\n' + marker)
        store(repo, name, end(t, foot_), eol)


def shadowwear():
    repo, acc = 'shadowwear-ios', 'FF7A2E'
    t, eol = load(repo, 'README.md')
    head = '\n\n'.join([
        img('hero.svg', "ShadowWear: il tuo armadio sull'iPhone · your wardrobe on your iPhone"),
        img('ticker.svg', 'SwiftUI · iPhone · Vision · meteo · outfit · valigia · server da tenere in casa · Node.js · Docker · Ollama'),
        row(release(repo, acc, 'ShadowWear'),
            badge('iPhone', 'iOS 17+', acc, 'apple'),
            badge('server', 'Docker', acc, 'docker'),
            badge('lingue', 'IT | EN', acc, alt='Italiano e inglese')),
        row(button('https://testflight.apple.com/join/vj1YwnYb', 'btn-testflight.svg', 'TestFlight'),
            button(f'{ME}/{repo}/releases/latest', 'btn-download.svg', 'Download .ipa')),
        '<p align="center">\n  <a href="#italiano"><b>Italiano</b></a> · <a href="#english"><b>English</b></a>\n</p>',
        lang_bar('it'),
    ])
    t = swap(t, '# ShadowWear\n\n**🇮🇹 Italiano** · [🇬🇧 English](#english)\n', head + '\n')
    t = swap(t, '---\n\n<a name="english"></a>\n\n# ShadowWear (English)\n', lang_bar('en') + '\n')
    store(repo, 'README.md', end(t, FOOT_BOTH), eol)


def appunti():
    repo, acc = 'quaderno-appunti-ios', 'FDE047'
    t, eol = load(repo, 'README.md')
    head = '\n\n'.join([
        img('hero.svg', 'Quaderno Appunti: note a mano per iPhone e iPad'),
        img('ticker.svg', 'SwiftUI · iPhone · iPad · Apple Pencil · PencilKit · PDF · iCloud Drive · ricerca nella scrittura'),
        row(release(repo, acc, 'Quaderno%20Appunti'),
            badge('iPhone e iPad', 'iOS 17+', acc, 'apple'),
            badge('Apple Pencil', 'PencilKit', acc),
            badge('lingue', 'IT | EN', acc, alt='Italiano e inglese')),
        row(button('https://testflight.apple.com/join/xCueWxv3', 'btn-testflight.svg', 'TestFlight'),
            button(f'{ME}/{repo}/releases/latest', 'btn-download.svg', 'Download .ipa')),
    ])
    t = swap(t, '# Quaderno Appunti\n', head + '\n')
    store(repo, 'README.md', end(t, FOOT_IT), eol)


def mygarage():
    repo, acc = 'mygarage-ios', 'FF4B2B'
    t, eol = load(repo, 'README.md')
    head = '\n\n'.join([
        img('hero.svg', 'MyGarage: il garage in tasca · the garage in your pocket'),
        img('ticker.svg', 'SwiftUI · iPhone · iPad · server da tenere in casa · Node.js · Docker · web'),
        row(button('https://testflight.apple.com/join/V8JVpJF8', 'btn-testflight.svg', 'TestFlight'),
            button(f'{ME}/{repo}/releases/latest', 'btn-download.svg', 'Download .ipa')),
        '<p align="center">\n  <a href="#italiano"><b>Italiano</b></a> · <a href="#english"><b>English</b></a>\n</p>',
        lang_bar('it'),
    ])
    t = swap(t, '<p align="center"><img src="server/web/icon.png" width="128" alt="MyGarage"></p>\n\n# MyGarage\n\n[Italiano](#italiano) · [English](#english)\n\n## Italiano\n', head + '\n')
    t = swap(t, '\n## English\n', '\n' + lang_bar('en') + '\n')
    store(repo, 'README.md', end(t, FOOT_BOTH), eol)


def perfoverlay():
    repo = 'perfoverlay-supreme'
    for name, lang, foot_, tick, old in (
            ('README.md', 'it', FOOT_IT, 'Windows 10 / 11 · C++ · Win32 · ETW · FPS · frame time · 1% low · CPU · GPU · VRAM · temperature · niente iniettato',
             "**[⬇ Scarica l'ultima versione](https://github.com/TheBlackSide243/perfoverlay-supreme/releases/latest)**"),
            ('README.en.md', 'en', FOOT_EN, 'Windows 10 / 11 · C++ · Win32 · ETW · FPS · frame time · 1% low · CPU · GPU · VRAM · temperatures · no injection',
             '**[⬇ Download the latest version](https://github.com/TheBlackSide243/perfoverlay-supreme/releases/latest)**')):
        t, eol = load(repo, name)
        alt = ('PerfOverlay Supreme: overlay delle prestazioni per Windows 10/11' if lang == 'it'
               else 'PerfOverlay Supreme: in-game performance overlay for Windows 10/11')
        t = swap(t, '# PerfOverlay Supreme\n', img(f'hero-{lang}.svg', alt) + '\n\n' + img('ticker.svg', tick) + '\n')
        t = swap(t, old, dl(repo, 'Download'))
        store(repo, name, end(t, foot_), eol)


def steamimporter():
    repo = 'steamimporter'
    for name, lang, foot_, tick in (('README.md', 'en', FOOT_EN, 'Windows · PowerShell · Steam · Xbox / UWP · Epic · GOG · Battle.net · Ubisoft · SteamGridDB'),
                                    ('README.it.md', 'it', FOOT_IT, 'Windows · PowerShell · Steam · Xbox / UWP · Epic · GOG · Battle.net · Ubisoft · SteamGridDB')):
        t, eol = load(repo, name)
        alt = ('SteamImporter: add non-Steam apps and games to your Steam library' if lang == 'en'
               else 'SteamImporter: app e giochi non Steam nella tua libreria Steam')
        t = swap(t, '# SteamImporter\n', img(f'hero-{lang}.svg', alt) + '\n\n' + img('ticker.svg', tick) + '\n\n' + dl(repo, 'Download') + '\n')
        store(repo, name, end(t, foot_), eol)


def decky():
    repo = 'decky-loader-windows'
    for name, lang, foot_, h1, old, alt in (
            ('README.md', 'en', FOOT_EN, '# Decky Manager for Windows\n', '[**⬇ Download the latest release**](../../releases/latest)',
             'Decky Manager for Windows: Decky Loader inside Steam Big Picture, in one tiny exe'),
            ('README.it.md', 'it', FOOT_IT, '# Decky Manager per Windows\n', "[**⬇ Scarica l'ultima versione**](../../releases/latest)",
             'Decky Manager per Windows: Decky Loader dentro Steam Big Picture, in un exe minuscolo')):
        t, eol = load(repo, name)
        t = swap(t, h1, img(f'hero-{lang}.svg', alt) + '\n\n'
                 + img('ticker.svg', 'Windows 10 / 11 · C# · Steam Big Picture · Decky Loader · auto-update · 70 KB · EN / IT') + '\n')
        t = swap(t, old, dl(repo, 'Download'))
        t = swap(t, '\n---\n', f'\n{RULE}\n')
        store(repo, name, end(t, foot_), eol)


def feather():
    repo = 'feather-repo'
    t, eol = load(repo, 'README.md')
    t = swap(t, '# TheBlackSide243 · Feather / AltStore source\n',
             img('hero.svg', 'TheBlackSide243 · Feather / AltStore source') + '\n\n'
             + img('ticker.svg', 'Feather · AltStore · Ski Apex · TrackLap · ShadowWear · Quaderno Appunti') + '\n')
    t = swap(t, '## 🇮🇹 Italiano\n', lang_bar('it') + '\n')
    t = swap(t, '## 🇬🇧 English\n', lang_bar('en') + '\n')
    store(repo, 'README.md', end(t, FOOT_BOTH), eol)


REPOS = {'skiapex-ios': skiapex, 'TrackLap': tracklap, 'shadowwear-ios': shadowwear, 'quaderno-appunti-ios': appunti,
         'mygarage-ios': mygarage, 'perfoverlay-supreme': perfoverlay, 'steamimporter': steamimporter,
         'decky-loader-windows': decky, 'feather-repo': feather}

if __name__ == '__main__':
    for r in (sys.argv[2:] or list(REPOS)):
        REPOS[r]()
