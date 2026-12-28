import Gio from 'gi://Gio';
import Clutter from 'gi://Clutter';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

function findOpenFolderDialog(actor) {
    if (actor.has_style_class_name?.('app-folder-dialog-container') &&
        actor.visible && typeof actor.popdown === 'function')
        return actor;

    for (const child of actor.get_children?.() ?? []) {
        const dialog = findOpenFolderDialog(child);
        if (dialog)
            return dialog;
    }
    return null;
}

function findFolderSurface(actor) {
    if (actor.has_style_class_name?.('app-folder-dialog') && actor.visible)
        return actor;

    for (const child of actor.get_children?.() ?? []) {
        const surface = findFolderSurface(child);
        if (surface)
            return surface;
    }
    return null;
}

export default class MiceExtension extends Extension {
    enable() {
        const activities = Main.panel.statusArea.activities;
        this._hidden = activities.get_children().filter(c => c.visible);
        this._hidden.forEach(c => c.hide());
        this._icon = new St.Icon({
            gicon: Gio.icon_new_for_string(`${this.path}/mouse.svg`),
            style_class: 'mice-logo',
        });
        activities.insert_child_at_index(this._icon, 0);  // 面板按钮只绘制第一个子元素

        this._clock = Main.panel.statusArea.dateMenu.container;
        this._clockParent = this._clock.get_parent();
        this._clockIndex = this._clockParent.get_children().indexOf(this._clock);
        this._clockParent.remove_child(this._clock);
        Main.panel._rightBox.add_child(this._clock);

        this._folderClick = null;
        this._folderClickId = global.stage.connect('captured-event', (_stage, event) => {
            const type = event.type();
            if (type === Clutter.EventType.BUTTON_PRESS) {
                this._folderClick = null;
                if (event.get_button() !== 1)
                    return Clutter.EVENT_PROPAGATE;

                const dialog = findOpenFolderDialog(global.stage);
                if (!dialog)
                    return Clutter.EVENT_PROPAGATE;

                const [x, y] = event.get_coords();
                const target = global.stage.get_actor_at_pos(Clutter.PickMode.ALL, x, y);
                const surface = findFolderSurface(dialog);
                if (surface && (!target || !surface.contains(target)))
                    this._folderClick = {dialog, surface, x, y};
            } else if (type === Clutter.EventType.MOTION && this._folderClick) {
                const [x, y] = event.get_coords();
                const dx = x - this._folderClick.x;
                const dy = y - this._folderClick.y;
                if (dx * dx + dy * dy > 144)
                    this._folderClick = null;
            } else if (type === Clutter.EventType.BUTTON_RELEASE && this._folderClick) {
                const {dialog, surface} = this._folderClick;
                this._folderClick = null;
                if (!dialog.visible)
                    return Clutter.EVENT_PROPAGATE;

                const [x, y] = event.get_coords();
                const target = global.stage.get_actor_at_pos(Clutter.PickMode.ALL, x, y);
                if (!target || !surface?.contains(target)) {
                    dialog.popdown();
                    return Clutter.EVENT_STOP;
                }
            }
            return Clutter.EVENT_PROPAGATE;
        });
    }

    disable() {
        if (this._folderClickId) {
            global.stage.disconnect(this._folderClickId);
            this._folderClickId = null;
        }
        this._folderClick = null;
        this._icon?.destroy();
        this._icon = null;
        this._hidden?.forEach(c => c.show());
        this._hidden = null;
        if (this._clock) {
            this._clock.get_parent().remove_child(this._clock);
            this._clockParent.insert_child_at_index(this._clock, this._clockIndex);
            this._clock = this._clockParent = null;
        }
    }
}
