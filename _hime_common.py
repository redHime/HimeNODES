# Shared HimeNODES helpers.
# Everything that several nodes need lives here, so each fix happens once.
# Files whose name starts with "_" are not loaded as nodes.

import os
import re
from collections import OrderedDict
from pathlib import Path, PurePosixPath

from ._hime_paths import CHARACTER_OPTIONS_DIR, SCENE_OPTIONS_DIR

try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        tomllib = None


GRIMOIRE_PREFIX = "hime_tags_"
GRIMOIRE_EXTENSIONS = (".toml", ".txt")
DEFAULT_FILE_PRIORITY = 9999
FILE_METADATA_KEYS = {"file_priority"}
WIDGET_METADATA_KEYS = {"type", "label", "default", "file_priority", "palettes"}
RESERVED_INPUT_NAMES = {"tidy_tags"}
GROUP_MODE_KEYS = ("frame", "clothing")

# Recipe section headers such as [HAIR COLOR] must occupy their own line.
SECTION_HEADER_PATTERN = re.compile(r"^\s*\[([^\[\]\r\n]*)\]\s*$")


# --- Prompt text -------------------------------------------------------------

def tidy_prompt(prompt):
    """Clean separators without changing tag syntax: one space, one comma."""
    prompt = re.sub(r"\s+", " ", str(prompt or ""))
    prompt = re.sub(r"\s+,", ",", prompt)
    prompt = re.sub(r",\s*,+", ",", prompt)
    prompt = re.sub(r",(?!\s|$)", ", ", prompt)
    return prompt.strip(" ,")


def lines_to_tags(text):
    """Treat every line break as a comma, then tidy the result."""
    lines = [line.strip() for line in str(text or "").splitlines()]
    return tidy_prompt(", ".join(line for line in lines if line))


def sanitize_name(name):
    return re.sub(r"[^A-Za-z0-9_]+", "_", str(name)).strip("_")


def unique_name(base_name, used_names):
    """Return base_name, or base_name2, base_name3... if already used."""
    candidate = base_name
    number = 2
    while candidate.casefold() in used_names:
        candidate = f"{base_name}{number}"
        number += 1
    used_names.add(candidate.casefold())
    return candidate


# --- TOML files --------------------------------------------------------------

def load_toml(file_path):
    if tomllib is None:
        raise RuntimeError(
            "TOML support unavailable. On Python older than 3.11 run: pip install tomli"
        )

    with open(file_path, "rb") as file:
        data = tomllib.load(file)

    if not isinstance(data, dict):
        raise ValueError("the file root must be a TOML table")

    return data


def get_file_priority(data):
    value = data.get("file_priority", DEFAULT_FILE_PRIORITY)
    if isinstance(value, bool):
        return DEFAULT_FILE_PRIORITY
    try:
        return int(value)
    except (TypeError, ValueError):
        return DEFAULT_FILE_PRIORITY


# --- Grimoires (options/character and options/scene) -------------------------

def parse_widget_groups(data):
    """Turn a grimoire into {group: [title widget, widget, ...]}."""
    widget_groups = OrderedDict()
    current_group = None

    for section, content in data.items():
        if section in FILE_METADATA_KEYS or not isinstance(content, dict):
            continue

        if section in RESERVED_INPUT_NAMES:
            raise ValueError(f"'{section}' is a reserved name")

        widget_type = str(content.get("type", "dropdown")).lower()

        # Palettes are shared lists used by "combine" widgets, never widgets.
        if widget_type == "palette":
            continue

        if widget_type == "group":
            current_group = section
            widget_groups[current_group] = [
                {"name": section, "type": "title", "config": content}
            ]
            continue

        # Widget tables declared before the first group are ignored.
        if current_group is None:
            continue

        widget_groups[current_group].append(
            {"name": section, "type": widget_type, "config": content}
        )

    return widget_groups


def has_widgets(widget_groups):
    return any(
        widget["type"] != "title"
        for widgets in widget_groups.values()
        for widget in widgets
    )


def dropdown_options(config):
    """Choices shown in a dropdown: every text entry except metadata."""
    return [
        str(key)
        for key, value in config.items()
        if key not in WIDGET_METADATA_KEYS
        and not str(key).startswith("_")
        and key != "none"
        and isinstance(value, str)
    ]


def palette_input_name(widget_name, palette_name):
    """shirt + _colors -> shirt_colors"""
    return f"{widget_name}_{str(palette_name).lstrip('_')}"


