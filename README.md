# ✨ HimeNODES ✨

**A small grimoire of practical spells for ComfyUI promptcrafting.**

Open the book, choose your ingredients, stir the cauldron. HimeNODES builds characters and scenes from Danbooru tags, keeps your best recipes on the shelf, and gives every LoRA its own dial. The spells are plain text files, so you can rewrite any of them, or add your own.

> **Adults only (18+).** Some tag files contain explicit tags. For this reason, tags that describe minors are not included. Use HimeNODES only for adult characters.

## ✨ Choose your grimoire ✨

Three books, same magic. Take one, or take them all.

| Version | What it is like | Download |
|---|---|---|
| **Full** | The great tome. Every group, every dropdown. | [HimeNODES-full.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-full.zip) |
| **Light** | The travel edition. Fewer groups, with colour, pattern and material dropdowns for clothes. | [HimeNODES-light.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-light.zip) |
| **Super-light** | The blank notebook. Text boxes only, for models that prefer natural language. | [HimeNODES-superlight.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-superlight.zip) |
| **All** | The whole library. | [HimeNODES-all.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-all.zip) |

The utility nodes (HimePOSITIVE, HimeNEGATIVE, HimeLATENT, HimeSLIDER, HimeSTRENGTH) are in every download. Each one also includes redHime as an example character, and example workflows.

## Installation

1. Download a zip and extract it.
2. Move the `HimeNODES` folder into `ComfyUI/custom_nodes/`. The result must be `ComfyUI/custom_nodes/HimeNODES/__init__.py`.
3. Restart ComfyUI and refresh the browser page.

To add another version later, extract its zip over the same folder.

**Requirements:** no other node pack is needed. On Python 3.10 or older, also run `pip install tomli`.

**Updating:** extract the new zip over the old folder. The redHime examples are replaced. Recipes in `CHARACTERS/` and `SCENES/` are kept. Files in `options/` that have the same name are replaced, so back up any you edited.

**Removing a version:** delete its `hime_tags_<version>_...` files from `options/character/` and `options/scene/`, then restart.

## Basic use

The nodes are in the `HimeNODES` category.

1. Choose the tags in the character and scene nodes.
2. Connect them to an *assemble* node. Press SAVE to keep the recipe.
3. Use a *loader* node to open a saved recipe.
4. Use a *composer* node to choose which parts come from the loaded or the assembled recipe.
5. Connect the result to HimePOSITIVE and HimeNEGATIVE.

## Example workflows

In ComfyUI, open **Templates** and look for HimeNODES, or drag a file from `example_workflows/` onto the page.

| Workflow | Version | What it contains |
|---|---|---|
| `basic` | all | A simple Illustrious workflow with the utility nodes only |
| `illustrious_full`, `illustrious_light` | full, light | Character, scene, prompt and image |
| `krea2_light`, `krea2_superlight` | light, super-light | The same, for Krea 2 Turbo |
| `character_builder_<version>` | each | Only the character nodes, to add to your own workflow |
| `scene_builder_<version>` | each | Only the scene nodes, to add to your own workflow |

Before you press Run:

- **Model:** the loader nodes show placeholders (`YOUR_ILLUSTRIOUS_MODEL`, `YOUR_KREA2_TURBO_MODEL`...). Choose your own files.
- **Start from your own image (optional):** Load Image is already connected to HimeLATENT, but bypassed (purple). Select it and press Ctrl+B, choose your image, turn off `empty_latent_override` in HimeLATENT and lower `denoise` to about 0.6.
- **Style:** the *choose a style* node has four generic styles. Switch on the one you want, or write your own.

| | Steps | CFG | Sampler | Scheduler | Denoise |
|---|---|---|---|---|---|
| **Illustrious** | 28 | 6 | euler | karras | 1 |
| **Krea 2 Turbo** | 8 | 1 | euler | simple | 1 |

These are standard starting values. If your model's page recommends others, use those.

## Utility nodes

| Node | What it does |
|---|---|
| **HimePOSITIVE** | *The steaming cauldron of promptcrafting.* Builds a positive prompt from three blocks with switches, plus quality tags. |
| **HimePOSITIVE \<name\>** | *A cauldron that follows your own recipe order.* One node for each `options/hime_order_<name>` file. Each section can be off, positive only, or also sent to `for_negative`. |
| **HimeNEGATIVE** | *The banishing cauldron.* Three blocks with switches, quality tags, and a weighted `for_negative` input. |
| **HimeLATENT** | *Because every potion needs the right cauldron.* Makes an empty latent from `options/hime_latent_resolution`, or VAE-encodes a connected image. |
| **HimeSLIDER** | *Because every LoRA deserves its own dial.* One node for each subfolder of `models/loras/slider/`. Any LoRA works. Strength 0 is skipped. Folders inside the subfolders are ignored. |
| **HimeSTRENGTH** | *The enchanted scale of weighted whispers.* Ten text blocks, each with a strength. 1.00 adds plain text, 0 leaves the block out. `combine_same_strength` merges equal blocks: `(a, b:1.20)`. |

