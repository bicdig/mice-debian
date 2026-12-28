#!/usr/bin/env bash
# Mice 桌面：Ubuntu 24.04 安装脚本。用普通用户运行，不要加 sudo。
# 卸载同样用 uninstall.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" -ne 0 ] || { echo "请用普通用户运行。"; exit 1; }
[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ] || { echo "请在桌面里打开终端运行。"; exit 1; }
. /etc/os-release
[ "${ID:-}" = ubuntu ] && [ "${VERSION_ID:-}" = 24.04 ] || { echo "这个脚本只用于 Ubuntu 24.04。"; exit 1; }
if [ "${1:-}" != --skip-apt ]; then
  # 某个第三方软件源出错时不中断
  sudo apt-get update || true
  sudo apt-get install -y git gnome-shell-extension-ubuntu-dock gnome-sushi dconf-cli librsvg2-common librsvg2-bin python3-gi gir1.2-gtk-3.0 libglib2.0-bin fonts-noto-cjk nemo
else
  shift
fi
EXT="${XDG_DATA_HOME:-$HOME/.local/share}/gnome-shell/extensions"
mkdir -p "$EXT"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
# Ubuntu 仓库没有这两个扩展，从上游源码安装固定版本
git clone -q --depth 1 --branch v67 https://github.com/aunetx/blur-my-shell "$TMP/blur"
git clone -q https://github.com/tuxor1337/hidetopbar "$TMP/top"
git -C "$TMP/top" checkout -q 835f343cb00b3af9242ad6581413339c2ba24399
B="$EXT/blur-my-shell@aunetx"; T="$EXT/hidetopbar@mathieu.bidon.ca"
rm -rf "$B" "$T"
cp -r "$TMP/blur/src" "$B"
for x in metadata.json schemas resources; do [ -e "$TMP/blur/$x" ] && cp -r "$TMP/blur/$x" "$B/"; done
cp -r "$TMP/top" "$T"; rm -rf "$T/.git"
glib-compile-schemas "$B/schemas"
glib-compile-schemas "$T/schemas"
# Dock 使用 Ubuntu 自带的 ubuntu-dock，配置项与 Dash to Dock 相同
echo y | bash install.sh --skip-apt "$@"
python3 - <<'PY'
import ast, subprocess
for key, add in (('enabled-extensions', True), ('disabled-extensions', False)):
    s = subprocess.check_output(['dconf','read','/org/gnome/shell/'+key], text=True).strip()
    v = ast.literal_eval(s.replace('@as ','')) if s else []
    v = [u for u in v if u != 'ubuntu-dock@ubuntu.com']
    if add: v.append('ubuntu-dock@ubuntu.com')
    subprocess.run(['dconf','write','/org/gnome/shell/'+key, str(v) if v else '@as []'], check=True)
PY
# Ubuntu 自带的“文件”侧栏不能拖动，改用 Nemo
if command -v nemo >/dev/null; then
  xdg-mime default nemo.desktop inode/directory
  python3 - <<'PY'
import ast, subprocess
k='/org/gnome/shell/favorite-apps'
s=subprocess.check_output(['dconf','read',k],text=True).strip() or subprocess.check_output(['gsettings','get','org.gnome.shell','favorite-apps'],text=True).strip()
v=ast.literal_eval(s.replace('@as ','')) if s else []
v=['nemo.desktop' if a=='org.gnome.Nautilus.desktop' else a for a in v]
if 'nemo.desktop' not in v: v.insert(0,'nemo.desktop')
subprocess.run(['dconf','write',k,str(v)],check=True)
PY
fi
python3 tools/dconf_state.py capture-applied
