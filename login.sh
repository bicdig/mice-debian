#!/usr/bin/env bash
# Mice 登录界面（Ubuntu 24.04 / 26.04）。用法: bash login.sh        安装
#                                   bash login.sh remove  还原
# 只改 GDM 的配置项（背景、Logo），不改系统主题文件。
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
CONF=/etc/gdm3/greeter.dconf-defaults
DIR=/usr/share/backgrounds/mice-login
[ -f "$CONF" ] || { echo "没有找到 $CONF，这个脚本只支持 Ubuntu 的 GDM。"; exit 1; }
remove_block() { sudo sed -i '/^# >>> mice/,/^# <<< mice/d' "$CONF"; }
if [ "${1:-}" = remove ]; then
  remove_block; sudo rm -rf "$DIR"; echo "登录界面已还原，重启后生效。"; exit 0
fi
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
MOUSE='<g fill="none" stroke="#34495a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M94 66C78 38 56 30 38 36C16 44 14 68 30 74H72C84 74 92 72 94 66Z"/><path d="M52 34C48 14 74 14 70 40"/><path d="M26 72C10 80 4 66 8 54"/><circle cx="74" cy="57" r="1.8" fill="#34495a"/></g>'
cat > "$TMP/bg.svg" <<SVG
<svg xmlns="http://www.w3.org/2000/svg" width="2880" height="1800" viewBox="0 0 1920 1200"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e7edf2"/><stop offset="1" stop-color="#c2ced8"/></linearGradient></defs><rect width="1920" height="1200" fill="url(#g)"/></svg>
SVG
cat > "$TMP/logo.svg" <<SVG
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 100 100">$MOUSE</svg>
SVG
rsvg-convert "$TMP/bg.svg" -o "$TMP/bg.png"
rsvg-convert "$TMP/logo.svg" -o "$TMP/logo.png"
sudo install -d -m755 "$DIR"
sudo install -m644 "$TMP/bg.png" "$TMP/logo.png" "$DIR/"
[ -f "$CONF.mice-bak" ] || sudo cp "$CONF" "$CONF.mice-bak"
remove_block
sudo tee -a "$CONF" >/dev/null <<CONFBLOCK
# >>> mice
[com/ubuntu/login-screen]
background-picture-uri='file://$DIR/bg.png'
background-color='#c2ced8'
background-size='cover'

[org/gnome/login-screen]
logo='$DIR/logo.png'
# <<< mice
CONFBLOCK
echo "登录界面已设置，重启后生效。"
