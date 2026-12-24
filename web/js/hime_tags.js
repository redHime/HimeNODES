// RESET TAGS button and title styling for character and scene grimoire nodes.

import { app } from "../../../scripts/app.js";
import {
    addTopButtons,
    compactSavedValues,
    restoreAll,
    saveWidgetValues,
} from "./hime_widget_state.js";


// assemble/composer exist once per version (HimeCHARACTERassembleLIGHT...).
const EXCLUDED_PATTERN = /^Hime(CHARACTER|SCENE)(assemble|composer)[A-Z0-9]*$|^Hime(CHARACTER|SCENE)loader$/;


function isGrimoireNode(name) {
    if (EXCLUDED_PATTERN.test(name)) return false;
    return name.startsWith("HimeCHARACTER") || name.startsWith("HimeSCENE");
}


function setAndNotify(widget, value, node) {
    widget.value = value;
    if (widget.inputEl) widget.inputEl.value = value;
    widget.callback?.(value, app.canvas, node, undefined, undefined);
}


function getTagDefault(widget) {
    if (widget.name === "tidy_tags") return "yes";
    if (widget.type === "combo") return "none";
    return widget?.options?.default ?? "";
}


app.registerExtension({
    name: "redHime.HimeNODES.tags",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!isGrimoireNode(nodeData.name)) return;

        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;
        const originalOnConfigure = nodeType.prototype.onConfigure;
        const originalOnSerialize = nodeType.prototype.onSerialize;

        nodeType.prototype.onNodeCreated = function () {
            const result = originalOnNodeCreated?.apply(this, arguments);

            // Group titles are read-only labels.
            for (const widget of this.widgets ?? []) {
                if (widget.type !== "text") continue;
                widget.disabled = true;
                if (widget.inputEl) widget.inputEl.style.pointerEvents = "none";
            }

            addTopButtons(this, [{
                name: "reset_tags",
                label: "RESET TAGS",
                tooltip: "Reset selectors and custom text without changing tidy_tags.",
                callback: () => {
                    for (const widget of this.widgets) {
                        if (widget.type === "combo" && widget.name !== "tidy_tags") {
                            setAndNotify(widget, "none", this);
                        } else if (widget.type === "customtext") {
                            setAndNotify(widget, "", this);
                        }
                    }
                    this.setDirtyCanvas?.(true, true);
                },
            }]);

            return result;
        };

        nodeType.prototype.onConfigure = function (info) {
            const result = originalOnConfigure?.apply(this, arguments);
            restoreAll(this, info, getTagDefault);
            return result;
        };

        nodeType.prototype.onSerialize = function (info) {
            const result = originalOnSerialize?.apply(this, arguments);
            saveWidgetValues(this, info);
            compactSavedValues(this, info);
            return result;
        };
    },
});
