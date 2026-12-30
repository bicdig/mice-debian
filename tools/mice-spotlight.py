#!/usr/bin/env python3
"""A small translucent application and file launcher for the Mice desktop."""
import json
import os
import threading
from pathlib import Path

import gi
gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gio, GLib, Gtk

CONFIG = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "mice" / "settings.json"
SKIP_DIRS = {".cache", ".config", ".local", ".var", ".mozilla", ".thunderbird", ".git", "node_modules", "__pycache__"}


def load_settings():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def app_records():
    records = []
    seen = set()
    for app in Gio.AppInfo.get_all():
        try:
            if not app.should_show():
                continue
            name = (app.get_display_name() or app.get_name() or "").strip()
            ident = app.get_id() or app.get_executable() or name
            if not name or ident in seen:
                continue
            seen.add(ident)
            records.append((name, app.get_executable() or "", app))
        except Exception:
            continue
    return sorted(records, key=lambda row: row[0].casefold())


def file_roots():
    roots = []
    for key in ("DESKTOP", "DOCUMENTS", "DOWNLOAD", "MUSIC", "PICTURES", "VIDEOS"):
        try:
            path = Path(GLib.spawn_command_line_sync(f"xdg-user-dir {key}")[0].decode().strip()).resolve()
        except Exception:
            continue
        if path.is_dir() and path not in roots:
            roots.append(path)
    return roots


class ResultRow(Gtk.ListBoxRow):
    def __init__(self, icon, title, subtitle, activate):
        super().__init__()
        self.activate_result = activate
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        box.set_border_width(9)
        image = Gtk.Image.new_from_gicon(icon, Gtk.IconSize.DIALOG) if icon else Gtk.Image.new_from_icon_name("application-x-executable", Gtk.IconSize.DIALOG)
        image.set_pixel_size(30)
        box.pack_start(image, False, False, 0)
        labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        name = Gtk.Label(label=title, xalign=0)
        name.get_style_context().add_class("result-title")
        detail = Gtk.Label(label=subtitle, xalign=0)
        detail.get_style_context().add_class("result-subtitle")
        labels.pack_start(name, False, False, 0)
        labels.pack_start(detail, False, False, 0)
        box.pack_start(labels, True, True, 0)
        self.add(box)


