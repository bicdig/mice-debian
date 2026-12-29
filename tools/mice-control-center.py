#!/usr/bin/env python3
"""Mice desktop appearance, folder, login-screen and Spotlight controls."""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, Gtk

HOME = Path.home()
DATA = Path(os.environ.get("XDG_DATA_HOME", HOME / ".local/share"))
APP_DIR = DATA / "mice-desktop"
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", HOME / ".config")) / "mice" / "settings.json"
STATE = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local/state")) / "mice" / "desktop-control"
ALIAS_MANIFEST = STATE / "created-aliases.json"
SHORTCUT_PATH = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/mice-spotlight/"
SHORTCUT_SCHEMA = "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding"
DIRS = [
    ("DESKTOP", "桌面", "Desktop"),
    ("DOCUMENTS", "文档", "Documents"),
    ("DOWNLOAD", "下载", "Downloads"),
    ("MUSIC", "音乐", "Music"),
    ("PICTURES", "图片", "Pictures"),
    ("VIDEOS", "视频", "Videos"),
]


def backup(path):
    if path.exists():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(path, path.with_name(path.name + ".bak-" + stamp))


def set_folder_opacity(opacity):
    stylesheet = DATA / "gnome-shell" / "extensions" / "mice@mice-linux" / "stylesheet.css"
    if not stylesheet.is_file():
        raise RuntimeError("没有找到 Mice Shell 样式文件；请先安装 Mice 桌面。")
    text = stylesheet.read_text(encoding="utf-8")
    pattern = r"(\.app-folder-dialog \{ background-color: rgba\(250, 250, 249, )[0-9.]+(\);)"
    updated, count = re.subn(pattern, lambda match: match.group(1) + f"{float(opacity):.2f}" + match.group(2), text, count=1)
    if count != 1:
        raise RuntimeError("当前样式文件中没有找到软件夹透明度设置。")
    stylesheet.write_text(updated, encoding="utf-8")
    settings = {}
    if CONFIG.exists():
        try:
            settings = json.loads(CONFIG.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            settings = {}
    settings["folder_opacity"] = round(float(opacity), 2)
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def shortcut_settings():
    source = Gio.SettingsSchemaSource.get_default()
    schema = source.lookup(SHORTCUT_SCHEMA, True) if source else None
    if schema is None:
        raise RuntimeError("找不到 GNOME 自定义快捷键设置项。")
    return Gio.Settings.new_full(schema, None, SHORTCUT_PATH)


def shortcut_enabled():
    try:
        root = Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys")
        return SHORTCUT_PATH in root.get_strv("custom-keybindings")
    except Exception:
        return False


def configure_shortcut(enabled):
    root = Gio.Settings.new("org.gnome.settings-daemon.plugins.media-keys")
    paths = root.get_strv("custom-keybindings")
    child = shortcut_settings()
    if enabled:
        script = APP_DIR / "spotlight.py"
        child.set_string("name", "Mice Spotlight")
        child.set_string("command", f"python3 {shlex.quote(str(script))}")
        child.set_string("binding", "<Control><Alt>space")
        if SHORTCUT_PATH not in paths:
            paths.append(SHORTCUT_PATH)
    else:
        paths = [path for path in paths if path != SHORTCUT_PATH]
    root.set_strv("custom-keybindings", paths)


def quote_config_path(path):
    value = str(path.resolve())
    value = value.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$").replace("`", "\\`")
    return f'"{value}"'


def ensure_english_alias(alias_name, target):
    alias = HOME / alias_name
    target = target.resolve()
    if alias.exists() and alias.resolve() == target:
        return None
    if alias.is_symlink():
        return f"{alias} 已经指向另一个目录，未改动。"
    backup_path = None
    if alias.exists():
        if not alias.is_dir() or any(alias.iterdir()):
            return f"{alias} 里面有内容，未替换；先手动整理后再应用。"
        backup_path = HOME / f".{alias_name}.empty-before-mice-link"
        if backup_path.exists():
            return f"空目录备份 {backup_path} 已存在，未替换。"
        alias.rename(backup_path)
    alias.symlink_to(target, target_is_directory=True)
    STATE.mkdir(parents=True, exist_ok=True)
    records = []
    if ALIAS_MANIFEST.exists():
        try:
            records = json.loads(ALIAS_MANIFEST.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            records = []
    records.append({"alias": str(alias), "target": str(target), "backup": str(backup_path) if backup_path else None})
    ALIAS_MANIFEST.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return None


def restore_aliases():
    if not ALIAS_MANIFEST.exists():
        return
    try:
        records = json.loads(ALIAS_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    for item in reversed(records):
        alias = Path(item["alias"])
        target = Path(item["target"])
        backup_path = Path(item["backup"]) if item.get("backup") else None
        if alias.is_symlink() and alias.resolve() == target.resolve():
            alias.unlink()
        if backup_path and backup_path.exists() and not alias.exists():
            backup_path.rename(alias)
    ALIAS_MANIFEST.unlink(missing_ok=True)


def apply_folders(paths):
    missing = [str(path) for path in paths.values() if not path.is_dir()]
    if missing:
        raise RuntimeError("这些目录不存在：\n" + "\n".join(missing))
    user_dirs = CONFIG / "user-dirs.dirs"
    bookmarks = CONFIG / "gtk-3.0" / "bookmarks"
    backup(user_dirs)
    backup(bookmarks)
    CONFIG.mkdir(parents=True, exist_ok=True)
    lines = [f"XDG_{key}_DIR={quote_config_path(paths[key])}" for key, _label, _alias in DIRS]
    user_dirs.write_text("# Managed by Mice Desktop Personalization\n" + "\n".join(lines) + "\n", encoding="utf-8")

    bookmarks.parent.mkdir(parents=True, exist_ok=True)
    bookmark_text = "\n".join(f"{paths[key].resolve().as_uri()} {label}" for key, label, _alias in DIRS) + "\n"
    bookmarks.write_text(bookmark_text, encoding="utf-8")
    gtk4 = CONFIG / "gtk-4.0" / "bookmarks"
    gtk4.parent.mkdir(parents=True, exist_ok=True)
    gtk4.write_text(bookmark_text, encoding="utf-8")

    warnings = []
    for key, _label, alias in DIRS:
        warning = ensure_english_alias(alias, paths[key])
        if warning:
            warnings.append(warning)
    return warnings


class ControlCenter(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.mice.DesktopPersonalization")
        self.paths = self._current_paths()
        self._window = None

    @staticmethod
    def _current_paths():
        paths = {}
        for key, label, alias in DIRS:
            fallback = HOME / alias
            try:
                result = subprocess.run(["xdg-user-dir", key], capture_output=True, text=True, check=False)
                candidate = Path(result.stdout.strip()).expanduser() if result.returncode == 0 else fallback
            except OSError:
                candidate = fallback
            if not candidate.is_dir():
                localized = HOME / label
                candidate = localized if localized.is_dir() else fallback
            paths[key] = candidate.resolve() if candidate.exists() else candidate
        return paths

    def do_activate(self):
        if self._window:
            self._window.present()
            return
        self._window = self._make_window()
        self._window.show_all()

    def _make_window(self):
        window = Gtk.ApplicationWindow(application=self)
        window.set_title("Mice 桌面个性化")
        window.set_default_size(760, 580)
        window.set_position(Gtk.WindowPosition.CENTER)
        header = Gtk.HeaderBar(title="Mice 桌面个性化")
        header.set_show_close_button(True)
        window.set_titlebar(header)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        outer.set_border_width(20)
        window.add(outer)
        intro = Gtk.Label(label="在一个地方调整 Mice 桌面、目录和聚焦搜索。", xalign=0)
        intro.get_style_context().add_class("dim-label")
        outer.pack_start(intro, False, False, 0)

        notebook = Gtk.Notebook()
        outer.pack_start(notebook, True, True, 0)
        notebook.append_page(self._appearance_page(), Gtk.Label(label="桌面外观"))
        notebook.append_page(self._folders_page(), Gtk.Label(label="文件夹"))
        notebook.append_page(self._search_page(), Gtk.Label(label="聚焦搜索"))
        notebook.append_page(self._login_page(), Gtk.Label(label="登录界面"))
        return window

    @staticmethod
    def _section(title, description=None):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=7)
        heading = Gtk.Label(label=title, xalign=0)
        heading.get_style_context().add_class("title-3")
        box.pack_start(heading, False, False, 0)
        if description:
            detail = Gtk.Label(label=description, xalign=0, line_wrap=True)
            detail.get_style_context().add_class("dim-label")
            box.pack_start(detail, False, False, 0)
        return box

    def _appearance_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22)
        page.set_border_width(18)
        page.pack_start(self._section("程序坞透明度", "拖动滑块即时调整底部程序坞的背景浓度。"), False, False, 0)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        row.pack_start(Gtk.Label(label="更透明", xalign=0), False, False, 0)
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0.08, 0.8, 0.02)
        scale.set_draw_value(True)
        scale.set_value_pos(Gtk.PositionType.RIGHT)
        scale.set_hexpand(True)
        try:
            settings = Gio.Settings.new("org.gnome.shell.extensions.dash-to-dock")
            scale.set_value(settings.get_double("background-opacity"))
            scale.connect("value-changed", self._dock_opacity_changed, settings)
        except Exception as error:
            scale.set_sensitive(False)
            scale.set_tooltip_text(str(error))
        row.pack_start(scale, True, True, 0)
        row.pack_start(Gtk.Label(label="更实", xalign=1), False, False, 0)
        page.pack_start(row, False, False, 0)

        page.pack_start(self._section("软件夹弹窗透明度", "调整应用文件夹弹窗的暖白透明度；GNOME Shell 样式会在重新登录后刷新。"), False, False, 0)
        folder_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        folder_row.pack_start(Gtk.Label(label="更透明", xalign=0), False, False, 0)
        folder_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0.35, 0.98, 0.01)
        folder_scale.set_draw_value(True)
        folder_scale.set_hexpand(True)
        folder_scale.set_value(self._current_folder_opacity())
        folder_scale.connect("value-changed", self._folder_opacity_changed)
        folder_row.pack_start(folder_scale, True, True, 0)
        folder_row.pack_start(Gtk.Label(label="更实", xalign=1), False, False, 0)
        page.pack_start(folder_row, False, False, 0)

        info = Gtk.Label(label="软件夹和搜索文字采用浅色 Mice 样式。部分 GNOME Shell 样式在重新登录后完全刷新。", xalign=0, line_wrap=True)
        info.get_style_context().add_class("dim-label")
        page.pack_start(info, False, False, 0)
        return page

    @staticmethod
    def _current_folder_opacity():
        saved = ControlCenter._read_settings().get("folder_opacity")
        if saved is not None:
            return max(0.35, min(0.98, float(saved)))
        stylesheet = DATA / "gnome-shell" / "extensions" / "mice@mice-linux" / "stylesheet.css"
        try:
            text = stylesheet.read_text(encoding="utf-8")
            match = re.search(r"\.app-folder-dialog \{ background-color: rgba\(250, 250, 249, ([0-9.]+)\);", text)
            if match:
                return float(match.group(1))
        except OSError:
            pass
        return 0.88

    def _folder_opacity_changed(self, scale):
        try:
            set_folder_opacity(scale.get_value())
        except Exception as error:
            self._message(Gtk.MessageType.ERROR, str(error))

    def _dock_opacity_changed(self, scale, settings):
        value = scale.get_value()
        self._set_dock_opacity(settings, value)
        saved = self._read_settings()
        saved["dock_opacity"] = round(value, 2)
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(saved, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    @staticmethod
    def _set_dock_opacity(settings, value):
        try:
            settings.set_string("transparency-mode", "FIXED")
            settings.set_double("background-opacity", value)
        except Exception:
            pass

    def _folders_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        page.set_border_width(18)
        page.pack_start(self._section("常用目录位置", "选择实际保存文件的目录。应用时会同步 XDG 路径与 Nemo 侧栏，并为英文标准路径建立入口，避免登录时改名后指向空目录。"), False, False, 0)
        grid = Gtk.Grid(column_spacing=10, row_spacing=10)
        for row, (key, label, _alias) in enumerate(DIRS):
            grid.attach(Gtk.Label(label=label, xalign=0), 0, row, 1, 1)
            entry = Gtk.Entry()
            entry.set_hexpand(True)
            entry.set_text(str(self.paths[key]))
            grid.attach(entry, 1, row, 1, 1)
            button = Gtk.Button(label="选择…")
            button.connect("clicked", self._choose_folder, entry)
            grid.attach(button, 2, row, 1, 1)
            setattr(self, f"_dir_{key}", entry)
        page.pack_start(grid, False, False, 0)
        apply_button = Gtk.Button(label="应用目录设置")
        apply_button.set_halign(Gtk.Align.START)
        apply_button.get_style_context().add_class("suggested-action")
        apply_button.connect("clicked", self._apply_folders)
        page.pack_start(apply_button, False, False, 0)
        return page

    def _choose_folder(self, _button, entry):
        chooser = Gtk.FileChooserDialog(title="选择目录", parent=self._window, action=Gtk.FileChooserAction.SELECT_FOLDER)
        chooser.add_buttons("取消", Gtk.ResponseType.CANCEL, "选择", Gtk.ResponseType.ACCEPT)
        chooser.set_current_folder(entry.get_text())
        if chooser.run() == Gtk.ResponseType.ACCEPT:
            entry.set_text(chooser.get_filename())
        chooser.destroy()

    def _apply_folders(self, _button):
        selected = {}
        for key, _label, _alias in DIRS:
            selected[key] = Path(getattr(self, f"_dir_{key}").get_text()).expanduser()
        try:
            warnings = apply_folders(selected)
        except Exception as error:
            self._message(Gtk.MessageType.ERROR, str(error))
            return
        self.paths = selected
        message = "目录映射和侧栏书签已更新。请关闭并重新打开 Nemo。"
        if warnings:
            message += "\n\n有些英文入口未替换：\n" + "\n".join(warnings)
        self._message(Gtk.MessageType.INFO, message)

    def _search_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        page.set_border_width(18)
        page.pack_start(self._section("透明聚焦搜索", "在桌面中央弹出搜索框，搜索已安装应用和常用目录中的文件。"), False, False, 0)

        toggle_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        toggle_row.pack_start(Gtk.Label(label="全局快捷键", xalign=0), True, True, 0)
        toggle = Gtk.Switch()
        toggle.set_active(shortcut_enabled())
        self._shortcut_handler = toggle.connect("notify::active", self._toggle_shortcut)
        toggle_row.pack_end(toggle, False, False, 0)
        page.pack_start(toggle_row, False, False, 0)
        shortcut_label = Gtk.Label(label="快捷键：Ctrl + Alt + Space", xalign=0)
        shortcut_label.get_style_context().add_class("dim-label")
        page.pack_start(shortcut_label, False, False, 0)

        settings = self._read_settings()
        page.pack_start(self._slider_row(page, "弹窗透明度", 0.55, 0.98, float(settings.get("spotlight_opacity", 0.9)), "spotlight_opacity"), False, False, 0)
        page.pack_start(self._slider_row(page, "弹窗宽度", 520, 900, int(settings.get("spotlight_width", 650)), "spotlight_width"), False, False, 0)
        preview = Gtk.Button(label="立即试用搜索弹窗")
        preview.set_halign(Gtk.Align.START)
        preview.connect("clicked", lambda *_: self._launch_spotlight())
        page.pack_start(preview, False, False, 0)
        return page

    def _slider_row(self, _page, label, low, high, value, key):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        row.pack_start(Gtk.Label(label=label, xalign=0), False, False, 0)
        step = 0.01 if "opacity" in key else 10
        scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, low, high, step)
        scale.set_value(value)
        scale.set_draw_value(True)
        scale.set_hexpand(True)
        scale.connect("value-changed", lambda widget: self._update_popup_setting(key, widget.get_value()))
        row.pack_start(scale, True, True, 0)
        return row

    @staticmethod
    def _read_settings():
        try:
            return json.loads(CONFIG.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _update_popup_setting(self, key, value):
        settings = self._read_settings()
        settings[key] = round(value, 2) if "opacity" in key else int(value)
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def _toggle_shortcut(self, switch, _property):
        try:
            configure_shortcut(switch.get_active())
        except Exception as error:
            switch.handler_block(self._shortcut_handler)
            switch.set_active(not switch.get_active())
            switch.handler_unblock(self._shortcut_handler)
            self._message(Gtk.MessageType.ERROR, str(error))

    def _launch_spotlight(self):
        script = APP_DIR / "spotlight.py"
        try:
            subprocess.Popen(["python3", str(script)], start_new_session=True)
        except OSError as error:
            self._message(Gtk.MessageType.ERROR, f"无法打开搜索弹窗：{error}")

    def _login_page(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        page.set_border_width(18)
        page.pack_start(self._section("登录界面", "更改 GDM 登录背景需要管理员授权。授权提示会在终端中出现。"), False, False, 0)
        apply_button = Gtk.Button(label="设置 Mice 浅色登录界面")
        apply_button.set_halign(Gtk.Align.START)
        apply_button.connect("clicked", self._run_login_script, "")
        page.pack_start(apply_button, False, False, 0)
        restore_button = Gtk.Button(label="恢复登录界面")
        restore_button.set_halign(Gtk.Align.START)
        restore_button.connect("clicked", self._run_login_script, "remove")
        page.pack_start(restore_button, False, False, 0)
        return page

    def _run_login_script(self, _button, mode):
        script = APP_DIR / "login.sh"
        command = f"bash {shlex.quote(str(script))} {shlex.quote(mode)}; echo; read -r -p '按回车关闭窗口…' _"
        terminals = [
            ("gnome-terminal", ["gnome-terminal", "--", "bash", "-lc", command]),
            ("kgx", ["kgx", "--", "bash", "-lc", command]),
            ("xterm", ["xterm", "-e", "bash", "-lc", command]),
        ]
        for executable, argv in terminals:
            if shutil.which(executable):
                subprocess.Popen(argv, start_new_session=True)
                return
        self._message(Gtk.MessageType.ERROR, "没有找到可用的终端程序。")

    def _message(self, kind, text):
        dialog = Gtk.MessageDialog(transient_for=self._window, modal=True, message_type=kind, buttons=Gtk.ButtonsType.OK, text=text)
        dialog.run()
        dialog.destroy()


def main(argv):
    if "--install-shortcut" in argv:
        configure_shortcut(True)
        return 0
    if "--remove-shortcut" in argv:
        configure_shortcut(False)
        return 0
    if "--restore-aliases" in argv:
        restore_aliases()
        return 0
    if "--apply-saved-settings" in argv:
        saved = ControlCenter._read_settings()
        if "folder_opacity" in saved:
            set_folder_opacity(saved["folder_opacity"])
        if "dock_opacity" in saved:
            dock = Gio.Settings.new("org.gnome.shell.extensions.dash-to-dock")
            dock.set_string("transparency-mode", "FIXED")
            dock.set_double("background-opacity", float(saved["dock_opacity"]))
        return 0
    app = ControlCenter()
    return app.run(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
