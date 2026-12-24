// Data-driven controls for HimeCHARACTERcomposer.
// Group tables can declare modes in their TOML metadata:
//     frame = ["PORTRAIT", "UPPER BODY", "FULL BODY"]
//     clothing = ["DRESSED", "NAKED"]
//
// Buttons display their current state and list every available state.

import { app } from "../../../scripts/app.js";
import {
    addTopButtons,
    compactSavedValues,
    findButton,
    restoreAll,
    saveWidgetValues,
    setButtonText,
} from "./hime_widget_state.js";


// One composer per version: HimeCHARACTERcomposer, HimeCHARACTERcomposerLIGHT...
const NODE_PATTERN = /^HimeCHARACTERcomposer[A-Z0-9]*$/;
const MODE_DIMENSIONS = ["frame", "clothing"];
const COMPOSER_STATE_PROPERTY = "hime_composer_state";

const MODE_BUTTON_NAMES = {
    frame: "hime_frame_toggle",
    clothing: "hime_clothing_toggle",
};

const MODE_BUTTON_LABELS = {
    frame: "FRAME",
    clothing: "CLOTHING",
};

// One definition per composer node (full and LIGHT have different groups).
const composerDefinitions = new Map();


function canonicalMode(value) {
    return String(value ?? "").trim().toLocaleLowerCase();
}


function normalizeModeList(value) {
    if (!Array.isArray(value)) return [];

    const values = [];
    const seenValues = new Set();

    for (const item of value) {
        const label = String(item ?? "").trim();
        const canonicalLabel = canonicalMode(label);

        if (!label || seenValues.has(canonicalLabel)) continue;

        seenValues.add(canonicalLabel);
        values.push(label);
    }

    return values;
}


function isWildcard(value) {
    const canonicalValue = canonicalMode(value);

    return canonicalValue === "*" || canonicalValue === "all";
}


function readComposerDefinition(nodeData) {
    const requiredInputs = nodeData?.input?.required ?? {};
    const groupRules = new Map();

    const modes = {
        frame: [],
        clothing: [],
    };

    const seenModes = {
        frame: new Set(),
        clothing: new Set(),
    };

    for (const [groupName, inputDefinition] of Object.entries(requiredInputs)) {
        const inputOptions = Array.isArray(inputDefinition)
            ? inputDefinition[1] ?? {}
            : {};

        const rules = {
            frame: [],
            clothing: [],
        };

        for (const dimension of MODE_DIMENSIONS) {
            rules[dimension] = normalizeModeList(
                inputOptions[`hime_${dimension}`]
            );

            for (const mode of rules[dimension]) {
                if (isWildcard(mode)) continue;

                const canonicalValue = canonicalMode(mode);

                if (seenModes[dimension].has(canonicalValue)) continue;

                seenModes[dimension].add(canonicalValue);
                modes[dimension].push(mode);
            }
        }

        if (rules.frame.length || rules.clothing.length) {
            groupRules.set(groupName, rules);
        }
    }

    return {
        groupRules,
        modes,
    };
}


function updateWidgetValue(widget, value) {
    if (!widget || widget.value === value) return;

    widget.value = value;

    if (widget.inputEl) {
        widget.inputEl.value = value;
    }

    widget.onChange?.(value);
}


function getCurrentSource(node) {
    return node.assembledLoadedMode
        ? "assembled"
        : "loaded";
}


function resetModeIndices(node) {
    node.himeComposerModeIndices = {};

    for (const dimension of MODE_DIMENSIONS) {
        // The first click after RESET applies the first configured mode.
        node.himeComposerModeIndices[dimension] = -1;
    }
}


function getSelectedMode(node, modes, dimension) {
    const modeList = modes[dimension];

    const selectedIndex =
        node.himeComposerModeIndices?.[dimension] ?? -1;

    if (!modeList.length || selectedIndex < 0) {
        return "";
    }

    return modeList[selectedIndex % modeList.length];
}


function saveComposerState(node, modes, info = null) {
    const state = {
        source: getCurrentSource(node),
        modes: {},
    };

    for (const dimension of MODE_DIMENSIONS) {
        state.modes[dimension] = getSelectedMode(
            node,
            modes,
            dimension
        );
    }

    node.properties ??= {};
    node.properties[COMPOSER_STATE_PROPERTY] = state;

    if (info) {
        info.properties ??= {};
        info.properties[COMPOSER_STATE_PROPERTY] = state;
    }
}


function restoreComposerState(node, modes, info = null) {
    const state = (
        info?.properties?.[COMPOSER_STATE_PROPERTY]
        ?? node.properties?.[COMPOSER_STATE_PROPERTY]
    );

    node.assembledLoadedMode = state?.source === "assembled";
    resetModeIndices(node);

    for (const dimension of MODE_DIMENSIONS) {
        const savedMode = canonicalMode(state?.modes?.[dimension]);
        if (!savedMode) continue;

        node.himeComposerModeIndices[dimension] = modes[dimension]
            .findIndex(mode => canonicalMode(mode) === savedMode);
    }

    updateSourceButton(node);
    updateModeButtonLabels(node, modes);
}


function getModeButtonLabel(node, modes, dimension) {
    const selectedMode =
        getSelectedMode(node, modes, dimension) || "NONE";

    return `${MODE_BUTTON_LABELS[dimension]}: ${selectedMode}`;
}


function getModeButtonTooltip(modes, dimension) {
    const availableModes = modes[dimension];

    const modeList = availableModes
        .map(mode => `• ${mode}`)
        .join("\n");

    return [
        `${MODE_BUTTON_LABELS[dimension]} — current state`,
        "Click to select the next state.",
        "",
        "Available states:",
        modeList,
        "• NONE (after RESET TAGS)",
    ].join("\n");
}


