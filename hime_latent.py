# ✨ HimeLATENT: because every potion needs the right cauldron ✨
# Creates an empty latent from options/hime_latent_resolution or VAE-encodes an image.

import os
import torch
import comfy.model_management

from ._hime_common import load_toml
from ._hime_paths import OPTIONS_DIR


CONFIG_PATHS = (
    OPTIONS_DIR / "hime_latent_resolution.toml",
    OPTIONS_DIR / "hime_latent_resolution.txt",
)

NO_PRESET_LABEL = ("# No presets: set empty width/height overrides")


class HimeLATENT:
    def __init__(self):
        self.device = comfy.model_management.intermediate_device()
        self.options_map = {}

        # TOML has priority over TXT.
        self.config_path = next(
            (
                path
                for path in CONFIG_PATHS
                if os.path.isfile(path)
            ),
            None
        )

        if self.config_path is not None:
            try:
                resolutions = load_toml(self.config_path).get("resolutions", {})

                if not isinstance(resolutions, dict):
                    raise ValueError("'resolutions' must be a TOML table.")

                self.options_map = resolutions

            except Exception as error:
                print(f"[HimeLATENT] Cannot read '{self.config_path}': {error}")
                self.options_map = {}

        self.res_map = {}

        for label, value in self.options_map.items():
            try:
                resolution = value.split()[0]
                width, height = map(
                    int,
                    resolution.lower().split("x")
                )
                self.res_map[label] = (width, height)

            except (
                ValueError,
                IndexError,
                AttributeError
            ):
                continue

        if self.res_map:
            self.labels = list(self.options_map.keys())
        else:
            self.labels = [NO_PRESET_LABEL]

    @classmethod
    def INPUT_TYPES(cls):
        inst = cls()

        default_empty_latent = next(
            iter(inst.res_map),
            NO_PRESET_LABEL
        )

        return {
            "required": {
                "empty_latent_override": ("BOOLEAN",{"default": True,"tooltip": ("On: empty latent. Off: VAE encode.")}),
                "empty_latent": (inst.labels,{"default": default_empty_latent,"tooltip": ("Resolution preset. If unavailable, set both overrides.")}),
                "batch_size": ("INT",{"default": 1,"min": 1,"max": 4096}),
                "empty_width_override": ("INT",{"default": 0,"min": 0,"step": 8,"tooltip": ("Keep 0 to use preset")}),
                "empty_height_override": ("INT",{"default": 0,"min": 0,"step": 8,"tooltip": ("Keep 0 to use preset")})
            },

            "optional": {
                "image": ("IMAGE",),
                "vae": ("VAE",),
            }
        }

    RETURN_TYPES = ("LATENT","IMAGE","INT","INT")
    RETURN_NAMES = ("latent","image","width","height")
    FUNCTION = "execute"
    CATEGORY = "HimeNODES/utility"
    DESCRIPTION = (
        "✨ Because every potion needs the right cauldron ✨ "
        "Creates an empty latent from a resolution preset, or VAE-encodes an image."
    )

    def execute(
        self,
        empty_latent_override,
        empty_latent,
        batch_size,
        empty_width_override=0,
        empty_height_override=0,
        image=None,
        vae=None
    ):

        if empty_latent_override:
            preset_is_valid = empty_latent in self.res_map

            if preset_is_valid:
                base_w, base_h = self.res_map[empty_latent]

                width = (
                    empty_width_override
                    if empty_width_override > 0
                    else base_w
                )

                height = (
                    empty_height_override
                    if empty_height_override > 0
                    else base_h
                )

            elif (
                empty_width_override > 0
                and empty_height_override > 0
            ):
                width = empty_width_override
                height = empty_height_override

            elif not self.res_map:
                raise ValueError(
                    "No valid resolution presets found. "
                    "Set both empty_width_override and "
                    "empty_height_override."
                )

            else:
                raise ValueError(
                    f"'{empty_latent}' is not a resolution. "
                    "Choose a WxH preset or set both overrides."
                )

            latent = torch.zeros(
                [
                    batch_size,
                    4,
                    height // 8,
                    width // 8
                ],
                device=self.device
            )

            if image is None:
                image_output = torch.zeros(
                    [
                        batch_size,
                        height,
                        width,
                        3
                    ]
                )
            else:
                image_output = image

            return (
                {"samples": latent},
                image_output,
                width,
                height
            )

        missing = []

        if image is None:
            missing.append("image")

        if vae is None:
            missing.append("vae")

        if missing:
            raise ValueError(
                f"VAE Encode requires: {', '.join(missing)}. "
                "Enable empty_latent_override for an empty latent."
            )

        latent_encoded = vae.encode(
            image[:, :, :, :3]
        )

        height = image.shape[1]
        width = image.shape[2]

        if (
            empty_width_override > 0
            or empty_height_override > 0
        ):
            print(
                "[HimeLATENT] Overrides ignored in VAE mode. "
                f"Using {width}x{height}."
            )

        if batch_size > 1:
            print(
                "[HimeLATENT] Batch size ignored in VAE mode."
            )

        return (
            {"samples": latent_encoded},
            image,
            width,
            height
        )


NODE_CLASS_MAPPINGS = {
    "HimeLATENT": HimeLATENT
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "HimeLATENT": "HimeLATENT"
}