def combine_palettes(config, data):
    """The palette tables a "combine" widget uses, as (name, table) pairs."""
    names = config.get("palettes", [])
    if isinstance(names, str):
        names = [names]

    palettes = []
    for name in names:
        table = (data or {}).get(name)
        if isinstance(table, dict) and str(table.get("type", "")).lower() == "palette":
            palettes.append((str(name), table))
        else:
            print(f"[HimeNODES] Palette '{name}' not found for '{config}'.")
    return palettes


def combine_tag(prefix, item):
    """red + shirt -> red_shirt (tags) or red shirt (plain text items)."""
    joiner = " " if (" " in item and "_" not in item) else "_"
    return f"{prefix}{joiner}{item}"


def grimoire_input_types(widget_groups, data=None):
    """Widgets of a CHARACTER or SCENE tag node, after tidy_tags."""
    inputs = OrderedDict()
    inputs["tidy_tags"] = (["yes", "no"], {"default": "yes"})

    for widgets in widget_groups.values():
        for widget in widgets:
            name = widget["name"]
            config = widget["config"]

            if widget["type"] == "title":
                # Group titles are styled by the frontend extension.
                inputs[name] = ("STRING", {"default": "", "forceInput": False})
            elif widget["type"] == "multiline":
                inputs[name] = (
                    "STRING",
                    {
                        "multiline": True,
                        "default": str(config.get("default", "")),
                        "label": config.get("label", name),
                    },
                )
            else:
                inputs[name] = (
                    ["none", *dropdown_options(config)],
                    {"default": "none"},
                )

                # A "combine" item gets one extra dropdown per palette.
                if widget["type"] == "combine":
                    for palette_name, palette in combine_palettes(config, data):
                        inputs[palette_input_name(name, palette_name)] = (
                            ["none", *dropdown_options(palette)],
                            {"default": "none"},
                        )

    return {"required": inputs}


def collect_group_tags(widgets, values, data=None):
    """Tags chosen in one group's widgets, in order."""
    parts = []

    for widget in widgets:
        name = widget["name"]

        if widget["type"] == "title":
            continue

        if widget["type"] == "multiline":
            value = values.get(name, "")
            if isinstance(value, str) and value.strip():
                parts.append(value.strip())
            continue

        selection = values.get(name, "none")
        if selection == "none":
            continue

        tag = widget["config"].get(selection, "")
        if not isinstance(tag, str) or not tag.strip():
            continue
        tag = tag.strip()

        if widget["type"] == "combine":
            # Every chosen palette value makes its own tag:
            # red + plaid + shirt -> red_shirt, plaid_shirt
            combined = []
            for palette_name, palette in combine_palettes(widget["config"], data):
                choice = values.get(palette_input_name(name, palette_name), "none")
                prefix = palette.get(choice, "") if choice != "none" else ""
                if isinstance(prefix, str) and prefix.strip():
                    combined.append(combine_tag(prefix.strip(), tag))
            parts.extend(combined or [tag])
            continue

        parts.append(tag)

    return parts


def join_tags(parts, tidy_tags):
    if tidy_tags == "yes":
        return tidy_prompt(", ".join(parts))
    return " ".join(parts).strip()


def discover_grimoires(directory, log_name):
    """Read every hime_tags_<name> file once, sorted by file_priority then name."""
    directory = str(directory)
    if not os.path.isdir(directory):
        return []

    discovered = []

    for file_name in os.listdir(directory):
        stem, extension = os.path.splitext(file_name)

        if not stem.startswith(GRIMOIRE_PREFIX):
            continue
        if extension.lower() not in GRIMOIRE_EXTENSIONS:
            continue

        suffix = stem[len(GRIMOIRE_PREFIX):]
        file_path = os.path.join(directory, file_name)
        if not suffix or not os.path.isfile(file_path):
            continue

        try:
            data = load_toml(file_path)
            widget_groups = parse_widget_groups(data)
        except Exception as error:
            print(f"[{log_name}] Skipping '{file_name}': {error}")
            continue

        if not widget_groups:
            print(f"[{log_name}] Skipping '{file_name}': no valid tag groups were found")
            continue

        discovered.append({
            "file_name": file_name,
            "suffix": suffix,
            "priority": get_file_priority(data),
            "data": data,
            "widget_groups": widget_groups,
        })

    discovered.sort(key=lambda item: (item["priority"], item["file_name"].lower()))
    return discovered


