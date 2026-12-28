#!/usr/bin/env python3
"""给可显示的应用生成独立 Mice 图标。用法: app_icons.py apply | restore

图标文件名按 desktop ID 唯一生成，并通过用户级启动文件覆盖引用，避免原图标名冲突。"""
import base64, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gio, Gtk, GdkPixbuf
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from art import match, tile

HOME = pathlib.Path.home()
DATA = pathlib.Path(os.environ.get('XDG_DATA_HOME') or HOME/'.local/share')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or HOME/'.local/state')/'mice'
APPS = DATA/'applications'; ICONS = DATA/'icons/Mice/256x256/apps'
MANIFEST = STATE/'apps.json'

def icon_file(app, theme):
    """Resolve the icon shipped by the application or the active icon theme."""
    icon = app.get_icon()
    if isinstance(icon, Gio.FileIcon):
        path = icon.get_file().get_path()
        if path and pathlib.Path(path).is_file(): return pathlib.Path(path)
    if isinstance(icon, Gio.ThemedIcon):
        for icon_name in icon.get_names():
            info = theme.lookup_icon(icon_name, 192, Gtk.IconLookupFlags.FORCE_SIZE)
            if info:
                path = info.get_filename()
                if path and pathlib.Path(path).is_file(): return pathlib.Path(path)
    return None

def original_icon_svg(path):
    """Keep the app's recognizable artwork and place it on a quiet Mice tile."""
    if '/icons/Mice/' in str(path):
        return None
    pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 176, 176, True)
    with tempfile.NamedTemporaryFile(suffix='.png') as image:
        pixbuf.savev(image.name, 'png', [], [])
        encoded = base64.b64encode(pathlib.Path(image.name).read_bytes()).decode('ascii')
    return ( '<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 100 100">'
      '<defs><filter id="s" x="-20%" y="-20%" width="140%" height="150%">'
      '<feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#514d58" flood-opacity=".18"/>'
      '</filter></defs><path d="M29 7.5Q50 5.5 71 7.5Q92 9 92.5 29Q94.5 50 92.5 71Q91 92 71 92.5Q50 94 29 92.5Q8 91 7.5 71Q6 50 7.5 29Q9 8 29 7.5Z" '
      'fill="#fffdf9" stroke="#827b73" stroke-width="1.2" filter="url(#s)"/>'
      '<path d="M18 35Q17 20 31 17M68 17Q82 17 83 31M83 68Q82 82 69 83M31 83Q18 82 17 68" '
      'fill="none" stroke="#ffffff" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>'
      f'<image x="18" y="18" width="64" height="64" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,{encoded}"/>'
      '</svg>')

def render(ident, name, used_art, categories, app, theme):
    source = icon_file(app, theme)
    if source:
        if '/icons/Mice/' in str(source):
            shutil.copy2(source, ICONS/f'{name}.png')
            return
        svg = original_icon_svg(source)
        with tempfile.NamedTemporaryFile('w', suffix='.svg') as t:
            t.write(svg); t.flush()
            subprocess.run(['rsvg-convert', t.name, '-o', str(ICONS/f'{name}.png')], check=True)
        return
    for salt in range(4096):
        svg = tile(match(ident, salt, categories))
        signature = hashlib.sha256(svg.encode('utf-8')).hexdigest()
        if signature in used_art:
            continue
        with tempfile.NamedTemporaryFile('w', suffix='.svg') as t:
            t.write(svg); t.flush()
            subprocess.run(['rsvg-convert', t.name, '-o', str(ICONS/f'{name}.png')], check=True)
        used_art.add(signature)
        return
    raise RuntimeError(f'无法为 {ident} 生成不重复图案')

def apply():
    restore()
    for d in (APPS, ICONS, STATE): d.mkdir(parents=True, exist_ok=True)
    Gtk.init_check([])
    theme = Gtk.IconTheme.get_default()
    theme.set_custom_theme('Mice')
    theme.rescan_if_needed()
    made, count, used_art = {}, 0, set()
    apps = sorted(Gio.AppInfo.get_all(), key=lambda app: app.get_id() or '')
    for app in apps:
        ident = app.get_id()
        if not ident or not app.should_show(): continue
        src = app.get_filename()
        if not src: continue
        count += 1
        categories = app.get_string('Categories') or ''
        slug = re.sub(r'[^a-zA-Z0-9_.-]+', '-', ident.removesuffix('.desktop')).strip('-.') or 'app'
        name = f"mice-app-{slug}-{hashlib.sha256(ident.encode('utf-8')).hexdigest()[:10]}"
        render(ident, name, used_art, categories, app, theme)
        text = pathlib.Path(src).read_text(encoding='utf-8')
        head = text.index('[Desktop Entry]'); end = text.find('\n[', head)
        end = len(text) if end < 0 else end
        main = text[head:end]
        main = re.sub(r'(?m)^Icon=.*$', f'Icon={name}', main) if re.search(r'(?m)^Icon=', main) else main.rstrip('\n') + f'\nIcon={name}\n'
        dst = APPS/ident; backup = None
        if dst.exists():
            backup = str(STATE/(ident + '.bak')); shutil.copy2(dst, backup)
        dst.write_text(text[:head] + main + text[end:], encoding='utf-8')
        made[ident] = backup
        MANIFEST.write_text(json.dumps(made))
    print(f'已为 {count} 个应用生成独立 Mice 图标并写入启动项')

def restore():
    if not MANIFEST.exists(): return
    for ident, backup in json.loads(MANIFEST.read_text()).items():
        dst = APPS/ident
        if backup and os.path.exists(backup): shutil.move(backup, dst)
        else: dst.unlink(missing_ok=True)
    MANIFEST.unlink()

{'apply': apply, 'restore': restore}[sys.argv[1]]()