class Spotlight(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.mice.DesktopSpotlight")
        self._apps = app_records()
        self._files = []
        self._files_ready = False
        self._window = None

    def do_activate(self):
        if self._window:
            self._window.present()
            self.entry.set_text("")
            self.entry.grab_focus()
            return
        self._build_window()
        self._window.show_all()
        self._refresh()
        self.entry.grab_focus()
        threading.Thread(target=self._scan_files, daemon=True).start()

    def _build_window(self):
        settings = load_settings()
        alpha = max(0.55, min(0.98, float(settings.get("spotlight_opacity", 0.9))))
        self._width = max(520, min(900, int(settings.get("spotlight_width", 650))))
        window = Gtk.ApplicationWindow(application=self)
        self._window = window
        window.set_name("mice-spotlight")
        window.set_decorated(False)
        window.set_resizable(False)
        window.set_keep_above(True)
        window.set_skip_taskbar_hint(True)
        window.set_position(Gtk.WindowPosition.CENTER)
        window.set_default_size(self._width, 100)
        window.connect("key-press-event", self._on_key)
        window.connect("delete-event", self._on_delete)
        screen = Gdk.Screen.get_default()
        if screen and screen.get_rgba_visual():
            window.set_visual(screen.get_rgba_visual())
            window.set_app_paintable(True)

        css = Gtk.CssProvider()
        css.load_from_data(f"""
            #mice-spotlight {{
                background-color: rgba(250, 250, 249, {alpha:.2f});
                border: 1px solid rgba(255, 255, 255, 0.78);
                border-radius: 24px;
                color: #1d1d1f;
            }}
            #mice-spotlight entry {{
                min-height: 42px; padding: 8px 14px; border-radius: 14px;
                border: 1px solid rgba(120, 149, 174, 0.32);
                background-color: rgba(255, 255, 255, 0.78);
                color: #1d1d1f; font-size: 17px;
            }}
            #mice-spotlight list {{ background-color: transparent; }}
            #mice-spotlight row {{ border-radius: 14px; color: #1d1d1f; }}
            #mice-spotlight row:hover, #mice-spotlight row:selected {{ background-color: rgba(120, 149, 174, 0.20); color: #1d1d1f; }}
            #mice-spotlight .result-title {{ color: #1d1d1f; font-size: 14px; font-weight: 600; }}
            #mice-spotlight .result-subtitle {{ color: #5d6670; font-size: 11px; }}
            #mice-spotlight .hint {{ color: #65717d; font-size: 10px; }}
            #mice-spotlight button {{ color: #596572; background-color: transparent; border: 0; }}
        """.encode())
        Gtk.StyleContext.add_provider_for_screen(screen, css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        outer.set_border_width(18)
        window.add(outer)
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        search_icon = Gtk.Image.new_from_icon_name("system-search-symbolic", Gtk.IconSize.BUTTON)
        top.pack_start(search_icon, False, False, 2)
        self.entry = Gtk.SearchEntry()
        self.entry.set_placeholder_text("搜索应用和文件…")
        self.entry.set_hexpand(True)
        self.entry.connect("changed", self._refresh)
        self.entry.connect("key-press-event", self._on_key)
        top.pack_start(self.entry, True, True, 0)
        close = Gtk.Button(label="×")
        close.set_tooltip_text("关闭 (Esc)")
        close.connect("clicked", lambda *_: self.quit())
        top.pack_end(close, False, False, 0)
        outer.pack_start(top, False, False, 0)

        self.results = Gtk.ListBox()
        self.results.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.results.connect("row-activated", self._activate_row)
        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_max_content_height(360)
        self.scroll.set_propagate_natural_height(True)
        self.scroll.add(self.results)
        outer.pack_start(self.scroll, False, False, 0)
        hint = Gtk.Label(label="Ctrl  Shift  M     ↑ ↓ 选择     Enter 打开     Esc 关闭")
        hint.get_style_context().add_class("hint")
        outer.pack_start(hint, False, False, 0)
        self.entry.grab_focus()

    def _scan_files(self):
        found = []
        seen = set()
        for root in file_roots():
            for current, dirs, names in os.walk(root, followlinks=False):
                dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS]
                for name in names:
                    if name.startswith("."):
                        continue
                    path = Path(current) / name
                    key = str(path)
                    if key not in seen:
                        seen.add(key)
                        found.append(path)
                    if len(found) >= 30000:
                        break
                if len(found) >= 30000:
                    break
            if len(found) >= 30000:
                break
        self._files = found
        self._files_ready = True
        GLib.idle_add(self._refresh)

    @staticmethod
    def _matches(text, query):
        text = text.casefold()
        parts = query.casefold().split()
        return all(part in text for part in parts)

    def _clear_results(self):
        for child in self.results.get_children():
            self.results.remove(child)

    def _refresh(self, *_):
        if not self._window:
            return
        query = self.entry.get_text().strip()
        self._clear_results()
        if not query:
            self.scroll.hide()
            self._window.resize(self._width, 100)
            return

        count = 0
        matches = [row for row in self._apps if self._matches(row[0] + " " + row[1], query)]
        for name, _exec, app in matches[:7]:
            row = ResultRow(app.get_icon(), name, "应用", lambda app=app: app.launch([], Gio.AppLaunchContext.new()))
            self.results.add(row)
            count += 1

        file_matches = [path for path in self._files if self._matches(path.name, query)]
        for path in file_matches[:5]:
            icon = Gio.FileIcon.new(Gio.File.new_for_path(str(path)))
            row = ResultRow(icon, path.name, str(path.parent), lambda path=path: Gio.AppInfo.launch_default_for_uri(path.as_uri(), Gio.AppLaunchContext.new()))
            self.results.add(row)
            count += 1

        if count == 0:
            label = Gtk.Label(label="正在索引文件…" if not self._files_ready else "没有找到匹配项", xalign=0)
            label.set_margin_start(12)
            label.set_margin_top(12)
            label.set_margin_bottom(12)
            self.results.add(label)
        self.results.show_all()
        self.scroll.show_all()
        self._window.resize(self._width, min(460, 100 + count * 60))
        first = self.results.get_row_at_index(0)
        if first:
            self.results.select_row(first)
        return False

    def _on_key(self, _window, event):
        if event.keyval == Gdk.KEY_Escape:
            self.quit()
            return True
        if event.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            row = self.results.get_selected_row() or self.results.get_row_at_index(0)
            if row and hasattr(row, "activate_result"):
                try:
                    row.activate_result()
                finally:
                    self.quit()
            return True
        if event.keyval in (Gdk.KEY_Down, Gdk.KEY_Up):
            rows = [r for r in self.results.get_children() if hasattr(r, "activate_result")]
            if rows:
                current = self.results.get_selected_row()
                idx = rows.index(current) if current in rows else 0
                idx = (idx + (1 if event.keyval == Gdk.KEY_Down else -1)) % len(rows)
                self.results.select_row(rows[idx])
                rows[idx].grab_focus()
            return True
        return False

    def _activate_row(self, _listbox, row):
        if hasattr(row, "activate_result"):
            row.activate_result()
            self.quit()

    def _on_delete(self, *_):
        self.quit()
        return True


if __name__ == "__main__":
    Spotlight().run(None)
