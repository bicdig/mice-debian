#!/usr/bin/env python3
"""给本机所有应用换上 Mice 图标。用法: app_icons.py apply | restore

优先只在图标主题里按名字覆盖，不改应用的启动文件。
只有图标写成绝对路径（常见于 snap）的应用，才复制启动文件并只改 Icon 这一行。"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile
import gi
from gi.repository import Gio
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from art import assign, tile

HOME = pathlib.Path.home()
DATA = pathlib.Path(os.environ.get('XDG_DATA_HOME') or HOME/'.local/share')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or HOME/'.local/state')/'mice'
APPS = DATA/'applications'; ICONS = DATA/'icons/Mice/256x256/apps'
MANIFEST = STATE/'apps.json'

def render(art, name):
    with tempfile.NamedTemporaryFile('w', suffix='.svg') as t:
        t.write(tile(art)); t.flush()
        subprocess.run(['rsvg-convert', t.name, '-o', str(ICONS/f'{name}.png')], check=True)

def apply():
    restore()
    for d in (APPS, ICONS, STATE): d.mkdir(parents=True, exist_ok=True)
    made, count = {}, 0
    apps = [a for a in Gio.AppInfo.get_all() if a.get_id() and a.should_show()]
    arts = assign([a.get_id() for a in apps])
    for app in apps:
        ident = app.get_id()
        src = app.get_filename(); icon = app.get_string('Icon') or ''
        count += 1
        if icon and not os.path.isabs(icon):
            render(arts[ident], re.sub(r'\.(png|svg|xpm)$', '', icon)); continue
        name = 'mice-' + ident.removesuffix('.desktop')
        render(arts[ident], name)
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
    print(f'已为 {count} 个应用换上图标（其中 {len(made)} 个需要复制启动文件）')

def restore():
    if not MANIFEST.exists(): return
    for ident, backup in json.loads(MANIFEST.read_text()).items():
        dst = APPS/ident
        if backup and os.path.exists(backup): shutil.move(backup, dst)
        else: dst.unlink(missing_ok=True)
    MANIFEST.unlink()

{'apply': apply, 'restore': restore}[sys.argv[1]]()
