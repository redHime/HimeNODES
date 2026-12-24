// Read-only prompt previews for utility and character composer nodes.
// Adapted from pythongosssss' ShowText extension.

import { app } from "../../../scripts/app.js";
import { ComfyWidgets } from "../../../scripts/widgets.js";


const EXACT_NODES = new Set([
    "HimeNEGATIVE",
]);
// Character composers of every version: HimeCHARACTERcomposer, ...LIGHT...
const COMPOSER_PATTERN = /^HimeCHARACTERcomposer[A-Z0-9]*$/;

const PREFIX_NODES = ["HimePOSITIVE"];
const PREVIEW_HEIGHT = 180;


function isSupportedNode(name) {
    return (
        EXACT_NODES.has(name)
        || COMPOSER_PATTERN.test(name)
        || PREFIX_NODES.some(prefix => name.startsWith(prefix))
    );
}


function extractText(value) {
    if (typeof value === "string") return [value];
    if (!Array.isArray(value)) return [];
    return value.flatMap(extractText);
}


function updatePreview(widget, text) {
    if (!widget) return;

    widget.value = text;
    if (widget.inputEl) widget.inputEl.value = text;
}


app.registerExtension({
    name: "redHime.HimeNODES.preview",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!isSupportedNode(nodeData.name)) return;

        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;
        const originalOnExecuted = nodeType.prototype.onExecuted;

        nodeType.prototype.onNodeCreated = function () {
            const result = originalOnNodeCreated?.apply(this, arguments);
            this.widgets ??= [];

            let widget = this.widgets.find(item => item.name === "result");

            if (!widget) {
                widget = ComfyWidgets["STRING"](
                    this,
                    "result",
                    ["STRING", { multiline: true, default: "" }],
                    app
                ).widget;
            }

            widget.serialize = false;
            widget.computeSize = width => [width, PREVIEW_HEIGHT];

            if (widget.inputEl) {
                widget.inputEl.readOnly = true;
                widget.inputEl.style.opacity = "0.7";
                widget.inputEl.placeholder = "The prompt will appear here after a run...";

                Object.assign(widget.inputEl.style, {
                    height: `${PREVIEW_HEIGHT}px`,
                    minHeight: `${PREVIEW_HEIGHT}px`,
                    maxHeight: `${PREVIEW_HEIGHT}px`,
                    overflowY: "auto",
                    resize: "none",
                    boxSizing: "border-box",
                });
            }

            requestAnimationFrame(() => {
                const minimumSize = this.computeSize();
                this.setSize([
                    Math.max(this.size[0], minimumSize[0]),
                    Math.max(this.size[1], minimumSize[1]),
                ]);
                app.graph.setDirtyCanvas(true, false);
            });

            return result;
        };

        nodeType.prototype.onExecuted = function (message) {
            const result = originalOnExecuted?.apply(this, arguments);
            const text = extractText(message?.text).join("\n");

            updatePreview(
                this.widgets?.find(widget => widget.name === "result"),
                text
            );

            this.setDirtyCanvas?.(true, true);
            return result;
        };
    },
});
