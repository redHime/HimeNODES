// Shared helpers for HimeNODES command buttons and saved widget values.
//
// Command buttons sit at the top of a node. Buttons have no value, and
// depending on the ComfyUI version they can shift the saved values by
// position. To stay safe, every value is also saved by its widget name in
// the node properties and restored by name when a workflow is opened.

export const VALUES_PROPERTY = "hime_widget_values";


export function isPersistentWidget(widget) {
    return (
        widget
        && widget.type !== "button"
        && widget.serialize !== false
        && widget.options?.serialize !== false
    );
}


export function getPersistentWidgets(node) {
    return (node.widgets ?? []).filter(isPersistentWidget);
}


export function setWidgetValue(widget, value) {
    if (!widget) return;

    widget.value = value;
    if (widget.inputEl) widget.inputEl.value = value;
}


// Create (or reuse) real button widgets and move them to the top, in order.
// specs: [{ name, label, tooltip, callback }]
export function addTopButtons(node, specs) {
    node.widgets ??= [];
    const buttons = [];

    for (const spec of specs) {
        let button = node.widgets.find(
            widget => widget.type === "button" && widget.name === spec.name
        );

        if (!button) {
            button = node.addWidget(
                "button",
                spec.name,
                null,
                spec.callback,
                { serialize: false }
            );
        }

        button.serialize = false;
        button.options ??= {};
        button.options.serialize = false;
        setButtonText(button, spec.label, spec.tooltip);
        buttons.push(button);
    }

    const others = node.widgets.filter(widget => !buttons.includes(widget));
    node.widgets.splice(0, node.widgets.length, ...buttons, ...others);

    return buttons;
}


export function setButtonText(button, label, tooltip) {
    if (!button) return;

    if (label !== undefined) button.label = label;

    if (tooltip !== undefined) {
        button.tooltip = tooltip;
        button.options ??= {};
        button.options.tooltip = tooltip;
    }
}


export function findButton(node, name) {
    return node.widgets?.find(
        widget => widget.type === "button" && widget.name === name
    );
}


// Save every value by widget name (call from onSerialize).
export function saveWidgetValues(node, info) {
    const values = {};

    for (const widget of getPersistentWidgets(node)) {
        values[widget.name] = widget.value;
    }

    node.properties ??= {};
    node.properties[VALUES_PROPERTY] = values;

    if (info) {
        info.properties ??= {};
        info.properties[VALUES_PROPERTY] = values;
    }
}


// Restore values by widget name (call from onConfigure).
// Returns false for workflows saved before this helper existed.
export function restoreWidgetValues(node, info) {
    const values = info?.properties?.[VALUES_PROPERTY];
    if (!values || typeof values !== "object") return false;

    for (const widget of getPersistentWidgets(node)) {
        if (Object.prototype.hasOwnProperty.call(values, widget.name)) {
            setWidgetValue(widget, values[widget.name]);
        }
    }

    return true;
}


// Remove the empty slots left by buttons before or after the real values,
// so the position-based list stays compact (call from onSerialize).
export function compactSavedValues(node, info) {
    const saved = info?.widgets_values;
    if (!Array.isArray(saved)) return;

    const count = getPersistentWidgets(node).length;

    while (saved.length > count && saved[0] === null) saved.shift();
    while (saved.length > count && saved.at(-1) === null) saved.pop();
}


// Workflows saved before values were stored by name: the position list
// may contain empty slots left by buttons. Drop them and assign the real
// values in order, which is right whichever way ComfyUI read the list.
export function restoreLegacyShift(node, info, getDefault) {
    const saved = info?.widgets_values;
    if (!Array.isArray(saved)) return;

    let first = 0;
    while (first < saved.length && saved[first] === null) first += 1;

    let last = saved.length;
    while (last > first && saved[last - 1] === null) last -= 1;

    const values = saved.slice(first, last);
    const widgets = getPersistentWidgets(node);

    // Only realign when the list clearly belongs to this layout.
    if (first === 0 && values.length !== widgets.length) return;

    widgets.forEach((widget, index) => {
        setWidgetValue(
            widget,
            index < values.length ? values[index] : getDefault(widget)
        );
    });
}


export function getWidgetDefault(widget) {
    if (widget.type === "combo") {
        const values = widget.options?.values;
        const list = typeof values === "function" ? values() : values;

        if (Array.isArray(list)) {
            return list.includes("none") ? "none" : (list[0] ?? "");
        }
    }

    return widget?.options?.default ?? "";
}


// Load order for every HimeNODES node with buttons:
// 1. very old empty-slot layout, 2. values saved by name (always wins).
export function restoreAll(node, info, getDefault = getWidgetDefault) {
    if (!restoreWidgetValues(node, info)) {
        restoreLegacyShift(node, info, getDefault);
        return false;
    }
    return true;
}
