# ✨ HimeSLIDER: because every LoRA deserves its own dial ✨
# Creates one node for each immediate subfolder inside models/loras/slider.
# Any LoRA works, not only sliders: just put it in a subfolder there.
# Nested subfolders are ignored.

from nodes import LoraLoader
import folder_paths
import os
import re


class HimeSliderBase:
    CATEGORY = "HimeNODES/utility"
    DESCRIPTION = (
        "✨ Because every LoRA deserves its own dial ✨ "
        "Applies every LoRA found in one subfolder of models/loras/slider, "
        "each with its own on/off switch and strength slider. "
        "Works with slider LoRAs and with normal LoRAs alike."
    )
    SLIDER_BASE = "slider"

    @classmethod
    def get_subfolders(cls):
        subfolders = []
        valid_ext = (".safetensors", ".ckpt", ".pt")

        for lora_dir in folder_paths.get_folder_paths("loras"):
            base_path = os.path.join(
                lora_dir,
                cls.SLIDER_BASE
            )

            if os.path.exists(base_path):
                for folder_name in os.listdir(base_path):
                    full_path = os.path.join(
                        base_path,
                        folder_name
                    )

                    if (
                        os.path.isdir(full_path)
                        and not folder_name.startswith(".")
                    ):
                        has_lora = any(
                            filename.lower().endswith(valid_ext)
                            for filename in os.listdir(full_path)
                        )

                        if has_lora:
                            subfolders.append(folder_name)

        return sorted(set(subfolders), key=str.casefold)

    @classmethod
    def generate_node_class(cls, subfolder):

        class DynamicSliderNode(cls):

            @classmethod
            def get_loras(cls):
                valid_ext = (
                    ".safetensors",
                    ".ckpt",
                    ".pt"
                )

                # ComfyUI writes Windows paths with "\\" and Linux/Mac paths
                # with "/": compare both forms and keep ComfyUI's own name.
                known_loras = {
                    name.replace("\\", "/"): name
                    for name in folder_paths.get_filename_list("loras")
                }

                valid_loras = []

                for lora_dir in folder_paths.get_folder_paths("loras"):
                    folder_path = os.path.join(
                        lora_dir,
                        cls.SLIDER_BASE,
                        subfolder
                    )

                    if os.path.isdir(folder_path):
                        for filename in os.listdir(folder_path):
                            if not filename.lower().endswith(valid_ext):
                                continue

                            key = f"{cls.SLIDER_BASE}/{subfolder}/{filename}"
                            if key in known_loras:
                                valid_loras.append(known_loras[key])

                return sorted(set(valid_loras), key=str.casefold)

            @classmethod
            def INPUT_TYPES(cls):
                lora_files = cls.get_loras()

                required = {
                    "model": ("MODEL",),
                    "clip": ("CLIP",),
                }

                for index, lora_name in enumerate(lora_files, 1):
                    idx = f"{index:02}"

                    required.update({
                        f"strength_{idx}": (
                            "FLOAT",
                            {
                                "default": 0.0,
                                "min": -5.0,
                                "max": 5.0,
                                "step": 0.25,
                                "round": 0.25,
                                "display": "slider"
                            }
                        ),

                        f"enable_{idx}": (
                            "BOOLEAN",
                            {"default": True}
                        ),

                        f"lora_{idx}": (
                            lora_files,
                            {"default": lora_name}
                        ),
                    })

                return {
                    "required": required
                }

            RETURN_TYPES = (
                "MODEL",
                "CLIP"
            )

            FUNCTION = "apply_loras"

            def apply_loras(
                self,
                model,
                clip,
                **kwargs
            ):
                loader = LoraLoader()

                for key in sorted(kwargs):
                    if (
                        key.startswith("enable_")
                        and kwargs[key]
                    ):
                        idx = key.split("_")[1]

                        lora_name = kwargs.get(
                            f"lora_{idx}",
                            "None"
                        )

                        strength = kwargs.get(
                            f"strength_{idx}",
                            0.0
                        )

                        # A LoRA at strength 0 changes nothing: skip it to save time and memory.
                        if lora_name != "None" and strength != 0:
                            model, clip = loader.load_lora(
                                model,
                                clip,
                                lora_name,
                                strength,
                                strength
                            )

                return (
                    model,
                    clip
                )

        safe_name = re.sub(r"[^A-Za-z0-9_]+", "_", subfolder).strip("_")
        DynamicSliderNode.__name__ = f"HimeSLIDER_{safe_name}"

        return DynamicSliderNode


subfolders = HimeSliderBase.get_subfolders()

node_classes = {}
display_names = {}

for folder in subfolders:
    node_class = HimeSliderBase.generate_node_class(folder)
    node_name = node_class.__name__

    node_classes[node_name] = node_class
    display_names[node_name] = (
        f"HimeSLIDER {folder}"
    )


NODE_CLASS_MAPPINGS = node_classes

NODE_DISPLAY_NAME_MAPPINGS = display_names
