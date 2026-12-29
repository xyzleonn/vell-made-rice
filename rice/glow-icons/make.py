#!/usr/bin/env python3
"""Draws the app icons of the style `glow`: a dark tile, a line drawing in the app's own color, lit from below.

make.py          writes one SVG for every icon name below. hypr/scripts/app-icons puts them to use.

The drawings are our own simple ones; those named after Lucide icons (ISC) are in lucide.json.
"""
import json, math, pathlib
OUT = pathlib.Path(__file__).resolve().parent
LUCIDE = json.loads((OUT / 'lucide.json').read_text())
RED = '#ef3b55'

def ray(a, r0, r1):
    a = math.radians(a); c, s = math.cos(a), math.sin(a)
    return f'M{12+c*r0:.2f} {12+s*r0:.2f}L{12+c*r1:.2f} {12+s*r1:.2f}'
def turned(points, n):
    out = ''
    for k in range(n):
        a = math.tau / n * k; c, s = math.cos(a), math.sin(a)
        q = [(12+(x-12)*c-(y-12)*s, 12+(x-12)*s+(y-12)*c) for x, y in points]
        out += 'M%.2f %.2f' % q[0] + 'C' + ' '.join('%.2f %.2f' % p for p in q[1:4]) + 'L%.2f %.2f' % q[4]
    return out
