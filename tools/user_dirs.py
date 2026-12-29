#!/usr/bin/env python3
"""Keep XDG folders and Nemo/GTK sidebar bookmarks in sync."""
import os
import pathlib
import re
import shlex
import shutil
import sys
from urllib.parse import unquote, urlparse

HOME = pathlib.Path.home()
CONFIG = pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or HOME / '.config')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or HOME / '.local/state') / 'mice'
USER_DIRS = CONFIG / 'user-dirs.dirs'
BOOKMARKS = CONFIG / 'gtk-3.0/bookmarks'
BACKUPS = STATE / 'user-dir-backups'

DIRS = [
    ('DESKTOP', '桌面', 'Desktop'),
    ('DOCUMENTS', '文档', 'Documents'),
    ('DOWNLOAD', '下载', 'Downloads'),
    ('MUSIC', '音乐', 'Music'),
    ('PICTURES', '图片', 'Pictures'),
    ('VIDEOS', '视频', 'Videos'),
]

def backup_once():
    BACKUPS.mkdir(parents=True, exist_ok=True)
    marker = BACKUPS / 'captured'
    if marker.exists():
        return
    for name, path in (('user-dirs.dirs', USER_DIRS), ('bookmarks', BOOKMARKS)):
        target = BACKUPS / name
        if path.exists():
            shutil.copy2(path, target)
        else:
            (BACKUPS / f'{name}.absent').touch()
    marker.touch()

def chosen_dirs():
    use_chinese = os.environ.get('LANG', '').lower().startswith('zh')
    configured = configured_dirs()
    result = []
    for key, chinese, english in DIRS:
        cn_path, en_path = HOME / chinese, HOME / english
        saved = configured.get(key)
        if saved and saved.is_dir() and saved != HOME:
            path = saved
            if path == cn_path:
                label = chinese
            elif path == en_path:
                label = english
            else:
                label = chinese if use_chinese else english
        elif cn_path.is_dir():
            path, label = cn_path, chinese
        elif en_path.is_dir():
            path, label = en_path, english
        elif use_chinese:
            path, label = cn_path, chinese
        else:
            path, label = en_path, english
        path.mkdir(parents=True, exist_ok=True)
        result.append((key, path, label, chinese, english))
    return result

def configured_dirs():
    """Keep an existing valid XDG mapping when Mice is installed again."""
    configured = {}
    if not USER_DIRS.exists():
        return configured
    for line in USER_DIRS.read_text(encoding='utf-8').splitlines():
        match = re.match(r'^\s*XDG_([A-Z_]+)_DIR=(.*)\s*$', line)
        if not match:
            continue
        key, value = match.groups()
        if key not in {entry[0] for entry in DIRS}:
            continue
        try:
            raw = shlex.split(value)[0]
        except (ValueError, IndexError):
            continue
        raw = os.path.expandvars(raw).replace('$HOME', str(HOME))
        path = pathlib.Path(raw).expanduser()
        if not path.is_absolute():
            path = HOME / path
        if path.is_dir():
            configured[key] = path
    return configured

def write_user_dirs(entries):
    original = USER_DIRS.read_text(encoding='utf-8') if USER_DIRS.exists() else ''
    values = {key: f'$HOME/{path.relative_to(HOME).as_posix()}' for key, path, *_ in entries}
    lines = original.splitlines()
    replaced = set()
    output = []
    for line in lines:
        match = re.match(r'^\s*(XDG_[A-Z_]+_DIR)=', line)
        key = match.group(1)[4:-4] if match else None
        if key in values:
            output.append(f'{match.group(1)}="{values[key]}"')
            replaced.add(key)
        else:
            output.append(line)
    if not output:
        output = ['# Managed user folders for Mice']
    for key, value in values.items():
        if key not in replaced:
            output.append(f'XDG_{key}_DIR="{value}"')
    USER_DIRS.parent.mkdir(parents=True, exist_ok=True)
    USER_DIRS.write_text('\n'.join(output).rstrip() + '\n', encoding='utf-8')

def write_bookmarks(entries):
    BOOKMARKS.parent.mkdir(parents=True, exist_ok=True)
    existing = BOOKMARKS.read_text(encoding='utf-8').splitlines() if BOOKMARKS.exists() else []
    labels = {name for _, _, _, chinese, english in entries for name in (chinese, english)}
    standard_paths = {str(HOME / name) for _, _, _, chinese, english in entries for name in (chinese, english)}
    keep = []
    for line in existing:
        if not line.strip():
            continue
        fields = line.split(None, 1)
        uri = fields[0]
        label = fields[1] if len(fields) > 1 else ''
        path = unquote(urlparse(uri).path) if uri.startswith('file:') else ''
        if label in labels or path in standard_paths:
            continue
        keep.append(line)
    for _, path, label, *_ in entries:
        keep.append(f'{path.as_uri()} {label}')
    BOOKMARKS.write_text('\n'.join(keep) + '\n', encoding='utf-8')

def apply():
    backup_once()
    entries = chosen_dirs()
    write_user_dirs(entries)
    write_bookmarks(entries)
    print('XDG 用户目录和文件管理器侧栏已同步。')

def restore():
    if not (BACKUPS / 'captured').exists():
        return
    for name, path in (('user-dirs.dirs', USER_DIRS), ('bookmarks', BOOKMARKS)):
        backup = BACKUPS / name
        absent = BACKUPS / f'{name}.absent'
        if backup.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup, path)
        elif absent.exists():
            path.unlink(missing_ok=True)

if __name__ == '__main__':
    {'apply': apply, 'restore': restore}[sys.argv[1]]()
