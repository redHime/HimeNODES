# ✨ HimeCHARACTERcomposer: the melting pot that brings a character to life ✨
# Selects groups from loaded or assembled character recipes.
# UNSORTED_PROMPT preserves text outside the current groups.

from ._hime_common import (
    CHARACTER_GROUPS,
    CHARACTER_SETS,
    set_category,
    set_tag,
    lines_to_tags,
    parse_recipe_sections,
    tidy_prompt,
)


UNSORTED_PROMPT_INPUT = "UNSORTED_PROMPT"


def get_section_text(sections, group):
    """All blocks of one group in a recipe, joined.

    A light group also reads the full-version sections listed in its
    "includes" (for example SUBJECT reads COUNT and IDENTITY)."""
    accepted = {group["name"].casefold(), *(name.casefold() for name in group.get("includes", []))}
    parts = [
        lines_to_tags(content)
        for name, content in sections
        if name is not None and name.casefold() in accepted
    ]
    return tidy_prompt(", ".join(part for part in parts if part))


def collect_unsorted_text(section_sets, groups, seen_texts):
    """Text from sections that are not current groups, without headers."""
    standard_names = set()
    for group in groups:
        standard_names.add(group["name"].casefold())
        standard_names.update(name.casefold() for name in group.get("includes", []))
    extra_parts = []

    for sections in section_sets:
        for name, content in sections:
            if name is not None and name.casefold() in standard_names:
                continue
            text = lines_to_tags(content)
            if text and text.casefold() not in seen_texts:
                seen_texts.add(text.casefold())
                extra_parts.append(text)

    return extra_parts


class HimeCHARACTERcomposer:
    GROUPS = CHARACTER_GROUPS

    @classmethod
    def INPUT_TYPES(cls):
        required_inputs = {}

        for group in cls.GROUPS:
            required_inputs[group["name"]] = (
                ["none", "loaded", "assembled"],
                {
                    "default": "none",
                    "tooltip": (
                        "Choose this section from the loaded character, "
                        "the newly assembled character, or disable it."
                    ),
                    # The frontend reads these custom mode lists.
                    "hime_frame": group["frame"],
                    "hime_clothing": group["clothing"],
                },
            )

        # Keep unsorted text after every standard group.
        required_inputs[UNSORTED_PROMPT_INPUT] = (
            ["none", "loaded", "assembled", "both"],
            {
                "default": "none",
                "tooltip": (
                    "Recover prompt text outside the current standard groups. "
                    "Section headers are always removed; choose either recipe, "
                    "both recipes, or disable recovery."
                ),
            },
        )

        return {
            "required": required_inputs,
            "optional": {
                "loaded_character": (
                    "STRING",
                    {"forceInput": True, "tooltip": "Character recipe supplied by HimeCHARACTERloader."},
                ),
                "assembled_character": (
                    "STRING",
                    {"forceInput": True, "tooltip": "Character recipe supplied by HimeCHARACTERassemble."},
                ),
                "additional_prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": "",
                        "tooltip": (
                            "Additional prompt inserted after the selected standard "
                            "groups and before the selected UNSORTED_PROMPT text."
                        ),
                    },
                ),
            },
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("character",)
    FUNCTION = "make_character"
    CATEGORY = "HimeNODES/character"
    OUTPUT_NODE = True
    DESCRIPTION = (
        "✨ The melting pot that brings a character to life ✨ "
        "Takes each section from the loaded or the assembled recipe. "
        "UNSORTED_PROMPT recovers text outside the current groups, without its headers."
    )

    def make_character(self, loaded_character="", assembled_character="", additional_prompt="", **kwargs):
        sources = {
            "loaded": parse_recipe_sections(loaded_character),
            "assembled": parse_recipe_sections(assembled_character),
        }

        prompt_parts = []
        seen_texts = set()

        def add(text):
            if text and text.casefold() not in seen_texts:
                seen_texts.add(text.casefold())
                prompt_parts.append(text)

        for group in self.GROUPS:
            sections = sources.get(kwargs.get(group["name"], "none"))
            if sections is not None:
                add(get_section_text(sections, group))

        add(lines_to_tags(additional_prompt))

        unsorted_selection = kwargs.get(UNSORTED_PROMPT_INPUT, "none")
        if unsorted_selection == "both":
            unsorted_sources = (sources["loaded"], sources["assembled"])
        elif unsorted_selection in sources:
            unsorted_sources = (sources[unsorted_selection],)
        else:
            unsorted_sources = ()

        # UNSORTED_PROMPT runs last and never emits section headers.
        prompt_parts.extend(collect_unsorted_text(unsorted_sources, self.GROUPS, seen_texts))

        final_prompt = tidy_prompt(", ".join(prompt_parts))
        return {"ui": {"text": [final_prompt]}, "result": (final_prompt,)}


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# One composer node per version: HimeCHARACTERcomposer for full, HimeCHARACTERcomposerLIGHT for light...
for _set_name, _set in CHARACTER_SETS.items():
    _tag = set_tag(_set_name)
    _node = f"HimeCHARACTERcomposer{_tag}"
    NODE_CLASS_MAPPINGS[_node] = type(_node, (HimeCHARACTERcomposer,), {
        "GROUPS": _set["groups"],
        "CATEGORY": set_category("HimeNODES/character", _set_name),
    })
    NODE_DISPLAY_NAME_MAPPINGS[_node] = " ".join(part for part in ("HimeCHARACTER", _tag, "composer") if part)
