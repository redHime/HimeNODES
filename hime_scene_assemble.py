# ✨ HimeSCENEassemble: bind separate scene fragments into a reusable recipe ✨
# Combines scene outputs into a recipe that can be saved in SCENES/.
# Every version (full, light, superlight...) gets its own assemble node.

from collections import OrderedDict

from ._hime_common import SCENE_NAMES, SCENE_SETS, assemble_recipe, set_category, set_tag


class HimeSCENEassemble:
    SCENE_NAMES = SCENE_NAMES

    @classmethod
    def INPUT_TYPES(cls):
        optional_inputs = OrderedDict(
            (scene_name, ("STRING", {"forceInput": True}))
            for scene_name in cls.SCENE_NAMES
        )
        optional_inputs["scene_name"] = (
            "STRING",
            {
                "default": "New_Scene",
                "tooltip": "Name used by SAVE NEW SCENE. Spaces become underscores.",
            },
        )
        return {"required": {}, "optional": optional_inputs}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("assembled_scene",)
    FUNCTION = "make_scene_prompt"
    CATEGORY = "HimeNODES/scene"
    OUTPUT_NODE = True
    DESCRIPTION = (
        "✨ Bind separate scene fragments into a reusable recipe ✨ "
        "Joins the connected scene parts. SAVE NEW SCENE writes the recipe to SCENES/."
    )

    def make_scene_prompt(self, scene_name="New_Scene", **kwargs):
        combined = assemble_recipe(self.SCENE_NAMES, kwargs)
        return {
            "ui": {"text": [combined], "scene_name": [scene_name]},
            "result": (combined,),
        }


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# One assemble node per version: HimeSCENEassemble for full, HimeSCENEassembleLIGHT for light...
for _set_name, _set in SCENE_SETS.items():
    _tag = set_tag(_set_name)
    _node = f"HimeSCENEassemble{_tag}"
    NODE_CLASS_MAPPINGS[_node] = type(_node, (HimeSCENEassemble,), {
        "SCENE_NAMES": _set["names"],
        "CATEGORY": set_category("HimeNODES/scene", _set_name),
    })
    NODE_DISPLAY_NAME_MAPPINGS[_node] = " ".join(part for part in ("HimeSCENE", _tag, "assemble") if part)
