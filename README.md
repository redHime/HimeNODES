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

The character nodes in each version (click a picture to enlarge it; the explicit fields are covered in the pictures):

<table>
<tr><th>Full</th><th>Light</th><th>Super-light</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_full.png" width="270" alt="Full character nodes"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_light.png" width="270" alt="Light character nodes"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_superlight.png" width="270" alt="Super-light character nodes"></a></td></tr>
</table>

## ✨ HimeGRIMOIRE: write your own nodes ✨

**Every tag node is a plain text file. Write a page, and the book grows a new spell.**

The character and scene nodes are not written in code. HimeNODES reads the `.txt` and `.toml` files in `options/` and builds the nodes from them when ComfyUI starts. Edit a file to change its node, add a file to get a new node, delete a file to remove one. No Python needed. [See how it works](#the-himegrimoire-system).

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

The prompt part of an example workflow, with HimeSTRENGTH, HimePOSITIVE and HimeNEGATIVE connected:

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_prompt.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_prompt.png" width="600" alt="HimeSTRENGTH, HimePOSITIVE and HimeNEGATIVE connected"></a>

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

<table>
<tr><th>HimePOSITIVE ILLUSTRIOUS</th><th>HimeNEGATIVE</th><th>HimeSTRENGTH</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_positiveillustrious.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_positiveillustrious.png" width="270" alt="HimePOSITIVE ILLUSTRIOUS node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_negative.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_negative.png" width="270" alt="HimeNEGATIVE node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_strength.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_strength.png" width="270" alt="HimeSTRENGTH node"></a></td></tr>
</table>

<table>
<tr><th>HimeLATENT</th><th>HimeSLIDER</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_latent.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_latent.png" width="400" alt="HimeLATENT node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_slider.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_slider.png" width="400" alt="HimeSLIDER node"></a></td></tr>
</table>

The LoRA names in the HimeSLIDER picture are examples. No LoRA is included.

## Character and scene nodes

| Node | What it does |
|---|---|
| **HimeCHARACTER \<name\>**, **HimeSCENE \<name\>** | *Alchemical ingredients for promptcrafting.* One node for each grimoire file. Character nodes have one output per group, scene nodes have one output in total. |
| **assemble** | *The recipe workshop.* Joins the connected groups into one recipe. The SAVE button writes it to `CHARACTERS/` or `SCENES/`. |
| **loader** | *The index of recipes.* Loads a saved recipe. Subfolders work too. |
| **composer** | *The melting pot that brings a character to life.* Takes each section from the loaded or the assembled recipe. |

One tag node from each version:

<table>
<tr><th>Full: hair</th><th>Light: top</th><th>Super-light: subject</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_hair_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_hair_full.png" width="270" alt="HimeCHARACTER hair node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png" width="270" alt="HimeCHARACTER LIGHT top node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_subject_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_subject_superlight.png" width="270" alt="HimeCHARACTER SUPERLIGHT subject node"></a></td></tr>
</table>

The nodes that build and combine the recipes:

<table>
<tr><th>Character assemble</th><th>Character composer</th><th>Scene composer</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_assemble.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_assemble.png" width="270" alt="HimeCHARACTER assemble node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_composer.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_composer.png" width="270" alt="HimeCHARACTER composer node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_scene_composer.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_scene_composer.png" width="270" alt="HimeSCENE composer node"></a></td></tr>
</table>

The scene nodes in each version:

**Full**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_full.png" alt="Full scene nodes"></a>

**Light**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_light.png" alt="Light scene nodes"></a>

**Super-light**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_superlight.png" alt="Super-light scene nodes"></a>

**Good to know**

- Saving never overwrites a recipe. A repeated name gets `_(1)`, `_(2)` and so on.
- To add a preview image to a character, put a PNG, JPG, JPEG or WEBP next to its recipe, with the same file name.
- The CLOTHING and FRAME buttons of the character composer come from the grimoire files.
- `UNSORTED_PROMPT` recovers recipe text that belongs to no current group.
- RESET TAGS never changes `tidy_tags` on the tag nodes.
- Light and super-light recipes are interchangeable, and both composers can read recipes made with the full nodes.
- In the light clothing nodes, each colour, pattern or material makes its own tag: shirt + red + plaid gives `red_shirt, plaid_shirt`. Not every tag made this way is an official Danbooru tag.

## The HimeGRIMOIRE system

A *grimoire* is a text file that describes one node: its groups, its dropdowns, its text boxes, and the tags they write in the prompt. You can edit it with any text editor, such as Notepad.

### Your first grimoire

1. Create a text file in `options/scene/` and call it `hime_tags_full_magic.txt`.
2. Paste the text on the left, and save.
3. Restart ComfyUI and refresh the browser page. The node on the right is in `HimeNODES/scene`.

<table>
<tr><th>The file</th><th>The node</th></tr>
<tr><td valign="top">

```toml
["MAGIC"]
type = "group"

[spell]
fireball = "fire, casting_spell"
lightning = "lightning, electricity"
magic_circle = "magic_circle, glowing"

[magic_tool]
wand = "holding_wand"
staff = "holding_staff"
old_book = "holding_book, open_book"

[familiar]
"====CATS====" = ""
black_cat = "black_cat"
white_cat = "white_cat"
"====BIRDS====" = ""
owl = "owl"
crow = "crow"

[magic_notes]
type = "multiline"
```

</td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/grimoire_example.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/grimoire_example.png" width="352" alt="The HimeSCENE magic node made by the example file"></a></td></tr>
</table>

Choose `fireball`, `old_book` and `owl`, and the node writes `fire, casting_spell, holding_book, open_book, owl`.

The scene *assemble* and *composer* nodes get a `magic` section automatically, so your new tags are saved in recipes like all the others. Connect the composer's `magic` output to the `extra` field of HimePOSITIVE ILLUSTRIOUS, ANIMA or KREA 2, or add `magic` to a [prompt order file](#prompt-order).

### Edit, add, delete

| You want to | What to do |
|---|---|
| Add a tag | Write a new line in a dropdown: `name_in_the_list = "tag_one, tag_two"` |
| Rename a choice or change its tags | Edit that line. The left side is what you see, the right side is what goes in the prompt. |
| Add a dropdown | Write a new `[name]` line, with its choices below it. |
| Add a text box | Write a new `[name]` line, with `type = "multiline"` below it. |
| Make a new node | Add a new file. |
| Remove a tag, a dropdown or a node | Delete the line, the `[name]` part or the file. |

Restart ComfyUI after any change to these files, or to the folders and LoRAs in `models/loras/slider/`. Saved recipes don't need a restart.

Good to know:

- `.txt` and `.toml` files work the same way. Both use TOML, a simple format made of `[titles]` and `name = "value"` lines.
- If a name has spaces or symbols, put it in quotes: `"old book" = "holding_book"`.
- Each `[name]` can appear only once in a file.
- If a file has a mistake, only that file is skipped, and the ComfyUI console says why.
- If you rename or delete a choice, a dropdown or a node, check the workflows that already use it.
- Keep a copy of the files you edit: an update replaces the ones that have the same name, and brings back the ones you deleted. Files you added stay.
- If you use only Light or Super-light, write `light` or `superlight` instead of `full` in the file name.

### File names

`hime_tags_<version>_<node name>.txt`, in `options/character/` or `options/scene/`.

| File in `options/character/` | Node |
|---|---|
| `hime_tags_full_body.txt` | HimeCHARACTER body |
| `hime_tags_light_body.txt` | HimeCHARACTER LIGHT body |
| `hime_tags_superlight_body.txt` | HimeCHARACTER SUPERLIGHT body |
| `hime_tags_mine_body.txt` | HimeCHARACTER MINE body |

The version is the word before the next `_`. You can invent new ones: each version gets its own assemble and composer nodes. A file without a version (`hime_tags_body.txt`) counts as full.

### Parts of a file

| Part | What it makes |
|---|---|
| `file_priority = 1` | Optional, on the first line. Lower numbers come first in the assemble and composer nodes. |
| `["NAME"]` with `type = "group"` | A group title. Every file needs at least one, before its dropdowns. In character nodes, each group has its own output. |
| `[name]` without a type | A dropdown. |
| `[name]` with `type = "multiline"` | A text box for free text. |
| `"====TITLE====" = ""` | A title inside a dropdown. It writes no tag. |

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
