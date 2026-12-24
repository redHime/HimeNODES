# ✨ HimeCOMBINER: the steaming cauldron of promptcrafting ✨
# Builds positive and negative prompts from toggleable sections.
# Dynamic HimePOSITIVE nodes use options/hime_order_<name>.toml or .txt.
# Prompt cleanup is adapted from pythongosssss' StringFunction.


import os
import re
import glob

from ._hime_common import load_toml, sanitize_name, tidy_prompt
from ._hime_paths import OPTIONS_DIR


def force_prompt(prompt, mode):
    if mode == "danbooru tags":
        prompt = re.sub(r"[ \t]*_[ \t]*", "_", prompt)
        prompt = re.sub(r"(?<=[\w)])[ \t]+(?=[\w(])", "_", prompt)
        prompt = re.sub(r"(?<=_)\(([^()\r\n]*)\)", lambda match: (r"\(" + match.group(1) + r"\)"), prompt)

        return prompt

    if mode == "plain text":
        prompt = prompt.replace("_", " ")

        return re.sub(r"[ \t]{2,}", " ", prompt)

    return prompt


def place_quality(parts, quality, status):
    """Put the quality block before, after, or on both sides of the prompt."""
    quality = (quality or "").strip()
    if not quality or status not in ("before", "after", "both"):
        return parts
    before = [quality] if status in ("before", "both") else []
    after = [quality] if status in ("after", "both") else []
    return before + parts + after


