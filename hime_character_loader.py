# ✨ HimeCHARACTERloader: the index of character recipes ✨
# Loads recipes recursively from CHARACTERS/ with an optional matching preview image.

from PIL import Image, ImageOps
import numpy as np
import torch

from ._hime_common import file_signature, list_recipe_files, resolve_recipe_path
from ._hime_paths import CHARACTERS_DIR


NONE_OPTION = "None"
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")


def find_preview_image(text_path):
    """An image beside the recipe with the same name (PNG first, then JPG, ...)."""
    if text_path is None:
        return None

    try:
        candidates = [
            candidate
            for candidate in text_path.parent.iterdir()
            if candidate.is_file()
            and candidate.stem.casefold() == text_path.stem.casefold()
            and candidate.suffix.casefold() in IMAGE_EXTENSIONS
        ]
    except OSError:
        return None

    candidates.sort(
        key=lambda path: (IMAGE_EXTENSIONS.index(path.suffix.casefold()), path.name.casefold())
    )

    root = CHARACTERS_DIR.resolve()
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
            resolved.relative_to(root)
            return resolved
        except (OSError, ValueError):
            continue

    return None


def empty_image_tensor():
    return torch.zeros((1, 1, 1, 3), dtype=torch.float32)


class HimeCHARACTERloader:
    @classmethod
    def INPUT_TYPES(cls):
        file_names = list_recipe_files(CHARACTERS_DIR, "HimeCHARACTERloader")
        return {
            "required": {
                "file_name": (
                    file_names or [NONE_OPTION],
                    {"tooltip": "Character recipe loaded recursively from CHARACTERS/."},
                )
            }
        }

    RETURN_TYPES = ("STRING", "IMAGE")
    RETURN_NAMES = ("loaded_character", "character_preview")
    FUNCTION = "load_character"
    CATEGORY = "HimeNODES/character"
    DESCRIPTION = (
        "✨ The index of character recipes ✨ "
        "Loads a UTF-8 recipe from CHARACTERS/ or its subfolders, "
        "with its preview image if one has the same name."
    )

    @classmethod
    def VALIDATE_INPUTS(cls, file_name):
        if file_name == NONE_OPTION or resolve_recipe_path(CHARACTERS_DIR, file_name):
            return True
        return f"Character recipe not found or invalid: {file_name}"

    @classmethod
    def IS_CHANGED(cls, file_name):
        text_path = resolve_recipe_path(CHARACTERS_DIR, file_name)
        if text_path is None:
            return NONE_OPTION

        paths = [text_path]
        image_path = find_preview_image(text_path)
        if image_path is not None:
            paths.append(image_path)

        try:
            return file_signature(paths, CHARACTERS_DIR)
        except OSError:
            return float("nan")

    def load_character(self, file_name):
        prompt = ""
        image_tensor = empty_image_tensor()

        text_path = resolve_recipe_path(CHARACTERS_DIR, file_name)
        if text_path is None:
            return (prompt, image_tensor)

        try:
            prompt = text_path.read_text(encoding="utf-8-sig").strip()
        except (OSError, UnicodeError) as error:
            print(f"[HimeCHARACTERloader] Cannot read '{text_path}': {error}")

        image_path = find_preview_image(text_path)
        if image_path is not None:
            try:
                with Image.open(image_path) as source_image:
                    image = ImageOps.exif_transpose(source_image).convert("RGB")
                    image_array = np.array(image, dtype=np.float32) / 255.0
                    image_tensor = torch.from_numpy(image_array)[None, ...]
            except (OSError, ValueError) as error:
                print(f"[HimeCHARACTERloader] Cannot read preview '{image_path}': {error}")

        return (prompt, image_tensor)


NODE_CLASS_MAPPINGS = {"HimeCHARACTERloader": HimeCHARACTERloader}
NODE_DISPLAY_NAME_MAPPINGS = {"HimeCHARACTERloader": "HimeCHARACTER loader"}
