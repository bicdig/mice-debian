#!/usr/bin/env python3
"""生成 Mice 图标主题、Logo 和壁纸（需要 rsvg-convert）。改完颜色后重新运行即可。"""
import pathlib, subprocess, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
THEME = ROOT/'assets/icons/Mice'
R,Y,G,B,P,O,K='#e8776b','#f2c14e','#7fb77e','#6fa8dc','#b08bd1','#f29a5c','#4f4a55'
FOLDER='#a9bfd1'
def f(d,c): return f'<path d="{d}" fill="{c}" stroke="{K}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
def l(d,c=K,w=3): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def o(x,y,r,c): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{K}" stroke-width="2.5"/>'
ART={
'files':f('M20 30H42L50 38H80V74H20Z',Y)+f('M20 48H80V74H20Z',O),
'browser':o(50,50,31,B)+f('M30 36Q46 26 52 38Q44 50 32 48ZM56 56Q74 52 72 66Q62 78 54 70Z',G),
'terminal':f('M18 24H82V76H18Z','#5d5866')+l('M30 40L40 50L30 60',G,5)+l('M48 62H66',Y,5),
'mail':f('M18 30H82V72H18Z',B)+f('M18 30L50 54L82 30Z','#a8cdec')+o(76,30,8,R),
'music':l('M40 68V30L72 22V60',K,4)+o(32,69,9,R)+o(64,62,9,P)+l('M40 40L72 32',O,6),
'photos':f('M20 22H80V78H20Z','#a8d8ef')+o(64,37,8,Y)+f('M20 78L40 48L56 68L64 58L80 78Z',G),
'settings':l('M50 17V83M17 50H83M27 27L73 73M73 27L27 73',P,10)+o(50,50,22,P)+o(50,50,9,'#fff'),
'store':f('M24 40H76L72 80H28Z',R)+l('M38 46V32Q50 14 62 32V46')+o(50,61,8,Y),
'calendar':f('M20 26H80V78H20Z','#fff')+f('M20 26H80V42H20Z',R)+l('M34 18V32M66 18V32')+o(38,58,6,B)+o(62,62,6,G),
'notes':f('M26 18H74V82H26Z','#fbe38e')+l('M36 36H64M36 50H64M36 64H52',O)+f('M60 76L82 42L90 48L68 80L58 84Z',R),
'calculator':f('M26 16H74V84H26Z',G)+f('M34 24H66V40H34Z','#fff')+o(39,55,5,Y)+o(61,55,5,R)+o(39,71,5,B)+o(61,71,5,P),
'camera':f('M16 34H34L40 24H60L66 34H84V76H16Z',P)+o(50,55,15,B)+o(50,55,6,'#fff')+o(74,42,3,Y)}
NAMES={
'files':['org.gnome.Nautilus','system-file-manager'],
'browser':['firefox-esr','firefox','org.mozilla.firefox','org.gnome.Epiphany','web-browser','chromium'],
'terminal':['org.gnome.Terminal','org.gnome.Console','org.gnome.Ptyxis','utilities-terminal'],
'mail':['org.gnome.Evolution','evolution','thunderbird','org.gnome.Geary'],
'music':['org.gnome.Music','rhythmbox','org.gnome.Rhythmbox3'],
'photos':['org.gnome.Loupe','org.gnome.eog','org.gnome.Photos','shotwell','org.gnome.Shotwell'],
'settings':['org.gnome.Settings','preferences-system','gnome-control-center'],
'store':['org.gnome.Software','gnome-software'],
'calendar':['org.gnome.Calendar'],
'notes':['org.gnome.TextEditor','accessories-text-editor','org.gnome.gedit'],
'calculator':['org.gnome.Calculator','accessories-calculator'],
'camera':['org.gnome.Snapshot','org.gnome.Cheese','camera-photo']}
CRAYON='<filter id="c" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.5" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency=".75" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2 2.2" result="m"/><feComposite in="d" in2="m" operator="in"/></filter>'
def svg(body,w=100,h=100,px=(256,256)):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{px[0]}" height="{px[1]}" viewBox="0 0 {w} {h}">{body}</svg>'
def render(s,out):
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',suffix='.svg') as t:
        t.write(s); t.flush()
        subprocess.run(['rsvg-convert',t.name,'-o',str(out)],check=True)
