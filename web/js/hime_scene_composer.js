// RESET TAGS and SOURCE buttons for HimeSCENEcomposer.

import { app } from "../../../scripts/app.js";
import {
    addTopButtons,
    compactSavedValues,
    findButton,
    restoreAll,
    saveWidgetValues,
    setButtonText,
} from "./hime_widget_state.js";


// One composer per version: HimeSCENEcomposer, HimeSCENEcomposerLIGHT...
const TARGET_PATTERN = /^HimeSCENEcomposer[A-Z0-9]*$/;
const SOURCE_STATE_PROPERTY = "hime_scene_composer_state";
const SOURCE_STATES = ["assembled", "loaded"];


function isSceneSelector(widget) {
    const values = widget?.options?.values;
    return (
        widget?.type === "combo"
        && Array.isArray(values)
        && values.includes("none")
        && values.includes("assembled")
        && values.includes("loaded")
    );
}


function getSceneSelectors(node) {
    return (node.widgets ?? []).filter(isSceneSelector);
}


function applyWidgetValue(widget, value, node) {
    widget.value = value;
    widget.callback?.(value, app.canvas, node, undefined, undefined);
}


function getCurrentSource(node) {
    return SOURCE_STATES[node._himeSceneSourceIndex ?? 0];
}


function saveSceneComposerState(node, info = null) {
    const state = { source: getCurrentSource(node) };

    node.properties ??= {};
    node.properties[SOURCE_STATE_PROPERTY] = state;

    if (info) {
        info.properties ??= {};
        info.properties[SOURCE_STATE_PROPERTY] = state;
    }
}


function restoreSceneComposerState(node, info = null) {
    const state =
        info?.properties?.[SOURCE_STATE_PROPERTY]
        ?? node.properties?.[SOURCE_STATE_PROPERTY];

    const sourceIndex = SOURCE_STATES.indexOf(state?.source);
    node._himeSceneSourceIndex = sourceIndex >= 0 ? sourceIndex : 0;

    updateSourceButton(node);
}


function updateSourceButton(node) {
    const current = getCurrentSource(node).toUpperCase();

    setButtonText(
        findButton(node, "scene_source_toggle"),
        `SOURCE: ${current}`,
        [
            `Current state: ${current}`,
            "",
            "Click to apply the next source",
            "to every HimeSCENE section.",
            "",
            "Available states:",
            ...SOURCE_STATES.map(state => `• ${state.toUpperCase()}`),
        ].join("\n")
    );
}


app.registerExtension({
    name: "redHime.HimeNODES.sceneComposer",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!TARGET_PATTERN.test(nodeData.name)) return;

        const originalOnConfigure = nodeType.prototype.onConfigure;
        const originalOnSerialize = nodeType.prototype.onSerialize;
        const originalOnNodeCreated = nodeType.prototype.onNodeCreated;

        nodeType.prototype.onConfigure = function (info) {
            const result = originalOnConfigure?.apply(this, arguments);
            restoreAll(this, info);
            restoreSceneComposerState(this, info);
            return result;
        };

        nodeType.prototype.onSerialize = function (info) {
            const result = originalOnSerialize?.apply(this, arguments);
            saveSceneComposerState(this, info);
            saveWidgetValues(this, info);
            compactSavedValues(this, info);
            return result;
        };

        nodeType.prototype.onNodeCreated = function () {
            const result = originalOnNodeCreated?.apply(this, arguments);
            this._himeSceneSourceIndex = 0;

            addTopButtons(this, [
                {
                    name: "scene_reset_tags",
                    label: "RESET TAGS",
                    tooltip: [
                        "Reset every scene section to NONE.",
                        "",
                        "assembled_scene and loaded_scene",
                        "connections are not altered.",
                    ].join("\n"),
                    callback: () => {
                        for (const widget of getSceneSelectors(this)) {
                            applyWidgetValue(widget, "none", this);
                        }
                        this._himeSceneSourceIndex = 0;
                        updateSourceButton(this);
                        saveSceneComposerState(this);
                        this.setDirtyCanvas(true, true);
                    },
                },
                {
                    name: "scene_source_toggle",
                    label: "SOURCE: ASSEMBLED",
                    callback: () => {
                        this._himeSceneSourceIndex =
                            ((this._himeSceneSourceIndex ?? 0) + 1) % SOURCE_STATES.length;

                        const source = getCurrentSource(this);
                        for (const widget of getSceneSelectors(this)) {
                            applyWidgetValue(widget, source, this);
                        }

                        updateSourceButton(this);
                        saveSceneComposerState(this);
                        this.setDirtyCanvas(true, true);
                    },
                },
            ]);

            restoreSceneComposerState(this);
            saveSceneComposerState(this);
            this.setDirtyCanvas(true, true);

            return result;
        };
    },
});