def _normalize_mode_values(value):
    if isinstance(value, str):
        candidates = [value]
    elif isinstance(value, (list, tuple)):
        candidates = value
    else:
        candidates = []

    labels = []
    seen = set()
    for candidate in candidates:
        if not isinstance(candidate, str) or not candidate.strip():
            continue
        label = candidate.strip()
        if label.casefold() in seen:
            continue
        seen.add(label.casefold())
        labels.append(label)
    return labels


def _merge_character_groups(grimoires):
    # Groups shared by assemble and composer: first occurrence wins,
    # frame/clothing/includes lists from repeated groups are merged.
    groups = []
    index_by_name = {}

    for grimoire in grimoires:
        for group_name, widgets in grimoire["widget_groups"].items():
            config = widgets[0]["config"]
            modes = {
                key: _normalize_mode_values(config.get(key, []))
                for key in (*GROUP_MODE_KEYS, "includes")
            }
            canonical = group_name.casefold()

            if canonical not in index_by_name:
                index_by_name[canonical] = len(groups)
                groups.append({"name": group_name, **modes})
                continue

            existing = groups[index_by_name[canonical]]
            for key in (*GROUP_MODE_KEYS, "includes"):
                seen = {value.casefold() for value in existing[key]}
                for value in modes[key]:
                    if value.casefold() not in seen:
                        seen.add(value.casefold())
                        existing[key].append(value)

    return groups


# --- Versions (sets) -----------------------------------------------------------
# File names follow hime_tags_<version>_<node name>, for example
# hime_tags_full_body.txt, hime_tags_light_body.txt, hime_tags_superlight_body.txt.
# A file without a version (hime_tags_body.txt) belongs to "full".
# Every version gets its own tag nodes and its own assemble/composer pair.

FULL_SET = "full"


def split_set(suffix):
    """'light_body' -> ('light', 'body'); 'body' -> ('full', 'body')."""
    if "_" in suffix:
        set_name, node_name = suffix.split("_", 1)
        if set_name and node_name:
            return set_name.casefold(), node_name
    return FULL_SET, suffix


def set_tag(set_name):
    """Text added to node names: '' for full, 'LIGHT' for light."""
    if set_name == FULL_SET:
        return ""
    return re.sub(r"[^A-Za-z0-9]+", "", set_name).upper()


def set_category(base, set_name):
    return base if set_name == FULL_SET else f"{base} {set_name}"


def _group_by_set(grimoires, log_name):
    sets = OrderedDict([(FULL_SET, [])])
    seen = set()
    # Files that name their version win over old files without one.
    ordered = sorted(grimoires, key=lambda g: "_" not in g["suffix"])
    keep = []
    for grimoire in ordered:
        set_name, node_name = split_set(grimoire["suffix"])
        key = (set_name, node_name.casefold())
        if key in seen:
            print(f"[{log_name}] Skipping '{grimoire['file_name']}': another file already makes this node.")
            continue
        seen.add(key)
        grimoire["set"] = set_name
        grimoire["name"] = node_name
        keep.append(grimoire)
    for grimoire in grimoires:
        if grimoire in keep:
            sets.setdefault(grimoire["set"], []).append(grimoire)
    if not sets[FULL_SET]:
        del sets[FULL_SET]
    return sets


def _build_character_sets():
    result = OrderedDict()
    grouped = _group_by_set(discover_grimoires(CHARACTER_OPTIONS_DIR, "HimeCHARACTER"), "HimeCHARACTER")
    for set_name, grimoires in grouped.items():
        groups = _merge_character_groups(grimoires)
        result[set_name] = {
            "grimoires": grimoires,
            "groups": groups,
            "group_names": tuple(group["name"] for group in groups),
        }
    return result


def _build_scene_sets():
    result = OrderedDict()
    grouped = _group_by_set(discover_grimoires(SCENE_OPTIONS_DIR, "HimeSCENE"), "HimeSCENE")
    for set_name, found in grouped.items():
        grimoires = []
        used_names = set()
        includes = {}
        for grimoire in found:
            if not has_widgets(grimoire["widget_groups"]):
                print(f"[HimeSCENE] Skipping '{grimoire['file_name']}': no valid widgets found.")
                continue
            clean_name = sanitize_name(grimoire["name"])
            if not clean_name:
                print(f"[HimeSCENE] Skipping '{grimoire['file_name']}': empty node name.")
                continue
            scene_name = unique_name(clean_name, used_names)
            grimoire["scene_name"] = scene_name
            grimoires.append(grimoire)
            # "includes" of its group tables: old section names it can read.
            names = []
            for widgets in grimoire["widget_groups"].values():
                names += _normalize_mode_values(widgets[0]["config"].get("includes", []))
            includes[scene_name] = tuple(name.casefold() for name in names)
        if grimoires:
            result[set_name] = {
                "grimoires": grimoires,
                "names": tuple(g["scene_name"] for g in grimoires),
                "includes": includes,
            }
    return result


