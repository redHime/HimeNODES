# ✨ HimeSCENEloader: summon saved scene recipes from SCENES/ ✨

from ._hime_common import file_signature, list_recipe_files, resolve_recipe_path
from ._hime_paths import SCENES_DIR

NONE_OPTION = "None"


class HimeSCENEloader:
    @classmethod
    def INPUT_TYPES(cls):
        scene_files = list_recipe_files(SCENES_DIR, "HimeSCENEloader")
        return {
            "required": {
                "file_name": (
                    scene_files or [NONE_OPTION],
                    {"default": scene_files[0] if scene_files else NONE_OPTION},
                )
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("loaded_scene",)
    FUNCTION = "load_scene"
    CATEGORY = "HimeNODES/scene"
    DESCRIPTION = (
        "✨ Summon saved scene recipes from SCENES/ ✨ "
        "Loads a UTF-8 recipe from SCENES/ or its subfolders."
    )

    @classmethod
    def VALIDATE_INPUTS(cls, file_name):
        if file_name == NONE_OPTION or resolve_recipe_path(SCENES_DIR, file_name):
            return True
        return f"Scene recipe not found or invalid: {file_name}"

    @classmethod
    def IS_CHANGED(cls, file_name):
        if file_name == NONE_OPTION:
            return NONE_OPTION
        scene_path = resolve_recipe_path(SCENES_DIR, file_name)
        try:
            return file_signature([scene_path], SCENES_DIR)
        except (OSError, AttributeError):
            return float("nan")

    def load_scene(self, file_name):
        if file_name == NONE_OPTION:
            return ("",)

        scene_path = resolve_recipe_path(SCENES_DIR, file_name)
        if scene_path is None:
            raise FileNotFoundError(f"Scene recipe not found: {file_name}")

        return (scene_path.read_text(encoding="utf-8-sig").strip(),)


NODE_CLASS_MAPPINGS = {"HimeSCENEloader": HimeSCENEloader}
NODE_DISPLAY_NAME_MAPPINGS = {"HimeSCENEloader": "HimeSCENE loader"}
