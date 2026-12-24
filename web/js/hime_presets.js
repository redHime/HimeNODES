// Shared save controls for character and scene assemblers.

import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";
import { ComfyWidgets } from "../../../scripts/widgets.js";
import {
    addTopButtons,
    compactSavedValues,
    restoreAll,
    saveWidgetValues,
} from "./hime_widget_state.js";


const PRESET_CONFIG = {
    HimeCHARACTERassemble: {
        kind: "character",
        nameWidget: "character_name",
        defaultName: "New_Character",
        buttonLabel: "💾 SAVE NEW CHARACTER",
        savingLabel: "💾 SAVING CHARACTER...",
        emptyMessage: "Nothing to save yet. Run the workflow once, then press SAVE NEW CHARACTER.",
        preview: true,
    },
    HimeSCENEassemble: {
        kind: "scene",
        nameWidget: "scene_name",
        defaultName: "New_Scene",
        buttonLabel: "💾 SAVE NEW SCENE",
        savingLabel: "💾 SAVING SCENE...",
        emptyMessage: "Nothing to save yet. Run the workflow once, then press SAVE NEW SCENE.",
        preview: true,
    },
};

// Assemble nodes of other versions (HimeCHARACTERassembleLIGHT...) share the config.
function getPresetConfig(name) {
    const match = /^Hime(CHARACTER|SCENE)assemble[A-Z0-9]*$/.exec(name ?? "");
    return match ? PRESET_CONFIG[`Hime${match[1]}assemble`] : undefined;
}


function extractFirstString(value) {
    if (typeof value === "string") return value;

    if (Array.isArray(value)) {
        for (const item of value) {
            const text = extractFirstString(item);
            if (text) return text;
        }
    }

    return "";
}


function updatePreview(widget, text) {
    if (!widget) return;

    widget.value = text;
    if (widget.inputEl) widget.inputEl.value = text;
}


function addPreview(node) {
    let widget = node.widgets.find(item => item.name === "result");

    if (!widget) {
        widget = ComfyWidgets["STRING"](
            node,
            "result",
            ["STRING", { multiline: true, default: "" }],
            app
        ).widget;
    }

    widget.serialize = false;

    if (widget.inputEl) {
        widget.inputEl.readOnly = true;
        widget.inputEl.style.opacity = "0.8";
        widget.inputEl.placeholder = "The assembled recipe will appear here after a run...";
    }

    return widget;
}


app.registerExtension({
    name: "redHime.HimeNODES.presets",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        const config = getPresetConfig(nodeData.name);
        if (!config) return;

        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;
        const originalOnExecuted = nodeType.prototype.onExecuted;
        const originalOnConfigure = nodeType.prototype.onConfigure;
        const originalOnSerialize = nodeType.prototype.onSerialize;

        nodeType.prototype.onConfigure = function (info) {
            const result = originalOnConfigure?.apply(this, arguments);
            restoreAll(this, info);
            return result;
        };

        nodeType.prototype.onSerialize = function (info) {
            const result = originalOnSerialize?.apply(this, arguments);
            saveWidgetValues(this, info);
            compactSavedValues(this, info);
            return result;
        };

        nodeType.prototype.onNodeCreated = function () {
            const result = originalOnNodeCreated?.apply(this, arguments);
            this.widgets ??= [];
            this._himePresetText = "";
            this._himePresetSaving = false;

            if (config.preview) addPreview(this);

            const node = this;
            const [button] = addTopButtons(this, [{
                name: "hime_save_preset",
                label: config.buttonLabel,
                tooltip: `Save the latest assembled ${config.kind}.`,
                callback: async () => {
                    if (node._himePresetSaving) return;

                    const nameWidget = node.widgets.find(
                        widget => widget.name === config.nameWidget
                    );

                    const presetName = String(
                        nameWidget?.value ?? config.defaultName
                    ).trim();

                    const presetText = String(
                        node._himePresetText
                        || node.widgets.find(widget => widget.name === "result")?.value
                        || ""
                    ).trim();

                    if (!presetText) {
                        alert(config.emptyMessage);
                        return;
                    }

                    node._himePresetSaving = true;
                    button.disabled = true;
                    button.label = config.savingLabel;
                    node.setDirtyCanvas?.(true, true);

                    try {
                        const response = await api.fetchApi(
                            "/himenodes/save-preset",
                            {
                                method: "POST",
                                headers: { "Content-Type": "application/json" },
                                body: JSON.stringify({
                                    kind: config.kind,
                                    filename: presetName,
                                    text: presetText,
                                }),
                            }
                        );

                        const payload = await response.json().catch(() => ({}));

                        if (!response.ok || payload.status !== "ok") {
                            throw new Error(
                                payload.message || `Server returned HTTP ${response.status}.`
                            );
                        }

                        alert(`${config.kind[0].toUpperCase()}${config.kind.slice(1)} saved as ${payload.filename}.`);
                    } catch (error) {
                        alert(`Save failed. ${error.message || error}`);
                    } finally {
                        node._himePresetSaving = false;
                        button.disabled = false;
                        button.label = config.buttonLabel;
                        node.setDirtyCanvas?.(true, true);
                    }
                },
            }]);

            return result;
        };

        nodeType.prototype.onExecuted = function (message) {
            const result = originalOnExecuted?.apply(this, arguments);
            const text = extractFirstString(message?.text);

            this._himePresetText = text;

            if (config.preview) {
                updatePreview(
                    this.widgets?.find(widget => widget.name === "result"),
                    text
                );
            }

            this.setDirtyCanvas?.(true, true);
            return result;
        };
    },
});
