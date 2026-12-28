#!/usr/bin/env python3
"""Restore only Mice-managed dconf keys that still have their installed values."""
import ast
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or pathlib.Path.home() / '.local/state') / 'mice'
CONFIG = ROOT / 'config/mice.dconf'
BEFORE = STATE / 'dconf-before.json'
APPLIED = STATE / 'dconf-applied.json'
EXTENSIONS = (
    'mice@mice-linux',
    'dash-to-dock@micxgx.gmail.com',
    'blur-my-shell@aunetx',
    'hidetopbar@mathieu.bidon.ca',
    'ubuntu-dock@ubuntu.com',
)
ARRAY_KEYS = (
    '/org/gnome/shell/enabled-extensions',
    '/org/gnome/shell/disabled-extensions',
)


def config_keys():
    keys = set()
    section = ''
    for line in CONFIG.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
        elif '=' in line and section:
            key = line.split('=', 1)[0].strip()
            keys.add(f'/{section}/{key}')
    keys.update(ARRAY_KEYS)
    keys.add('/org/gnome/shell/disable-user-extensions')
    keys.add('/org/gnome/shell/favorite-apps')
    return sorted(keys)


def dconf_read(key):
    value = subprocess.check_output(['dconf', 'read', key], text=True).strip()
    return value or None


def dconf_write(key, value):
    if value is None:
        subprocess.run(['dconf', 'reset', key], check=True)
    else:
        subprocess.run(['dconf', 'write', key, value], check=True)


def parse_dump(path):
    values = {}
    section = ''
    if not path.exists():
        return values
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
        elif '=' in line and section:
            name, value = line.split('=', 1)
            values[f'/{section}/{name.strip()}'] = value.strip() or None
    return values


def save_json(path, values):
    STATE.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(values, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def capture_before(legacy_dump=None):
    if legacy_dump:
        dumped = parse_dump(pathlib.Path(legacy_dump))
        values = {key: dumped.get(key) for key in config_keys()}
    else:
        values = {key: dconf_read(key) for key in config_keys()}
    save_json(BEFORE, values)


def capture_applied():
    save_json(APPLIED, {key: dconf_read(key) for key in config_keys()})


def parse_array(raw):
    if not raw:
        return []
    raw = raw.strip()
    if raw.startswith('@as '):
        raw = raw[4:]
    value = ast.literal_eval(raw)
    return value if isinstance(value, list) else []


def array_state(enabled, disabled, extension):
    return extension in enabled, extension in disabled


def write_array(key, values):
    if values:
        dconf_write(key, repr(values))
    else:
        dconf_write(key, None)


def fallback_expected(before):
    share = os.environ.get('XDG_DATA_HOME') or str(pathlib.Path.home() / '.local/share')
    expected = {}
    section = ''
    for line in CONFIG.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
        elif '=' in line and section:
            name, value = line.split('=', 1)
            key = f'/{section}/{name.strip()}'
            value = value.strip().replace('@SHARE@', share)
            if '@INTELLIHIDE@' in value:
                expected[key] = [value.replace('@INTELLIHIDE@', 'true'), value.replace('@INTELLIHIDE@', 'false')]
            else:
                expected[key] = [value]
    expected['/org/gnome/shell/disable-user-extensions'] = ['false']
    original_favorites = before.get('/org/gnome/shell/favorite-apps')
    if original_favorites is not None:
        favorites = parse_array(original_favorites)
        ubuntu_favorites = [
            'nemo.desktop' if item == 'org.gnome.Nautilus.desktop' else item
            for item in favorites
        ]
        if 'nemo.desktop' not in ubuntu_favorites:
            ubuntu_favorites.insert(0, 'nemo.desktop')
        expected['/org/gnome/shell/favorite-apps'] = [original_favorites, repr(ubuntu_favorites)]
    return expected


def restore():
    if BEFORE.exists():
        before = json.loads(BEFORE.read_text(encoding='utf-8'))
    else:
        before = {key: parse_dump(STATE / 'backup.dconf').get(key) for key in config_keys()}

    applied = json.loads(APPLIED.read_text(encoding='utf-8')) if APPLIED.exists() else {}
    fallback = fallback_expected(before) if not applied else {}

    for key in config_keys():
        if key in ARRAY_KEYS:
            continue
        if key in applied:
            expected_values = [applied[key]]
        else:
            expected_values = fallback.get(key, [])
        if not expected_values or dconf_read(key) not in expected_values:
            continue
        dconf_write(key, before.get(key))

    old_enabled = parse_array(before.get(ARRAY_KEYS[0]))
    old_disabled = parse_array(before.get(ARRAY_KEYS[1]))
    current_enabled_raw = dconf_read(ARRAY_KEYS[0])
    current_disabled_raw = dconf_read(ARRAY_KEYS[1])
    current_enabled = parse_array(current_enabled_raw)
    current_disabled = parse_array(current_disabled_raw)
    applied_enabled = parse_array(applied.get(ARRAY_KEYS[0])) if applied else EXTENSIONS
    applied_disabled = parse_array(applied.get(ARRAY_KEYS[1])) if applied else []

    for extension in EXTENSIONS:
        current_state = array_state(current_enabled, current_disabled, extension)
        expected_state = array_state(applied_enabled, applied_disabled, extension)
        if current_state != expected_state:
            continue
        original_state = array_state(old_enabled, old_disabled, extension)
        current_enabled = [item for item in current_enabled if item != extension]
        current_disabled = [item for item in current_disabled if item != extension]
        if original_state[0]:
            current_enabled.append(extension)
        if original_state[1]:
            current_disabled.append(extension)

    if current_enabled != parse_array(current_enabled_raw):
        write_array(ARRAY_KEYS[0], current_enabled)
    if current_disabled != parse_array(current_disabled_raw):
        write_array(ARRAY_KEYS[1], current_disabled)


if __name__ == '__main__':
    command = sys.argv[1] if len(sys.argv) > 1 else ''
    if command == 'capture-before':
        capture_before(sys.argv[2] if len(sys.argv) > 2 else None)
    elif command == 'capture-applied':
        capture_applied()
    elif command == 'restore':
        restore()
    else:
        raise SystemExit('Usage: dconf_state.py capture-before [legacy-dump] | capture-applied | restore')
