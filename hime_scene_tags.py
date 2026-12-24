# ✨ HimeSCENEtags: scene fragments forged from modular grimoires ✨
# Creates one node for each options/scene/hime_tags_<version>_<name> file:
#   hime_tags_full_pose  (or hime_tags_pose)  -> HimeSCENEpose
#   hime_tags_light_pose                      -> HimeSCENELIGHT_pose
# Each node returns one STRING output named after its file.

from ._hime_common import (
    SCENE_SETS,
    set_category,
    set_tag,
    collect_group_tags,
    grimoire_input_types,
    join_tags,
)


class HimeSCENEtags:
    TAGS_FILE = ""
    SCENE_NAME = ""
    GRIMOIRE_DATA = {}
    WIDGET_GROUPS = {}
    RETURN_TYPES = ()
    RETURN_NAMES = ()
    DESCRIPTION = (
        "✨ Scene fragments forged from modular grimoires ✨ "
        "Each dropdown adds one tag. All tags leave through one STRING output."
    )
    FUNCTION = "make_prompt"
    CATEGORY = "HimeNODES/scene"

    @classmethod
    def INPUT_TYPES(cls):
        return grimoire_input_types(cls.WIDGET_GROUPS, cls.GRIMOIRE_DATA)

    def make_prompt(self, tidy_tags="yes", **kwargs):
        parts = []
        for widgets in self.WIDGET_GROUPS.values():
            parts.extend(collect_group_tags(widgets, kwargs, self.GRIMOIRE_DATA))
        return (join_tags(parts, tidy_tags),)


NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

for set_name, scene_set in SCENE_SETS.items():
    tag = set_tag(set_name)
    prefix = f"HimeSCENE{tag}_" if tag else "HimeSCENE"
    category = set_category("HimeNODES/scene", set_name)
    for grimoire in scene_set["grimoires"]:
        scene_name = grimoire["scene_name"]
        node_name = f"{prefix}{scene_name}"
        NODE_CLASS_MAPPINGS[node_name] = type(
            node_name,
            (HimeSCENEtags,),
            {
                "TAGS_FILE": grimoire["file_name"],
                "SCENE_NAME": scene_name,
                "GRIMOIRE_DATA": grimoire["data"],
                "WIDGET_GROUPS": grimoire["widget_groups"],
                "CATEGORY": category,
                "RETURN_TYPES": ("STRING",),
                "RETURN_NAMES": (scene_name,),
            },
        )
        # Name shown in ComfyUI, with spaces: "HimeSCENE LIGHT pose".
        NODE_DISPLAY_NAME_MAPPINGS[node_name] = " ".join(part for part in ("HimeSCENE", tag, scene_name) if part)