# Grimoires are read once when ComfyUI starts (restart after editing them),
# so the tag, assemble and composer nodes always agree with each other.
CHARACTER_SETS = _build_character_sets()
SCENE_SETS = _build_scene_sets()

_FULL_CHARACTER = CHARACTER_SETS.get(FULL_SET, {"grimoires": [], "groups": [], "group_names": ()})
CHARACTER_GRIMOIRES = _FULL_CHARACTER["grimoires"]
CHARACTER_GROUPS = _FULL_CHARACTER["groups"]
CHARACTER_GROUP_NAMES = _FULL_CHARACTER["group_names"]

_FULL_SCENE = SCENE_SETS.get(FULL_SET, {"grimoires": [], "names": (), "includes": {}})
SCENE_GRIMOIRES = _FULL_SCENE["grimoires"]
SCENE_NAMES = _FULL_SCENE["names"]


# --- Recipes (CHARACTERS/ and SCENES/) ---------------------------------------

def assemble_recipe(names, values):
    """Build a recipe text: one [NAME] block per non-empty input."""
    blocks = []
    for name in names:
        content = values.get(name, "")
        if not isinstance(content, str) or not content.strip():
            continue
        cleaned = tidy_prompt(content)
        if cleaned:
            blocks.append(f"[{name.upper()}]\n{cleaned}")
    return "\n\n".join(blocks)


def parse_recipe_sections(text):
    """Split a recipe into (section name or None, raw content) pairs."""
    sections = []
    current_name = None
    current_lines = []

    def store():
        content = "\n".join(current_lines).strip()
        if content:
            sections.append((current_name, content))

    for line in str(text or "").splitlines():
        match = SECTION_HEADER_PATTERN.fullmatch(line)
        if match:
            store()
            current_name = match.group(1).strip()
            current_lines = []
            continue
        current_lines.append(line)

    store()
    return sections


def _natural_key(value):
    return tuple(
        (1, int(part)) if part.isdigit() else (0, part)
        for part in re.split(r"(\d+)", value.casefold())
    )


def list_recipe_files(root, log_name):
    """Every .txt recipe inside root and its subfolders, as '/sub/name.txt'."""
    root = Path(root)
    if not root.is_dir():
        return []

    resolved_root = root.resolve()
    found = []
    seen = set()

    try:
        for candidate in root.rglob("*"):
            if candidate.suffix.casefold() != ".txt" or not candidate.is_file():
                continue
            try:
                resolved = candidate.resolve()
                relative = resolved.relative_to(resolved_root)
            except (OSError, ValueError):
                # Ignore links that point outside the recipe folder.
                continue
            if resolved in seen:
                continue
            seen.add(resolved)
            found.append(f"/{relative.as_posix()}")
    except OSError as error:
        print(f"[{log_name}] Cannot scan '{root}': {error}")

    return sorted(
        found,
        key=lambda path: tuple(_natural_key(part) for part in PurePosixPath(path.lstrip("/")).parts),
    )


def resolve_recipe_path(root, display_name):
    """Safe path for a '/sub/name.txt' choice, or None if invalid or missing."""
    if not isinstance(display_name, str):
        return None

    normalized = display_name.strip().replace("\\", "/").lstrip("/")
    if not normalized or "\x00" in normalized:
        return None

    relative = PurePosixPath(normalized)
    if relative.suffix.casefold() != ".txt":
        return None

    root = Path(root)
    try:
        candidate = (root / Path(*relative.parts)).resolve()
        candidate.relative_to(root.resolve())
    except (OSError, ValueError):
        return None

    return candidate if candidate.is_file() else None


def file_signature(paths, root):
    """Changes whenever one of the files is edited, so ComfyUI reloads it."""
    parts = []
    for path in paths:
        stat = path.stat()
        parts.append(f"{path.relative_to(Path(root).resolve()).as_posix()}:{stat.st_mtime_ns}:{stat.st_size}")
    return "|".join(parts)