def line(*d): return ''.join(f'<path d="{x}"/>' for x in d)
def ring(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}"/>'
def dot(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none"/>'
def lucide(name): return ''.join('<' + tag + ''.join(f' {k}="{v}"' for k, v in at.items() if k != 'key') + '/>' for tag, at in LUCIDE[name])

EYE = 'M5 23Q46 25 46 53A20 20 0 0 1 6 53ZM17 52a9 9 0 1 0 18 0a9 9 0 1 0 -18 0Z'
VELL = f'<g transform="translate(2.4 1.9) scale(.192)" fill-rule="evenodd" fill="currentColor" stroke="none"><path d="{EYE}"/><path transform="translate(100 0) scale(-1 1)" d="{EYE}"/><path d="M42 71H58L50 82Z"/></g>'
DROP = 'M12 2.5c3.500 4.500 6.500 7.600 6.500 11.700a6.500 6.500 0 0 1-13 0C5.500 10.100 8.500 7 12 2.500Z'
FACE = 'M8.300 5.200C6.600 5.500 5.200 6 4.200 6.600 2.400 9.700 1.800 13 2.100 16.500c1.600 1.300 3.300 2 5 2.400l1.300-2.200c2.400.6 4.800.6 7.200 0l1.300 2.200c1.700-.4 3.400-1.100 5-2.400.3-3.500-.3-6.800-2.100-9.900-1-.6-2.400-1.100-4.100-1.400l-.8 1.600a14 14 0 0 0-5.800 0Z'
FOLDER = line('M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.900a2 2 0 0 1-1.690-.9L9.600 3.900A2 2 0 0 0 7.930 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z', 'M2 10.500h20')
PROMPT = line('m5 17 6-5.500L5 6', 'M13 18h6.500')
VOLUME = line('M11 4.700a.7.7 0 0 0-1.200-.5L6.400 7.600A1.400 1.400 0 0 1 5.400 8H3a1 1 0 0 0-1 1v6a1 1 0 0 0 1 1h2.400a1.400 1.400 0 0 1 1 .4l3.400 3.400a.7.7 0 0 0 1.200-.5Z', 'M16 9a5 5 0 0 1 0 6M19.400 18.400a9 9 0 0 0 0-12.800')

# names of the icon (as in Icon= of the app, or the file's name if that is a path): color, drawing
APPS = {
 'firefox': ('#ff8a3d', line('M19.300 6.200c1.200 1.700 1.900 3.700 1.900 5.900a9.200 9.200 0 1 1-17.200-4.600c.2-1.500.8-2.900 1.700-4 .2 1.200.7 2.100 1.500 2.800C8.600 5.200 10.300 4.800 12 4.900c-1.900 1-2.700 2.200-2.500 3.500', 'M9.500 8.400c-2 1.200-2.700 2.900-2.200 4.700a5 5 0 0 0 9.600.3c.6-2.200-.2-4-1.800-5.200-1.500-1.200-1.900-3-1.300-5.200 2.700.5 4.600 1.700 5.500 3.200')),
 'chromium': ('#6ea8ff', ring(12,12,9) + ring(12,12,3.7) + line('M12 8.300h8.200M8.800 13.850 4.700 6.750M15.200 13.850 11.100 20.950')),
 'helium-browser': ('#7f9bff', line(''.join(ray(a, 0, 8.500) for a in range(30, 390, 60)))),
 'spotify-launcher spotify': ('#3ddc78', line('M4.500 8.300c5-1.500 10.500-1 15 1.500', 'M5.700 12.500c4.200-1.200 8.700-.7 12.300 1.300', 'M6.900 16.500c3.200-.8 6.600-.5 9.500 1.100')),
 'org.xfce.thunar thunar system-file-manager dev.noctalia.luciole': ('#6cb6ff', FOLDER),
 'yazi': ('#ffc857', lucide('folder-tree')),
 'foot utilities-terminal': ('#c9d1d9', PROMPT),
 'zed': ('#7aa2ff', line('M3.500 17V5.500a2 2 0 0 1 2-2H18L6.500 15.500', 'M20.500 7v11.500a2 2 0 0 1-2 2H6L17.500 8.500')),
 'dev.zed.Delta': ('#a78bff', line('M12 3.500 21 19.500H3Z', 'M12 10.500 15.500 16.500')),
 'gvim vim nvim': ('#5fd08a', line('M3.500 4.500h6M14.500 4.500h6M6.500 4.500V20L20 4.500')),
 'micro': ('#8f8cff', line('M7 21V6M7 13.500c0 2.500 1.700 4 4.200 4S16 15.700 16 13V6M16 14.500c0 2 .8 3 2.500 3')),
 'org.gnome.Meld': ('#66d9c2', lucide('git-compare')),
 'vell-tile vell': ('#f2f1ec', VELL),
 'iris': (RED, line('M2.500 12C5 7.500 8.300 5.500 12 5.500s7 2 9.500 6.500c-2.500 4.500-5.800 6.500-9.500 6.500S5 16.500 2.500 12Z') + dot(12,12,3.1)),
 'scar': (RED, line('M4.500 19.500C9 17.500 15.500 11 19.500 4.500', 'm5.300 14.200 4.200 4.300M9 10.700l4.500 4.500M12.900 7l4.300 4.300')),
 'artery': (RED, line('M12 21.500V4', 'M12 15.500c0-4-5.500-3.500-6-9', 'M12 13c0-4 5.500-3.500 6-9.500', 'M7.200 10.200C5 10.700 3.500 10 2.800 8.200M16.900 9.200c1.800 1 3.500.6 4.600-1')),
 'blood-workspace bloodline': (RED, line(DROP, 'M9 14.500a3 3 0 0 0 3 3')),
 'bludcord': (RED, line(DROP, 'M10 17c1.300.9 2.700.9 4 0') + dot(9.6,13.6,1.150) + dot(14.4,13.6,1.150)),
 'vesktop discord': ('#8d96ff', line(FACE) + dot(8.800,12.200,1.500) + dot(15.200,12.200,1.500)),
 'rustcord': ('#ff7a45', line(FACE) + dot(8.800,12.200,1.500) + dot(15.200,12.200,1.500)),
 'claude-desktop': ('#e8825d', line(''.join(ray(a, 2.2, r) for a, r in zip(range(-90, 270, 30), [9.5, 8.6] * 6)))),
 'chatgpt': ('#d8d8d8', line(turned([(8.2,10.1),(8.2,2.4),(13.2,1.2),(16.0,4.6),(11.4,7.4)], 6))),
 'antigravity-app antigravity': ('#7cc4ff', line('M3 20.500C6.500 19 7.500 3.500 12 3.500s5.500 15.500 9 17', 'M8.300 15.500c1.200-3 2.200-4.300 3.700-4.300s2.500 1.300 3.700 4.300')),
 'steam': ('#7fb7e6', ring(15.6,8.4,4.9) + dot(15.6,8.4,1.9) + ring(7.4,17.2,3.3) + line('m2 11.800 3.700 2.500M10.700 16.700l3-3.700')),
 'EpicGamesLauncher': ('#d8d8d8', line('M6 2.500h12a1.500 1.500 0 0 1 1.500 1.500v13.500L12 21.500 4.500 17.500V4A1.500 1.500 0 0 1 6 2.500Z', 'M14.500 7h-5v8h5M9.500 11h4')),
 'osu-wine': ('#ff7ab8', ring(12,12,9) + ring(12,12,4.6) + dot(12,12,1.500)),
 'org.prismlauncher.PrismLauncher': ('#8fd16f', lucide('box')),
 'vkcube': ('#ff6b6b', lucide('box')),
 'vkcubepp': ('#ff6b6b', lucide('boxes')),
 'gay.pancake.lsfg-vk-ui': ('#ffd84d', line('M13.200 10.200a4.200 4.200 0 1 1 6.300-3.700l2.500 1.300-2.700 1.700c-.3.800-.8 1.400-1.300 1.900 1 1 1.500 2.200 1.500 3.600 0 3-2.500 5-5.500 5H9c-4 0-6.500-2.800-6.500-7.500 2 1.500 4 1.800 6 1.300 1.700-.4 3.300-1.600 4.700-3.600Z', 'M9 16c1.200.8 2.800.8 4 0') + dot(15.6,6.2,1.1)),
 'office-calendar': ('#ff6b6b', line('M5 4h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z', 'M8 2v4M16 2v4M3 9.500h18') + dot(16,15.600,1.700)),
 'accessories-notes': ('#ffd166', lucide('notebook-pen')),
 'org.pulseaudio.pavucontrol': ('#ff7ab8', VOLUME),
 'btop': ('#4fe0a0', line('M22 12h-2.500a2 2 0 0 0-1.900 1.500l-2.400 8.300a.25.25 0 0 1-.5 0L9.300 2.200a.25.25 0 0 0-.5 0L6.400 10.500A2 2 0 0 1 4.500 12H2')),
 'preferences-system': ('#b8c0cc', lucide('settings-2')),
 'application-x-executable': ('#b8c0cc', lucide('app-window')),
 'org.quickshell': ('#5fd08a', lucide('panels-top-left')),
 'org.xfce.about': ('#6cb6ff', lucide('info')),
 'system-reboot': ('#ffb35c', lucide('rotate-ccw')),
 'LimineSnapperSync': ('#66d9c2', lucide('history')),
 'btrfs-assistant': ('#ff9a4d', lucide('wrench')),
 'gparted': ('#ffb35c', lucide('hard-drive')),
 'cachyos-pi': ('#3fd6b0', lucide('package')),
 'org.cachyos.KernelManager': ('#3fd6b0', lucide('circuit-board')),
 'org.cachyos.scx-manager': ('#8f8cff', lucide('gauge')),
 'hwloc': ('#ff8f8f', lucide('cpu')),
 'io.github.ilya_zlobintsev.LACT': ('#ff6b6b', lucide('gpu')),
 'nvidia-settings': ('#9bdc4a', lucide('monitor-cog')),
 'org.openrgb.OpenRGB': ('#c78bff', lucide('lightbulb')),
 'localsend': ('#4fd3c4', lucide('radio')),
 'proton-vpn-logo': ('#9a86ff', line('M3.300 6.500 11 19.300a1.300 1.300 0 0 0 2.300-.1L21 6.300c.6-1.100-.1-2.300-1.400-2.300L4.700 4.200c-1.300 0-2 1.200-1.400 2.300Z', 'M8.300 7.900l6.200.1-3.200 5.700')),
 'org.chipass.ChiPass': ('#5fd08a', lucide('key-round')),
 'pinentry': ('#ffd166', lucide('lock')),
 'security-medium': ('#ffb35c', lucide('shield-alert')),
 'satty': ('#a78bff', lucide('scan')),
 'qemu': ('#ff9a4d', lucide('server')),
 'qv4l2': ('#6cb6ff', lucide('webcam')),
 'qvidcap': ('#6cb6ff', lucide('video')),
}

def icon(color, drawing):
    box = 'x="5" y="5" width="118" height="118" rx="30"'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128"><defs>'
        '<linearGradient id="t" x2="0" y2="1"><stop stop-color="#151515"/><stop offset="1" stop-color="#0c0c0c"/></linearGradient>'
        f'<radialGradient id="g" cx=".5" cy="1.050" r=".8"><stop stop-color="{color}" stop-opacity=".42"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
        f'<rect {box} fill="url(#t)"/><rect {box} fill="url(#g)"/><rect x="6.500" y="6.500" width="115" height="115" rx="28.500" fill="none" stroke="#2b2b2b" stroke-width="3"/>'
        f'<g transform="translate(22.600 22.600) scale(3.450)" color="{color}" fill="none" stroke="{color}" stroke-width="1.750" stroke-linecap="round" stroke-linejoin="round">{drawing}</g></svg>\n')

if __name__ == '__main__':
    for old in OUT.glob('*.svg'): old.unlink()
    for names, (color, drawing) in APPS.items():
        for name in names.split(): (OUT / f'{name}.svg').write_text(icon(color, drawing))