def mouse(color='#000',w=5):
    return (f'<g fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">'
      '<path d="M94 66C78 38 56 30 38 36C16 44 14 68 30 74H72C84 74 92 72 94 66Z"/><path d="M52 34C48 14 74 14 70 40"/>'
      f'<path d="M26 72C10 80 4 66 8 54"/><circle cx="74" cy="57" r="1.8" fill="{color}"/></g>')
import sys; sys.path.insert(0,str(ROOT/'tools'))
from art import ART as art_set, tile as art_tile
for key,art in ART.items():
    body=CRAYON+f'<g filter="url(#c)"><rect x="5" y="5" width="90" height="90" rx="23" fill="#fffdf9" stroke="#d9d2c7" stroke-width="1.5"/>{art}</g>'
    for n in NAMES[key]: render(art_tile(art_set[key]),THEME/f'256x256/apps/{n}.png')
def folder(mark='',fill=FOLDER):
    front='M6 30Q6 24 13 24H79Q86 24 86 30V58Q86 66 78 66H14Q6 66 6 58Z'
    body=(CRAYON+f'<g filter="url(#c)"><g transform="translate(4 14)" stroke="{K}" stroke-width="2" stroke-linejoin="round">'
      f'<path d="M6 14Q6 6 14 6H32Q37 6 40 11L44 16H78Q86 16 86 24V58Q86 66 78 66H14Q6 66 6 58Z" fill="{fill}"/>'
      f'<path d="{front}" fill="{fill}"/><path d="{front}" fill="#fff" fill-opacity=".28"/>{mark}</g></g>')
    return svg(body)
def m(d): return l(d,'#fff',3.5)
PLACES={'folder':'','inode-directory':'','folder-documents':m('M36 36H56M36 45H56M36 54H48'),
'folder-download':m('M46 33V54M37 46L46 55L55 46'),'folder-music':m('M42 54V36L56 32V50M42 54h-6M56 50h-6'),
'folder-pictures':m('M32 54L42 40L49 49L54 44L60 54Z'),'folder-videos':m('M39 34V56L57 45Z'),
'user-home':m('M32 46L46 34L60 46M37 45V56H55V45'),'user-desktop':m('M32 36H60V52H32ZM40 58H52'),
'folder-publicshare':'','folder-templates':'','folder-remote':''}
for n,mk in PLACES.items(): render(folder(mk),THEME/f'256x256/places/{n}.png')
for n,extra in [('user-trash',''),('user-trash-full',f('M34 26L44 14L56 22L66 16L68 30H32Z','#fff'))]:
    art=extra+f('M28 32H72L68 84H32Z','#d5dde5')+f('M22 24H78V34H22Z',FOLDER)+l('M42 44V72M58 44V72')
    render(svg(CRAYON+f'<g filter="url(#c)">{art}</g>'),THEME/f'256x256/places/{n}.png')
(THEME/'index.theme').write_text('''[Icon Theme]
Name=Mice
Comment=Mice crayon icons
Inherits=Adwaita,hicolor
Directories=256x256/apps,256x256/places

[256x256/apps]
Size=256
MinSize=16
MaxSize=512
Type=Scalable
Context=Applications

[256x256/places]
Size=256
MinSize=16
MaxSize=512
Type=Scalable
Context=Places
''')
(ROOT/'extension/mice@mice-linux/mouse.svg').write_text(svg(mouse(w=7),px=(64,64)))
wall=('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#dfe6ec"/><stop offset="1" stop-color="#f1efea"/></linearGradient></defs>'
 '<rect width="1920" height="1200" fill="url(#g)"/><filter id="s" x="-1" y="-1" width="3" height="3"><feGaussianBlur stdDeviation="35"/></filter><g filter="url(#s)" opacity=".75"><circle cx="760" cy="1150" r="150" fill="#8faabd"/><circle cx="1150" cy="1180" r="130" fill="#c9b4a8"/><circle cx="1500" cy="40" r="180" fill="#a9bfd1"/><circle cx="250" cy="20" r="130" fill="#d5c3b4"/></g><g transform="translate(610 250) scale(7)" opacity=".10">'+mouse('#3a3c42',4)+'</g>')
render(svg(wall,1920,1200,(2880,1800)),ROOT/'assets/mice-wallpaper.png')
print('assets ok')
