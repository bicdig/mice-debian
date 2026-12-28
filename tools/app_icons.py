#!/usr/bin/env python3
"""给可显示的应用生成独立 Mice 图标。用法: app_icons.py apply | restore

图标文件名按 desktop ID 唯一生成，并通过用户级启动文件覆盖引用，避免原图标名冲突。"""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile
import gi
from gi.repository import Gio
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from art import match, tile

HOME = pathlib.Path.home()
DATA = pathlib.Path(os.environ.get('XDG_DATA_HOME') or HOME/'.local/share')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or HOME/'.local/state')/'mice'
APPS = DATA/'applications'; ICONS = DATA/'icons/Mice/256x256/apps'
MANIFEST = STATE/'apps.json'

def render(ident, name, used_art, categories):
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
        render(ident, name, used_art, categories)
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
