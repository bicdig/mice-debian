import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import St from 'gi://St';
import * as AppDisplay from 'resource:///org/gnome/shell/ui/appDisplay.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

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

        this._outsideClickId = global.stage.connect('captured-event', (_stage, event) => {
            if (event.type() !== Clutter.EventType.BUTTON_PRESS)
                return Clutter.EVENT_PROPAGATE;

            const dialog = Main.layoutManager.overviewGroup.get_children()
                .find(actor => actor instanceof AppDisplay.AppFolderDialog && actor._isOpen);
            if (!dialog)
                return Clutter.EVENT_PROPAGATE;

            const [x, y] = event.get_coords();
            const content = dialog._viewBox;
            const [left, top] = content.get_transformed_position();
            const inside = x >= left && x <= left + content.width &&
                y >= top && y <= top + content.height;
            if (inside)
                return Clutter.EVENT_PROPAGATE;

            dialog.popdown();
            return Clutter.EVENT_STOP;
        });
    }

    disable() {
        if (this._outsideClickId) {
            global.stage.disconnect(this._outsideClickId);
            this._outsideClickId = null;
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