function updateSourceButton(node) {
    const button = findButton(
        node,
        "assembled_loaded_toggle"
    );

    if (!button) return;

    setButtonText(
        button,
        `SOURCE: ${getCurrentSource(node).toLocaleUpperCase()}`,
        [
            "SOURCE — current recipe source",
            "Click to switch source.",
            "",
            "Available states:",
            "• LOADED",
            "• ASSEMBLED",
        ].join("\n")
    );
}


function ruleMatches(ruleValues, selectedMode) {
    if (!ruleValues.length) return true;

    const canonicalSelection = canonicalMode(selectedMode);

    return ruleValues.some(
        value =>
            isWildcard(value)
            || canonicalMode(value) === canonicalSelection
    );
}


function applyComposerModes(node, definition) {
    const widgetMap = new Map(
        (node.widgets ?? [])
            .filter(widget => widget.type === "combo")
            .map(widget => [widget.name, widget])
    );

    const source = getCurrentSource(node);

    for (const [groupName, rules] of definition.groupRules) {
        const widget = widgetMap.get(groupName);

        if (!widget) continue;

        const isActive = MODE_DIMENSIONS.every(dimension => {
            if (!rules[dimension].length) {
                return true;
            }

            const selectedMode = getSelectedMode(
                node,
                definition.modes,
                dimension
            );

            if (!selectedMode) {
                return false;
            }

            return ruleMatches(
                rules[dimension],
                selectedMode
            );
        });

        updateWidgetValue(
            widget,
            isActive ? source : "none"
        );
    }

    node.setDirtyCanvas?.(true, true);
}


function updateModeButtonLabels(node, modes) {
    for (const dimension of MODE_DIMENSIONS) {
        const button = findButton(
            node,
            MODE_BUTTON_NAMES[dimension]
        );

        if (!button) continue;

        setButtonText(
            button,
            getModeButtonLabel(node, modes, dimension),
            getModeButtonTooltip(modes, dimension)
        );
    }
}


function addComposerControls(node, definition) {
    node.widgets ??= [];
    node.assembledLoadedMode = false;

    resetModeIndices(node);

    const buttons = [
        {
            name: "reset_tags",
            label: "RESET TAGS",
            tooltip: "Reset every group, source and composer state.",
            callback: () => {
                for (const widget of node.widgets) {
                    if (widget.type === "combo") {
                        updateWidgetValue(widget, "none");
                    } else if (widget.type === "customtext") {
                        updateWidgetValue(widget, "");
                    }
                }

                node.assembledLoadedMode = false;
                resetModeIndices(node);

                updateSourceButton(node);
                updateModeButtonLabels(node, definition.modes);
                saveComposerState(node, definition.modes);

                node.setDirtyCanvas?.(true, true);
            },
        },
        {
            name: "assembled_loaded_toggle",
            label: "SOURCE: LOADED",
            callback: () => {
                node.assembledLoadedMode = !node.assembledLoadedMode;

                const targetMode = getCurrentSource(node);

                for (const widget of node.widgets) {
                    if (widget.type === "combo" && widget.value !== "none") {
                        updateWidgetValue(widget, targetMode);
                    }
                }

                updateSourceButton(node);
                saveComposerState(node, definition.modes);
                node.setDirtyCanvas?.(true, true);
            },
        },
    ];

    // Clothing precedes frame in the control bar.
    for (const dimension of ["clothing", "frame"]) {
        if (!definition.modes[dimension].length) continue;

        buttons.push({
            name: MODE_BUTTON_NAMES[dimension],
            label: getModeButtonLabel(node, definition.modes, dimension),
            tooltip: getModeButtonTooltip(definition.modes, dimension),
            callback: () => {
                const modeList = definition.modes[dimension];
                const currentIndex = node.himeComposerModeIndices[dimension];

                node.himeComposerModeIndices[dimension] =
                    (currentIndex + 1) % modeList.length;

                applyComposerModes(node, definition);
                updateModeButtonLabels(node, definition.modes);
                saveComposerState(node, definition.modes);
            },
        });
    }

    // The control bar always sits above the ordinary widgets.
    addTopButtons(node, buttons);

    restoreComposerState(
        node,
        definition.modes
    );
    saveComposerState(
        node,
        definition.modes
    );

    node.setDirtyCanvas?.(true, true);
}


app.registerExtension({
    name: "redHime.HimeNODES.characterComposer",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (!NODE_PATTERN.test(nodeData.name)) return;

        const composerDefinition =
            readComposerDefinition(nodeData);
        composerDefinitions.set(nodeData.name, composerDefinition);

        const originalOnConfigure = nodeType.prototype.onConfigure;
        const originalOnSerialize = nodeType.prototype.onSerialize;

        nodeType.prototype.onConfigure = function (info) {
            const result = originalOnConfigure?.apply(this, arguments);

            restoreAll(this, info);
            restoreComposerState(
                this,
                composerDefinition.modes,
                info
            );

            return result;
        };

        nodeType.prototype.onSerialize = function (info) {
            const result = originalOnSerialize?.apply(this, arguments);

            saveComposerState(
                this,
                composerDefinition.modes,
                info
            );
            saveWidgetValues(this, info);
            compactSavedValues(this, info);

            return result;
        };
    },

    async nodeCreated(node) {
        const nodeName =
            node.comfyClass ?? node.type;

        if (!NODE_PATTERN.test(nodeName)) return;

        addComposerControls(
            node,
            composerDefinitions.get(nodeName)
        );
    },
});