class HimeNEGATIVE:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "tidy_tags": (["yes", "no"], {"default": "yes"}),
                "force_format": (["off", "danbooru tags", "plain text"], {"default": "off"})
            },
            "optional": {
                "quality": ("STRING", {"multiline": True}),
                "quality_status": (
                    ["off", "before", "after", "both"],
                    {"default": "off"}
                ),

                "negative_1": ("STRING", {"multiline": True}),
                "negative_1_active": ("BOOLEAN", {"default": True}),
                "negative_2": ("STRING", {"multiline": True}),
                "negative_2_active": ("BOOLEAN", {"default": False}),
                "negative_3": ("STRING", {"multiline": True}),
                "negative_3_active": ("BOOLEAN", {"default": False}),

                "positive_strength": ("FLOAT", {
                    "default": 0.95,
                    "min": 0.0,
                    "max": 1.1,
                    "step": 0.05,
                    "round": 0.05,
                    "display": "slider"
                }),
                # Keep the forced input last to preserve widget order.
                "from_positive": ("STRING", {"forceInput": True}),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("complete_prompt",)
    FUNCTION = "combine"
    OUTPUT_NODE = True
    CATEGORY = "HimeNODES/utility"
    DESCRIPTION = (
        "✨ The banishing cauldron ✨ "
        "Builds a negative prompt from three blocks with switches, quality tags, and an optional weighted for_negative input."
    )

    def combine(self, tidy_tags, 
                force_format="off",
                quality="", quality_status="off",
                negative_1="", negative_1_active=True,
                negative_2="", negative_2_active=False,
                negative_3="", negative_3_active=False,
                from_positive="", positive_strength=0.95):

        is_tidy = tidy_tags == "yes"
        joiner = ", " if is_tidy else " "

        # Collect active negative blocks.
        prompt_parts = []
        if negative_1_active and negative_1.strip():
            prompt_parts.append(negative_1.strip())
        if negative_2_active and negative_2.strip():
            prompt_parts.append(negative_2.strip())
        if negative_3_active and negative_3.strip():
            prompt_parts.append(negative_3.strip())

        # Insert quality at the selected position.
        prompt_parts = place_quality(prompt_parts, quality, quality_status)

        # Format each block before joining.
        prompt_parts = [
            force_prompt(part, force_format)
            for part in prompt_parts
            if part
        ]

        # Append the weighted positive text.
        from_positive_clean = from_positive.strip()
        if positive_strength > 0.0 and from_positive_clean:
            formatted_positive = force_prompt(
                from_positive_clean,
                force_format
            )

            prompt_parts.append(
                f"({formatted_positive}:{positive_strength:.2f})"
            )

        prompt_final = joiner.join(prompt_parts)

        if is_tidy:
            prompt_final = tidy_prompt(prompt_final)

        return {
            "ui": {"text": [prompt_final]},
            "result": (prompt_final,)
        }


class HimePOSITIVE:
    # This generic node is always available without an order file.

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "tidy_tags": (["yes", "no"], {}),
                "force_format": (["off", "danbooru tags", "plain text"], {"default": "off"})
            },
            "optional": {
                "quality": ("STRING", {"multiline": True}),
                "quality_status": (["off", "before", "after", "both"], {"default": "after"}),
                "positive_1": ("STRING", {"multiline": True}),
                "positive_1_active": ("BOOLEAN", {"default": True}),
                "positive_2": ("STRING", {"multiline": True}),
                "positive_2_active": ("BOOLEAN", {"default": False}),
                "positive_3": ("STRING", {"multiline": True}),
                "positive_3_active": ("BOOLEAN", {"default": False}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("complete_prompt", "for_negative")
    FUNCTION = "combine"
    OUTPUT_NODE = True
    CATEGORY = "HimeNODES/utility"
    DESCRIPTION = (
        "✨ The steaming cauldron of promptcrafting ✨ "
        "Builds a positive prompt from three blocks with switches, and quality tags."
    )

    def combine(self, tidy_tags,
                force_format="off",
                quality="", quality_status="after",
                positive_1="", positive_1_active=True,
                positive_2="", positive_2_active=False,
                positive_3="", positive_3_active=False):

        is_tidy = tidy_tags == "yes"
        joiner = ", " if is_tidy else " "

        # Collect active positive blocks.
        prompt_parts = []
        if positive_1_active and positive_1.strip():
            prompt_parts.append(positive_1.strip())
        if positive_2_active and positive_2.strip():
            prompt_parts.append(positive_2.strip())
        if positive_3_active and positive_3.strip():
            prompt_parts.append(positive_3.strip())

        # Insert quality at the selected position.
        prompt_parts = place_quality(prompt_parts, quality, quality_status)

        # Format each block before joining.
        prompt_parts = [
            force_prompt(part, force_format)
            for part in prompt_parts
            if part
        ]

        prompt_final = joiner.join(prompt_parts)

        if is_tidy:
            prompt_final = tidy_prompt(prompt_final)

        return {
            "ui": {"text": [prompt_final]},
            "result": (prompt_final, ""),
        }


ORDER_SEARCH_DIRS = [str(OPTIONS_DIR)]
ORDER_FILE_RE = re.compile(r"^hime_order_(.+)\.(toml|txt)$", re.IGNORECASE)
_sanitize_name = sanitize_name


def discover_order_files():
    # Create one HimePOSITIVE node for each order file.
    found = {}
    for directory in ORDER_SEARCH_DIRS:
        if not os.path.isdir(directory):
            continue
        local = {}
        for path in sorted(glob.glob(os.path.join(directory, "hime_order_*"))):
            match = ORDER_FILE_RE.match(os.path.basename(path))
            if not match:
                continue
            raw_name, ext = match.group(1), match.group(2).lower()
            if raw_name in local and local[raw_name][1] == "toml":
                continue
            local[raw_name] = (path, ext)
        for raw_name, (path, _ext) in local.items():
            found.setdefault(raw_name, path)
    return found


def parse_order_file(path):
    data = load_toml(path)

    raw_order = data.get("order")
    if raw_order is None:
        raise ValueError("missing 'order' array")
    if not isinstance(raw_order, list):
        raise ValueError("'order' must be an array of strings")

    label = data.get("label")

    seen = set()
    field_order = []
    for item in raw_order:
        name = _sanitize_name(str(item).lower())
        if not name or name == "quality" or name in seen:
            continue
        seen.add(name)
        field_order.append(name)

    return field_order, label


def make_hime_positive_class(name, field_order):
    field_order = tuple(field_order)

    def input_types(cls):
        optional = {
            "quality": ("STRING", {"multiline": True}),
            "quality_status": (
                ["off", "before", "after", "both"],
                {"default": "after"}
            ),
        }

        for field_name in field_order:
            optional[field_name] = (
                "STRING",
                {"multiline": True}
            )

            # Every field defaults to "only positive".
            optional[f"{field_name}_status"] = (
                ["off", "only positive", "also negative"],
                {"default": "only positive"}
            )

        return {
            "required": {
                "tidy_tags": (
                    ["yes", "no"],
                    {"default": "yes"}
                ),
                "force_format": (
                    ["off", "danbooru tags", "plain text"],
                    {"default": "off"}
                ),
            },
            "optional": optional,
        }

    def combine(
        self,
        tidy_tags,
        force_format="off",
        quality="",
        quality_status="off",
        **kwargs
    ):
        is_tidy = tidy_tags == "yes"
        joiner = ", " if is_tidy else " "

        # Collect fields in the configured order.
        positive_parts = []
        negative_parts = []

        for field_name in field_order:
            val = (kwargs.get(field_name) or "").strip()

            status = kwargs.get(
                f"{field_name}_status",
                "only positive"
            )

            if not val or status == "off":
                continue

            positive_parts.append(val)

            if status == "also negative":
                negative_parts.append(val)

        # Insert quality at the selected position.
        positive_parts = place_quality(positive_parts, quality, quality_status)

        # Format each block before joining.
        positive_parts = [
            force_prompt(part, force_format)
            for part in positive_parts
            if part
        ]

        negative_parts = [
            force_prompt(part, force_format)
            for part in negative_parts
            if part
        ]

        full_prompt = joiner.join(positive_parts)
        negative_prompt = joiner.join(negative_parts)

        if is_tidy:
            full_prompt = tidy_prompt(full_prompt)
            negative_prompt = tidy_prompt(negative_prompt)

        return {
            "ui": {
                "text": [full_prompt]
            },
            "result": (
                full_prompt,
                negative_prompt
            ),
        }

    class_name = f"HimePOSITIVE{_sanitize_name(name)}"

    return type(class_name, (object,), {
        "__init__": lambda self: None,
        "INPUT_TYPES": classmethod(input_types),
        "RETURN_TYPES": ("STRING", "STRING"),
        "RETURN_NAMES": ("complete_prompt", "for_negative"),
        "FUNCTION": "combine",
        "OUTPUT_NODE": True,
        "CATEGORY": "HimeNODES/utility",
        "DESCRIPTION": (
            "✨ A cauldron that follows your own recipe order ✨ "
            "Builds a positive prompt in the order set by its options file. "
            "Sections set to 'also negative' also go to for_negative."
        ),
        "combine": combine,
        "HIME_FIELD_ORDER": field_order,
    })


NODE_CLASS_MAPPINGS = {
    "HimeNEGATIVE": HimeNEGATIVE,
    "HimePOSITIVE": HimePOSITIVE,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "HimeNEGATIVE": "HimeNEGATIVE (combine | preview)",
    "HimePOSITIVE": "HimePOSITIVE (combine | preview)",
}

_order_files = discover_order_files()

for _name, _path in _order_files.items():
    try:
        _field_order, _label = parse_order_file(_path)
    except Exception as exc:
        print(f"[HimeCOMBINER] Skipping {_path}: {exc}")
        continue
    if not _field_order:
        print(f"[HimeCOMBINER] Skipping {_path}: no usable field names in 'order'.")
        continue

    _cls = make_hime_positive_class(_name, _field_order)
    NODE_CLASS_MAPPINGS[_cls.__name__] = _cls
    NODE_DISPLAY_NAME_MAPPINGS[_cls.__name__] = f"HimePOSITIVE {_label or _name} (combine | preview)"
