# ✨ HimeCHARACTERassemble: the character recipe workshop ✨
# Combines character groups into a recipe that can be saved in CHARACTERS/.
# Every version (full, light, superlight...) gets its own assemble node.

from ._hime_common import CHARACTER_GROUP_NAMES, CHARACTER_SETS, assemble_recipe, set_category, set_tag


class HimeCHARACTERassemble:
    GROUP_NAMES = CHARACTER_GROUP_NAMES

    @classmethod
    def INPUT_TYPES(cls):
        optional_inputs = {
            group: ("STRING", {"forceInput": True})
            for group in cls.GROUP_NAMES
        }
        optional_inputs["character_name"] = (
            "STRING",
            {
                "default": "New_Character",
                "tooltip": "Name used by SAVE NEW CHARACTER. Spaces become underscores.",
            },
        )
        return {"required": {}, "optional": optional_inputs}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("assembled_character",)
    FUNCTION = "make_character_prompt"
    CATEGORY = "HimeNODES/character"
    OUTPUT_NODE = True
    DESCRIPTION = (
        "✨ The character recipe workshop ✨ "
        "Joins the connected groups. SAVE NEW CHARACTER writes the recipe to CHARACTERS/."
    )

    def make_character_prompt(self, character_name="New_Character", **kwargs):
        combined = assemble_recipe(self.GROUP_NAMES, kwargs)
        return {
            "ui": {"text": [combined], "character_name": [str(character_name)]},
            "result": (combined,),
        }


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# One assemble node per version: HimeCHARACTERassemble for full, HimeCHARACTERassembleLIGHT for light...
for _set_name, _set in CHARACTER_SETS.items():
    _tag = set_tag(_set_name)
    _node = f"HimeCHARACTERassemble{_tag}"
    NODE_CLASS_MAPPINGS[_node] = type(_node, (HimeCHARACTERassemble,), {
        "GROUP_NAMES": _set["group_names"],
        "CATEGORY": set_category("HimeNODES/character", _set_name),
    })
    NODE_DISPLAY_NAME_MAPPINGS[_node] = " ".join(part for part in ("HimeCHARACTER", _tag, "assemble") if part)
