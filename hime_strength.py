# ✨ HimeSTRENGTH: the enchanted scale of weighted whispers ✨
# Builds a prompt from ten optional weighted sections.
# Strength 1.00 adds the plain text; strength 0 leaves the section out.
# combine_same_strength merges sections with the same strength: (a, b:1.20).

from ._hime_common import lines_to_tags, tidy_prompt

NUM_SLOTS = 10


def format_weighted(text, strength):
    if strength == 1.0:
        return text
    return f"({text}:{strength:.2f})"


class HimeSTRENGTH:
    @classmethod
    def INPUT_TYPES(cls):
        required = {
            "tidy_tags": (["yes", "no"], {"default": "yes"}),
            "combine_same_strength": ("BOOLEAN", {
                "default": False,
                "tooltip": "Merge sections with the same strength: (a:1.20), (b:1.20) becomes (a, b:1.20).",
            }),
        }

        optional = {}
        for i in range(1, NUM_SLOTS + 1):
            optional[f"text_{i}"] = ("STRING", {"multiline": True})
            optional[f"enable_{i}"] = ("BOOLEAN", {"default": False})
            optional[f"strength_{i}"] = ("FLOAT", {
                "default": 1.0, "min": 0.0, "max": 3.0, "step": 0.05,
                "round": 0.05, "display": "slider",
            })

        # Workflows saved before the two switches existed are realigned by
        # web/js/hime_strength.js.
        return {"required": required, "optional": optional}

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("full_prompt",)
    FUNCTION = "compose"
    OUTPUT_NODE = True
    CATEGORY = "HimeNODES/utility"
    DESCRIPTION = (
        "✨ The enchanted scale of weighted whispers ✨ "
        "Builds a prompt from ten sections, each with its own switch and strength."
    )

    def compose(self, tidy_tags="yes", combine_same_strength=False, **kwargs):
        is_tidy = tidy_tags == "yes"

        # Collect active sections as (text, strength).
        sections = []
        for i in range(1, NUM_SLOTS + 1):
            text = kwargs.get(f"text_{i}") or ""
            strength = round(float(kwargs.get(f"strength_{i}", 1.0)), 2)
            text = lines_to_tags(text) if is_tidy else text.strip(", \n\t")

            if kwargs.get(f"enable_{i}", False) and text and strength > 0:
                sections.append((text, strength))

        if combine_same_strength:
            # Group by strength, keeping the order of first appearance.
            groups = {}
            for text, strength in sections:
                groups.setdefault(strength, []).append(text)
            sections = [(", ".join(texts), strength) for strength, texts in groups.items()]

        prompt = ", ".join(format_weighted(text, strength) for text, strength in sections)
        if is_tidy:
            prompt = tidy_prompt(prompt)

        return {"ui": {"text": [prompt]}, "result": (prompt,)}


NODE_CLASS_MAPPINGS = {"HimeSTRENGTH": HimeSTRENGTH}
NODE_DISPLAY_NAME_MAPPINGS = {"HimeSTRENGTH": "HimeSTRENGTH"}
