#!/usr/bin/env bash
# Mice 桌面安装脚本（Debian 13 GNOME）。用普通用户运行，不要加 sudo。
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
DOCK=smart; SKIP_APT=0
for a in "$@"; do case "$a" in
  --dock=smart) DOCK=smart ;;   # 被窗口挡住时隐藏（默认）
  --dock=hide)  DOCK=hide ;;    # 总是自动隐藏
  --skip-apt)   SKIP_APT=1 ;;
  *) echo "用法: ./install.sh [--dock=smart|hide] [--skip-apt]"; exit 1 ;;
esac; done
[ "$(id -u)" -ne 0 ] || { echo "请用普通用户运行，脚本需要时会自己调用 sudo。"; exit 1; }
[ -n "${DBUS_SESSION_BUS_ADDRESS:-}" ] || { echo "请在 GNOME 桌面里打开终端运行（不要用 SSH）。"; exit 1; }
. /etc/os-release
if [ "${ID:-}" != debian ] || [ "${VERSION_ID:-}" != 13 ]; then
  read -rp "本脚本按 Debian 13 编写，当前是 ${PRETTY_NAME:-未知}。仍要继续？[y/N] " r; [ "$r" = y ] || exit 1
fi
if [ "$SKIP_APT" = 0 ]; then
  sudo apt-get update
  sudo apt-get install -y gnome-shell-extension-dashtodock gnome-shell-extension-blur-my-shell \
    gnome-shell-extension-autohidetopbar gnome-sushi dconf-cli librsvg2-common librsvg2-bin python3-gi gir1.2-gtk-3.0 fonts-noto-cjk
fi
SHARE="${XDG_DATA_HOME:-$HOME/.local/share}"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/mice"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
APP_DIR="$SHARE/mice-desktop"
APP_LAUNCHERS="$SHARE/applications"
mkdir -p "$CFG/gtk-3.0" "$STATE" "$SHARE/icons" "$SHARE/backgrounds/mice" "$SHARE/gnome-shell/extensions" "$CFG/gtk-4.0" "$APP_DIR" "$APP_LAUNCHERS"
# 只在第一次安装时备份，重复运行不会覆盖原始设置
if [ ! -f "$STATE/backup.dconf" ]; then
  dconf dump /org/gnome/ > "$STATE/backup.dconf"
  [ -f "$CFG/gtk-4.0/gtk.css" ] && cp "$CFG/gtk-4.0/gtk.css" "$STATE/gtk.css.bak"
fi
# 升级安装时单独备份 GTK3 样式
[ -f "$STATE/gtk3.done" ] || { [ -f "$CFG/gtk-3.0/gtk.css" ] && cp "$CFG/gtk-3.0/gtk.css" "$STATE/gtk3.css.bak"; touch "$STATE/gtk3.done"; }
python3 tools/app_icons.py restore
rm -rf "$SHARE/icons/Mice" "$SHARE/gnome-shell/extensions/mice@mice-linux"
cp -r assets/icons/Mice "$SHARE/icons/"
cp assets/mice-wallpaper.png "$SHARE/backgrounds/mice/"
cp -r extension/mice@mice-linux "$SHARE/gnome-shell/extensions/"
install -m755 tools/mice-control-center.py "$APP_DIR/control-center.py"
install -m755 tools/mice-spotlight.py "$APP_DIR/spotlight.py"
install -m644 login.sh "$APP_DIR/login.sh"
cat > "$APP_LAUNCHERS/mice-desktop.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Mice 桌面个性化
Comment=设置 Mice 桌面外观、目录和聚焦搜索
Exec=python3 "$APP_DIR/control-center.py"
Icon=org.gnome.Settings
Terminal=false
Categories=Settings;DesktopSettings;
StartupNotify=true
DESKTOP
chmod 644 "$APP_LAUNCHERS/mice-desktop.desktop"
cp gtk/gtk.css "$CFG/gtk-4.0/gtk.css"
cp gtk/gtk3.css "$CFG/gtk-3.0/gtk.css"
python3 tools/user_dirs.py apply
python3 tools/app_icons.py apply
python3 "$APP_DIR/control-center.py" --install-shortcut
INTELLIHIDE=true; [ "$DOCK" = hide ] && INTELLIHIDE=false
sed -e "s|@SHARE@|$SHARE|g" -e "s|@INTELLIHIDE@|$INTELLIHIDE|g" config/mice.dconf | dconf load /
python3 "$APP_DIR/control-center.py" --apply-saved-settings
python3 - <<'PY'
import ast, subprocess
def get(k):
    s = subprocess.check_output(['dconf','read','/org/gnome/shell/'+k], text=True).strip()
    return ast.literal_eval(s.replace('@as ','')) if s else []
want = ['mice@mice-linux','dash-to-dock@micxgx.gmail.com','blur-my-shell@aunetx','hidetopbar@mathieu.bidon.ca']
on = get('enabled-extensions'); on += [u for u in want if u not in on]
off = [u for u in get('disabled-extensions') if u not in want]
for k,v in (('enabled-extensions',on),('disabled-extensions',off)):
    subprocess.run(['dconf','write','/org/gnome/shell/'+k, str(v) if v else '@as []'], check=True)
subprocess.run(['dconf','write','/org/gnome/shell/disable-user-extensions','false'], check=True)
PY
echo; echo "Mice 安装完成。请注销后重新登录一次。"
