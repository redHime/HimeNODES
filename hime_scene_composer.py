# ✨ HimeSCENEcomposer: choose and separate assembled or loaded scene fragments ✨
# Returns one STRING output for every scene grimoire.

from collections import OrderedDict

from ._hime_common import SCENE_NAMES, SCENE_SETS, lines_to_tags, parse_recipe_sections, set_category, set_tag, tidy_prompt


def build_section_lookup(recipe):
    # Join repeated sections and drop duplicate blocks.
    collected = OrderedDict()

    for section_name, content in parse_recipe_sections(recipe):
        content = lines_to_tags(content)
        if not section_name or not content:
            continue

        blocks = collected.setdefault(section_name.casefold(), [])
        if content.casefold() not in (block.casefold() for block in blocks):
            blocks.append(content)

    return {key: tidy_prompt(", ".join(blocks)) for key, blocks in collected.items()}


class HimeSCENEcomposer:
    SCENE_NAMES = SCENE_NAMES

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": OrderedDict(
                (scene_name, (["none", "assembled", "loaded"], {"default": "none"}))
                for scene_name in cls.SCENE_NAMES
            ),
            # Keep forced inputs after the selector widgets.
            "optional": OrderedDict([
                ("assembled_scene", ("STRING", {"forceInput": True})),
                ("loaded_scene", ("STRING", {"forceInput": True})),
            ]),
        }

    RETURN_TYPES = tuple("STRING" for _ in SCENE_NAMES)
    RETURN_NAMES = SCENE_NAMES
    DESCRIPTION = (
        "✨ Choose and separate assembled or loaded scene fragments ✨ "
        "Takes each section from the loaded or the assembled recipe. One STRING output per section."
    )
    FUNCTION = "compose_scene"
    CATEGORY = "HimeNODES/scene"

    def compose_scene(self, assembled_scene="", loaded_scene="", **kwargs):
        sources = {
            "assembled": build_section_lookup(assembled_scene),
            "loaded": build_section_lookup(loaded_scene),
        }

        return tuple(
            self.section_text(sources.get(kwargs.get(scene_name, "none"), {}), scene_name)
            for scene_name in self.SCENE_NAMES
        )

    INCLUDES = {}

    def section_text(self, lookup, scene_name):
        # Its own section, or else the old sections listed in "includes".
        key = scene_name.casefold()
        if key in lookup:
            return lookup[key]
        parts = [lookup[other] for other in self.INCLUDES.get(scene_name, ()) if other in lookup]
        return tidy_prompt(", ".join(parts))


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# One composer node per version: HimeSCENEcomposer for full, HimeSCENEcomposerLIGHT for light...
for _set_name, _set in SCENE_SETS.items():
    _tag = set_tag(_set_name)
    _node = f"HimeSCENEcomposer{_tag}"
    NODE_CLASS_MAPPINGS[_node] = type(_node, (HimeSCENEcomposer,), {
        "SCENE_NAMES": _set["names"],
        "INCLUDES": _set["includes"],
        "RETURN_TYPES": tuple("STRING" for _ in _set["names"]),
        "RETURN_NAMES": _set["names"],
        "CATEGORY": set_category("HimeNODES/scene", _set_name),
    })
    NODE_DISPLAY_NAME_MAPPINGS[_node] = " ".join(part for part in ("HimeSCENE", _tag, "composer") if part)
