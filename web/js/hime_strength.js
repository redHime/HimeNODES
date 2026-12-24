// HimeSTRENGTH: keep workflows saved before tidy_tags and
// combine_same_strength were added at the top of the node.

import { app } from "../../../scripts/app.js";
import { restoreWidgetValues, saveWidgetValues } from "./hime_widget_state.js";


const OLD_VALUE_COUNT = 30; // 10 sections x (text, enable, strength)
const NEW_SWITCH_DEFAULTS = ["yes", false];


app.registerExtension({
    name: "redHime.HimeNODES.strength",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "HimeSTRENGTH") return;

        const originalOnConfigure = nodeType.prototype.onConfigure;
        const originalOnSerialize = nodeType.prototype.onSerialize;

        nodeType.prototype.onSerialize = function (info) {
            const result = originalOnSerialize?.apply(this, arguments);
            saveWidgetValues(this, info);
            return result;
        };

        nodeType.prototype.onConfigure = function (info) {
            const result = originalOnConfigure?.apply(this, arguments);
            // Values saved by name always win.
            if (restoreWidgetValues(this, info)) return result;

            const saved = info?.widgets_values;

            let values = null;

            if (Array.isArray(saved) && saved.length === OLD_VALUE_COUNT) {
                // Saved before the switches existed.
                values = [...NEW_SWITCH_DEFAULTS, ...saved];
            } else if (
                Array.isArray(saved)
                && saved.length === OLD_VALUE_COUNT + 2
                && !["yes", "no"].includes(saved[0])
                && ["yes", "no"].includes(saved[OLD_VALUE_COUNT])
            ) {
                // Saved briefly with the switches at the bottom.
                values = [...saved.slice(OLD_VALUE_COUNT), ...saved.slice(0, OLD_VALUE_COUNT)];
            }

            if (values) {
                const widgets = (this.widgets ?? []).filter(
                    widget => widget.serialize !== false
                );

                widgets.forEach((widget, index) => {
                    if (index >= values.length) return;
                    widget.value = values[index];
                    if (widget.inputEl) widget.inputEl.value = values[index];
                });
            }

            return result;
        };
    },
});
