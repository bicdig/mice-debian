#!/usr/bin/env python3
"""给本机所有应用生成白底图标。用法: app_icons.py apply | restore"""
import base64, os, pathlib, subprocess, sys, tempfile, shutil, json
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gio, GLib

HOME = pathlib.Path.home()
DATA = pathlib.Path(os.environ.get('XDG_DATA_HOME') or HOME/'.local/share')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or HOME/'.local/state')/'mice'
APPS = DATA/'applications'; ICONS = DATA/'icons/Mice/256x256/apps'
MANIFEST = STATE/'apps.json'

def p(d, w=5): return f'<path d="{d}" fill="none" stroke="#3a3c42" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def c(x, y, r): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#3a3c42" stroke-width="5"/>'
# (关键字, 图形)：按顺序匹配应用 ID
GLYPHS = [
 (('nautilus','nemo','files'), p('M22 32H42L50 40H78V70H22Z')),
 (('firefox','chrom','epiphany','browser','edge'), c(50,50,28)+p('M22 50H78M50 22C34 38 34 62 50 78C66 62 66 38 50 22')),
 (('terminal','ptyxis','console'), p('M28 34L44 50L28 66M52 66H72')),
 (('thunderbird','evolution','geary','mail'), p('M22 32H78V68H22ZM22 34L50 54L78 34')),
 (('rhythmbox','music'), p('M40 68V32L70 26V62')+c(33,68,7)+c(63,62,7)),
 (('loupe','eog','shotwell','photos','image-viewer'), p('M22 28H78V72H22ZM22 66L40 48L54 62L64 52L78 66')+c(62,40,4)),
 (('gnome.settings','control-center'), c(50,50,13)+p('M50 22V30M50 70V78M22 50H30M70 50H78M30 30L36 36M64 64L70 70M70 30L64 36M36 64L30 70')+c(50,50,22)),
 (('software','snap-store','app-center'), p('M28 40H72L68 76H32ZM40 40V34C40 20 60 20 60 34V40')),
 (('calendar',), p('M24 30H76V74H24ZM24 44H76M38 22V34M62 22V34')),
 (('texteditor','gedit','text-editor'), p('M30 22H62L72 32V78H30ZM40 42H62M40 54H62M40 66H52')),
 (('calculator',), p('M30 22H70V78H30ZM40 34H60M40 50H42M58 50H60M40 64H42M58 64H60')),
 (('snapshot','cheese','camera'), p('M22 36H36L42 28H58L64 36H78V72H22Z')+c(50,54,11)),
 (('totem','videos','vlc'), c(50,50,28)+p('M44 38V62L64 50Z')),
 (('evince','papers','document'), p('M26 24H74V76H26ZM36 38H64M36 50H64M36 62H50')),
 (('yelp','help'), c(50,50,28)+p('M42 42C42 30 58 30 58 42C58 50 50 50 50 58M50 68V69')),
 (('clocks',), c(50,50,28)+p('M50 32V50L62 58')),
 (('system-monitor','sysprof'), p('M20 54H34L42 32L56 70L64 50H80')),
 (('update','upgrade'), p('M72 42A24 24 0 1 0 74 58M74 26V44H56')),
]
CRAYON = '<filter id="f" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2" xChannelSelector="R" yChannelSelector="G"/></filter>'

def tile(inner):
    return ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="256" height="256" viewBox="0 0 100 100">'
            + CRAYON + '<rect x="5" y="5" width="90" height="90" rx="23" fill="#fff" stroke="#dcdcda" stroke-width="1.5"/>' + inner + '</svg>')

def original(icon, theme):
    try:
        if os.path.isabs(icon):
            from gi.repository import GdkPixbuf
            pb = GdkPixbuf.Pixbuf.new_from_file_at_size(icon, 192, 192)
        else:
            pb = theme.load_icon(icon, 192, Gtk.IconLookupFlags.FORCE_SIZE)
        ok, buf = pb.save_to_bufferv('png', [], [])
        data = base64.b64encode(buf).decode()
        return f'<image x="20" y="20" width="60" height="60" xlink:href="data:image/png;base64,{data}"/>'
    except (GLib.Error, AttributeError):
        return None

def apply():
    restore()
    theme = Gtk.IconTheme.new()
    theme.set_custom_theme('Yaru' if os.path.isdir('/usr/share/icons/Yaru') else 'Adwaita')
    APPS.mkdir(parents=True, exist_ok=True); ICONS.mkdir(parents=True, exist_ok=True); STATE.mkdir(parents=True, exist_ok=True)
    made = {}
    for app in Gio.AppInfo.get_all():
        ident = app.get_id()
        if not ident or not app.should_show(): continue
        src = app.get_filename(); icon = app.get_string('Icon')
        if not src or (icon or '').startswith('mice-'): continue
        low = ident.lower()
        art = next((g for keys, g in GLYPHS if any(k in low for k in keys)), None)
        inner = f'<g filter="url(#f)">{art}</g>' if art else (icon and original(icon, theme))
        if not inner:  # 读不到原图标时用通用图形
            inner = '<g filter="url(#f)">' + p('M28 28H46V46H28ZM54 28H72V46H54ZM28 54H46V72H28ZM54 54H72V72H54Z') + '</g>'
        name = 'mice-' + ident.removesuffix('.desktop')
        with tempfile.NamedTemporaryFile('w', suffix='.svg') as t:
            t.write(tile(inner)); t.flush()
            subprocess.run(['rsvg-convert', t.name, '-o', str(ICONS/f'{name}.png')], check=True)
        dst = APPS/ident; backup = None
        if dst.exists():
            backup = str(STATE/(ident + '.bak')); shutil.copy2(dst, backup)
        kf = GLib.KeyFile(); kf.load_from_file(src, GLib.KeyFileFlags.KEEP_COMMENTS | GLib.KeyFileFlags.KEEP_TRANSLATIONS)
        kf.set_string('Desktop Entry', 'Icon', name)
        dst.write_text(kf.to_data()[0])
        made[ident] = backup
        MANIFEST.write_text(json.dumps(made))
    print(f'已为 {len(made)} 个应用生成白底图标')

def restore():
    if not MANIFEST.exists(): return
    for ident, backup in json.loads(MANIFEST.read_text()).items():
        dst = APPS/ident
        if backup and os.path.exists(backup): shutil.move(backup, dst)
        else: dst.unlink(missing_ok=True)
    MANIFEST.unlink()

{'apply': apply, 'restore': restore}[sys.argv[1]]()
