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

function pointInside(actor, x, y) {
    const [left, top] = actor.get_transformed_position();
    const [width, height] = actor.get_transformed_size();
    return x >= left && x <= left + width && y >= top && y <= top + height;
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

        this._folderClickId = global.stage.connect('captured-event', (_stage, event) => {
            if (event.type() !== Clutter.EventType.BUTTON_PRESS || event.get_button() !== 1)
                return Clutter.EVENT_PROPAGATE;

            const dialog = findOpenFolderDialog(global.stage);
            const surface = dialog && findFolderSurface(dialog);
            if (!dialog || !surface)
                return Clutter.EVENT_PROPAGATE;

            const [x, y] = event.get_coords();
            if (!pointInside(surface, x, y)) {
                dialog.popdown();
                return Clutter.EVENT_STOP;
            }
            return Clutter.EVENT_PROPAGATE;
        });
    }

    disable() {
        if (this._folderClickId) {
            global.stage.disconnect(this._folderClickId);
            this._folderClickId = null;
        }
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
