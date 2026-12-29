#!/usr/bin/env bash
# 恢复安装 Mice 之前的设置
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/mice"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
[ -f "$STATE/backup.dconf" ] || { echo "没有找到备份，未做任何改动。"; exit 1; }
if [ -f "$SHARE/mice-desktop/control-center.py" ]; then
  python3 "$SHARE/mice-desktop/control-center.py" --remove-shortcut || true
  python3 "$SHARE/mice-desktop/control-center.py" --restore-aliases || true
fi
# 先清掉本脚本写过的键，再载入备份
python3 - <<'PY'
import subprocess
section = ''
for line in open('config/mice.dconf'):
    line = line.strip()
    if line.startswith('['): section = line[1:-1]
    elif '=' in line: subprocess.run(['dconf','reset',f'/{section}/{line.split("=")[0]}'], check=True)
for k in ('enabled-extensions','disabled-extensions','disable-user-extensions'):
    subprocess.run(['dconf','reset','/org/gnome/shell/'+k], check=True)
PY
if [ "$(xdg-mime query default inode/directory 2>/dev/null)" = nemo.desktop ]; then
  xdg-mime default org.gnome.Nautilus.desktop inode/directory; dconf reset /org/gnome/shell/favorite-apps
fi
dconf load /org/gnome/ < "$STATE/backup.dconf"
python3 tools/app_icons.py restore
python3 tools/user_dirs.py restore
if [ -f "$STATE/gtk3.css.bak" ]; then cp "$STATE/gtk3.css.bak" "$CFG/gtk-3.0/gtk.css"; elif [ -f "$STATE/gtk3.done" ]; then rm -f "$CFG/gtk-3.0/gtk.css"; fi
rm -rf "$SHARE/icons/Mice" "$SHARE/backgrounds/mice" "$SHARE/gnome-shell/extensions/mice@mice-linux" "$SHARE/mice-desktop" "$SHARE/applications/mice-desktop.desktop"
if [ -f "$STATE/gtk.css.bak" ]; then cp "$STATE/gtk.css.bak" "$CFG/gtk-4.0/gtk.css"; else rm -f "$CFG/gtk-4.0/gtk.css"; fi
rm -rf "$STATE"
echo "已恢复。注销后重新登录生效。（apt 安装的软件包保留未删）"