## Character and scene nodes

| Node | What it does |
|---|---|
| **HimeCHARACTER \<name\>**, **HimeSCENE \<name\>** | *Alchemical ingredients for promptcrafting.* One node for each grimoire file. Character nodes have one output per group, scene nodes have one output in total. |
| **assemble** | *The recipe workshop.* Joins the connected groups into one recipe. The SAVE button writes it to `CHARACTERS/` or `SCENES/`. |
| **loader** | *The index of recipes.* Loads a saved recipe. Subfolders work too. |
| **composer** | *The melting pot that brings a character to life.* Takes each section from the loaded or the assembled recipe. |

- Saving never overwrites a recipe. A repeated name gets `_(1)`, `_(2)` and so on.
- To add a preview image to a character, put a PNG, JPG, JPEG or WEBP next to its recipe, with the same file name.
- The CLOTHING and FRAME buttons of the character composer come from the grimoire files.
- `UNSORTED_PROMPT` recovers recipe text that belongs to no current group.
- RESET TAGS never changes `tidy_tags` on the tag nodes.
- Light and super-light recipes are interchangeable, and both composers can read recipes made with the full nodes.
- In the light clothing nodes, each colour, pattern or material makes its own tag: shirt + red + plaid gives `red_shirt, plaid_shirt`. Not every tag made this way is an official Danbooru tag.

## Custom tag files (grimoires)

Every `.txt` or `.toml` file in `options/` uses TOML syntax (plain text with `name = "value"` lines). Restart ComfyUI after any change to these files, or to the folders and LoRAs in `models/loras/slider/`. Saved recipes don't need a restart.

### File names

`hime_tags_<version>_<node name>.txt`, in `options/character/` or `options/scene/`.

| File in `options/character/` | Node |
|---|---|
| `hime_tags_full_body.txt` | HimeCHARACTER body |
| `hime_tags_light_body.txt` | HimeCHARACTER LIGHT body |
| `hime_tags_superlight_body.txt` | HimeCHARACTER SUPERLIGHT body |
| `hime_tags_mine_body.txt` | HimeCHARACTER MINE body |

The version is the word before the next `_`. You can invent new ones: each version gets its own assemble and composer nodes. A file without a version (`hime_tags_body.txt`) counts as full.

### Tags

```toml
file_priority = 1

["GENERAL"]
type = "group"

[weather]
sunny = "sunny"
rainy = "rain"

[notes]
type = "multiline"
```

- `type = "group"` starts a group. A table without a type is a dropdown. `multiline` is a text box.
- `"====TITLE====" = ""` adds a title inside a dropdown. It produces no tag.

### Composer rules (inside a group)

```toml
frame = ["PORTRAIT", "UPPER BODY", "FULL BODY"]
clothing = ["DRESSED", "UNDERWEAR", "NAKED"]
includes = ["HAIR COLOR", "HAIR STYLE"]
```

`frame` and `clothing` create the composer buttons (character nodes only). `includes` lists the full-version groups that this group can read.

### Palettes

```toml
[_colors]
type = "palette"
red = "red"
blue = "blue"

[shirt]
type = "combine"
palettes = ["_colors"]
shirt = "shirt"
blouse = "blouse"
```

A `palette` is a shared word list and creates no dropdown of its own. A `combine` table creates its dropdown, plus one for each palette. Each chosen palette word is joined to the item with `_` and becomes a separate tag.

### Prompt order

`options/hime_order_<name>.txt` creates one HimePOSITIVE node:

```toml
label = "MY ORDER"
order = ["character", "pose", "ambient"]
```

## Troubleshooting

| Problem | What to do |
|---|---|
| A node is missing | Read the ComfyUI console. Skipped files are listed there, with the reason. |
| A new tag does not appear | Restart ComfyUI and refresh the browser page. |
| HimeSLIDER does not appear | Put at least one LoRA in a subfolder of `models/loras/slider/`, then restart. |
| SAVE says there is nothing to save | Run the workflow once, then press SAVE again. |

## License

MIT License with Commons Clause and additional conditions. This is a summary. The full text in [LICENSE.txt](LICENSE.txt) is what applies.

- You can use, modify and share HimeNODES free of charge.
- You can sell the images, videos and prompts you make with it.
- You cannot sell HimeNODES or a modified version, or include it in a paid product.
- Modified versions must keep all the notices, say that they are unofficial, and list the significant changes.

## Credits

The prompt cleanup and the previews use code adapted from [ComfyUI-Custom-Scripts](https://github.com/pythongosssss/ComfyUI-Custom-Scripts) by pythongosssss, under the MIT License. You don't need to install it. See [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt).
