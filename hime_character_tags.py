# ✨ HimeCHARACTERtags: alchemical ingredients for character promptcrafting ✨
# Creates one node for each options/character/hime_tags_<version>_<name> file:
#   hime_tags_full_body  (or hime_tags_body)  -> HimeCHARACTERbody
#   hime_tags_light_body                      -> HimeCHARACTERLIGHT_body
# Every TOML group becomes a separate STRING output.

from ._hime_common import (
    CHARACTER_SETS,
    set_category,
    set_tag,
    collect_group_tags,
    grimoire_input_types,
    join_tags,
)


class HimeCHARACTERtags:
    TAGS_FILE = ""
    GRIMOIRE_DATA = {}
    WIDGET_GROUPS = {}
    RETURN_TYPES = ()
    RETURN_NAMES = ()
    DESCRIPTION = (
        "✨ Alchemical ingredients for character promptcrafting ✨ "
        "Each dropdown adds one tag. Every group has its own STRING output."
    )
    FUNCTION = "make_prompt"
    CATEGORY = "HimeNODES/character"

    @classmethod
    def INPUT_TYPES(cls):
        return grimoire_input_types(cls.WIDGET_GROUPS, cls.GRIMOIRE_DATA)

    def make_prompt(self, tidy_tags="yes", **kwargs):
        return tuple(
            join_tags(collect_group_tags(widgets, kwargs, self.GRIMOIRE_DATA), tidy_tags)
            for widgets in self.WIDGET_GROUPS.values()
        )


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

for set_name, character_set in CHARACTER_SETS.items():
    tag = set_tag(set_name)
    prefix = f"HimeCHARACTER{tag}_" if tag else "HimeCHARACTER"
    category = set_category("HimeNODES/character", set_name)
    for grimoire in character_set["grimoires"]:
        base_name = f"{prefix}{grimoire['name']}"
        node_name = base_name
        number = 2
        while node_name in NODE_CLASS_MAPPINGS:
            node_name = f"{base_name}{number}"
            number += 1

        groups = tuple(grimoire["widget_groups"].keys())
        NODE_CLASS_MAPPINGS[node_name] = type(
            node_name,
            (HimeCHARACTERtags,),
            {
                "TAGS_FILE": grimoire["file_name"],
                "GRIMOIRE_DATA": grimoire["data"],
                "WIDGET_GROUPS": grimoire["widget_groups"],
                "CATEGORY": category,
                "RETURN_TYPES": tuple("STRING" for _ in groups),
                "RETURN_NAMES": groups,
            },
        )
        # Name shown in ComfyUI, with spaces: "HimeCHARACTER LIGHT body".
        display = " ".join(part for part in ("HimeCHARACTER", tag, grimoire['name']) if part)
        NODE_DISPLAY_NAME_MAPPINGS[node_name] = display + node_name[len(base_name):]
