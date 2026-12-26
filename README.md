# ✨ HimeNODES ✨

**A small grimoire of practical spells for ComfyUI promptcrafting.**

Open the book, choose your ingredients, stir the cauldron. HimeNODES builds characters and scenes from Danbooru tags, keeps your best recipes on the shelf, and gives every LoRA its own dial. The spells are plain text files, so you can rewrite any of them, or add your own.

**Already know how it works?** [Go straight to the downloads](#which-version-to-choose).

> **Adults only (18+).** Some tag files contain explicit tags. For this reason, tags that describe minors are not included. Use HimeNODES only for adult characters.

## What it is

HimeNODES is a pack of nodes for ComfyUI that helps you write, combine and manage prompts. It has two families of nodes, and you can use either one without the other.

### HimeCHARACTER and HimeSCENE: build the prompt

Create, save and reload your characters and scenes (pose, camera, background, lighting...). You choose from lists of official Danbooru tags, or write in simple text boxes. You can change and expand everything with [HimeGRIMOIRE](#the-himegrimoire-system), without writing code.

**A small example:** choose the tags → assemble them, and save them if you like → get the prompt.

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/example_character.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/example_character.png" width="800" alt="Three connected nodes: the tags chosen in the subject node become a recipe in the assemble node, and a prompt in the composer node"></a>

The result is `1girl, tall, red_hair, long_hair, hime_cut`. Next time, load the saved character instead of choosing the tags again.

### HimeUTILITY: control the prompt

A set of small nodes to set the strength of each part of the prompt, manage your LoRAs, and combine the parts. You can turn any part off and on again without deleting and rewriting it.

**A small example:** HimeSTRENGTH gives each text its own strength, and HimePOSITIVE joins the parts.

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/example_utility.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/example_utility.png" width="620" alt="HimeSTRENGTH connected to HimePOSITIVE, which shows the finished prompt"></a>

`3d render` and `holding_book, library` are still written there, but switched off, so they are not in the prompt. Switch them on when you want them back.

---

# 🔮 EXPLANATION OF NODES 🔮

## HimeCHARACTER and HimeSCENE nodes

Both families work in the same way, in four steps. HimeCHARACTER describes who is in the picture. HimeSCENE describes everything around them.

| Step | Node | What it does |
|---|---|---|
| 1 | **Tag nodes** | *Alchemical ingredients for promptcrafting.* You choose the tags. |
| 2 | **assemble** | *The recipe workshop.* Joins the tags into one recipe and saves it. |
| 3 | **loader** | *The index of recipes.* Opens a recipe you saved before. |
| 4 | **composer** | *The melting pot that brings a character to life.* Chooses which parts to use, and gives you the prompt. |

You don't need all four every time. To reuse a saved character, a loader and a composer are enough.

### 1. Tag nodes: choose the tags

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png" width="250" alt="HimeCHARACTER LIGHT top node"></a></td><td valign="top">

There is one node for each topic: hair, face, body and clothes for the character; pose, camera, style, background and lighting for the scene. The names change a little in each [version](#which-version-to-choose).

- **Dropdowns** contain the tags. Leave `none` where you don't need one.
- **Text boxes** (`notes`) are for anything that is not in the lists.
- **RESET TAGS** empties the node.

**Goes out:** the tags, ready for *assemble*. Character nodes have one output for each group (such as SUBJECT and HAIR), scene nodes have one in total.

**Example:** in this node, `shirt` + `red` and `jacket` + `black` give `red_shirt, black_jacket`.

</td></tr>
</table>

### 2. assemble: make and save a recipe

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_assemble.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_assemble.png" width="250" alt="HimeCHARACTER assemble node"></a></td><td valign="top">

Joins the tags from the nodes you connect into one *recipe*: a text divided into sections, such as `[HAIR]`. Connect only the groups you use.

**To save it:** write a name, press **Run** once, then press **SAVE NEW CHARACTER** (or **SAVE NEW SCENE**). The recipe becomes a text file in `CHARACTERS/` or `SCENES/`. Saving never overwrites: a repeated name gets `_(1)`, `_(2)` and so on.

**Goes in:** the outputs of the tag nodes. **Goes out:** the recipe, for the *composer*.

**Example of a scene recipe:**

```
[POSE]
looking_at_viewer, sitting

[BACKGROUND]
outdoors, starry_sky, night

[LIGHTING]
moonlight, lantern
```

</td></tr>
</table>

### 3. loader: open a saved recipe

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_loader.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_loader.png" width="250" alt="HimeCHARACTER loader node with the picture and the full text of the example character"></a></td><td valign="top">

Choose a recipe from the list, and it's ready to use. Subfolders work too, so you can sort your recipes.

The character loader can also show a picture. Put a PNG, JPG, JPEG or WEBP next to the recipe, with the same file name, and connect `character_preview` to a Preview Image node.

To read the full recipe, connect `loaded_character` (or `loaded_scene`) to **Preview as Text**, a node already included in ComfyUI. The text appears when you press Run. The example workflows are already connected this way.

**Goes out:** the recipe, for the *composer* and the text preview, and the picture (characters only).

**Try it:** every download includes the example character redHime.

</td></tr>
</table>

### 4. composer: choose the parts and get the prompt

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_composer.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_composer.png" width="250" alt="HimeCHARACTER composer node"></a></td><td valign="top">

For each section, choose where it comes from: `loaded` (the saved recipe), `assembled` (the one you are making now), or `none`. This lets you mix them.

**Example:** keep the face and hair of a saved character (`loaded`), and give them new clothes (`assembled`).

The character composer also has quick buttons:

- **SOURCE** sets all the sections to loaded or assembled.
- **FRAME** keeps only what fits the shot. With `PORTRAIT`, redHime keeps hair, make-up and jacket, but the skirt, stockings and boots leave the prompt.
- **CLOTHING** chooses between dressed, underwear and naked.

`UNSORTED_PROMPT` recovers text from old recipes that belongs to no current section.

**Goes in:** the recipes from *loader* and *assemble*. **Goes out:** the finished text. The character composer has one output. The scene composer has one for each section, so you can connect them to the fields of HimePOSITIVE.

</td></tr>
</table>

## The HimeGRIMOIRE system

**Every tag node is a plain text file. Write a page, and the book grows a new spell.**

The HimeCHARACTER and HimeSCENE tag nodes are not written in code. When ComfyUI starts, HimeNODES reads the `.txt` and `.toml` files in `options/` and builds the nodes from them. Edit a file to change its node, add a file to get a new node, delete a file to remove one. No Python needed.

A *grimoire* is a text file that describes one node: its groups, its dropdowns, its text boxes, and the tags they write in the prompt. You can edit it with any text editor, such as Notepad.

### Your first grimoire

Let's make a small version of the hair node.

1. Create a text file in `options/character/` and call it `hime_tags_mine_hair.txt`.
2. Paste the text on the left, and save.
3. Restart ComfyUI and refresh the browser page. The node on the right is in `HimeNODES/character mine`.

<table>
<tr><th>The file</th><th>The node</th></tr>
<tr><td valign="top">

```toml
["HAIR"]
type = "group"

[hair_color]
black_hair = "black_hair"
blonde_hair = "blonde_hair"
red_hair = "red_hair"

[hair_length]
short_hair = "short_hair"
long_hair = "long_hair"

[hairstyles]
"====LOOSE====" = ""
bob_cut = "bob_cut"
hime_cut = "hime_cut"
"====TIED====" = ""
ponytail = "ponytail"
twintails = "twintails"

[hair_notes]
type = "multiline"
```

</td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/grimoire_example.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/grimoire_example.png" width="352" alt="The HimeCHARACTER MINE hair node made by the example file"></a></td></tr>
</table>

Each part of the file is a part of the node:

- `["HAIR"]` is the title of the group, and the name of its output.
- `[hair_color]`, `[hair_length]` and `[hairstyles]` are the dropdowns, with their choices below.
- `"====LOOSE===="` and `"====TIED===="` are titles inside the dropdown.
- `[hair_notes]` is the text box.

Choose `red_hair`, `long_hair` and `ponytail`, and the node writes `red_hair, long_hair, ponytail`.

The word `mine` in the file name keeps your node separate from the original ones. It also gives you a HimeCHARACTER MINE *assemble* and *composer*, so you can save your recipes. To add more nodes to your version, add more files, such as `hime_tags_mine_face.txt`.

HimeSCENE works the same way, in `options/scene/`. If you add a new topic there, connect its composer output to the `extra` field of HimePOSITIVE ILLUSTRIOUS, ANIMA or KREA 2, or add it to a [prompt order file](#prompt-order).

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
- To add a node to a version you already use, write `full`, `light` or `superlight` instead of `mine` in the file name.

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

### Prompt order

`options/hime_order_<name>.txt` creates one HimePOSITIVE node:

```toml
label = "MY ORDER"
order = ["character", "pose", "ambient"]
```

<details>
<summary><b>Advanced: composer rules and palettes</b></summary>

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

</details>

## HimeUTILITY nodes

They work with any prompt, also without the character and scene nodes.

### HimePOSITIVE

*The steaming cauldron of promptcrafting.*

**What it's for:** joining the parts of a prompt, and trying it with or without some of them.

You get three text blocks with a switch each, plus a block for the quality tags, which can go before, after, or on both sides. The finished prompt appears at the bottom after each run. You can see it in the [example above](#himeutility-control-the-prompt).

`tidy_tags` cleans up commas and spaces. `force_format` turns `red hair` into `red_hair`, or the opposite, for models that prefer one style.

**Goes in:** text, written or connected. **Goes out:** `complete_prompt`, for CLIP Text Encode.

### HimePOSITIVE ILLUSTRIOUS, ANIMA and KREA 2

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_positiveillustrious.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_positiveillustrious.png" width="250" alt="HimePOSITIVE ILLUSTRIOUS node"></a></td><td valign="top">

*A cauldron that follows your own recipe order.*

**What it's for:** the same job, with one field for each part of the prompt: character, pose, style, background... Connect the outputs of the composers, and the node puts the parts in the order written for that model.

Each part has three choices:

- `off`: not in the prompt
- `only positive`: in the prompt
- `also negative`: in the prompt, and also sent to HimeNEGATIVE through `for_negative`

**Example:** character `red_hair, long_hair`, pose `sitting` switched **off**, style `watercolor`, quality `masterpiece`:

`watercolor, red_hair, long_hair, masterpiece`

You can [write your own order](#prompt-order) for any other model.

</td></tr>
</table>

<details>
<summary><b>See HimeSTRENGTH, HimePOSITIVE and HimeNEGATIVE connected in an example workflow</b></summary>

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_prompt.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_prompt.png" width="700" alt="HimeSTRENGTH, HimePOSITIVE ILLUSTRIOUS and HimeNEGATIVE connected"></a>

</details>

### HimeNEGATIVE

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_negative.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_negative.png" width="250" alt="HimeNEGATIVE node"></a></td><td valign="top">

*The banishing cauldron.*

**What it's for:** the negative prompt, with three blocks to switch on and off, plus a block for the quality tags.

If you connect `for_negative` from a HimePOSITIVE node, that text is added too, with the strength you choose in `positive_strength`.

**Example:** `text, watermark` in the first block, `worst quality, blurry` as quality, and `night` coming from HimePOSITIVE:

`text, watermark, worst quality, blurry, (night:0.95)`

**Goes out:** `complete_prompt`, for the negative CLIP Text Encode.

</td></tr>
</table>

### HimeSTRENGTH

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_strength.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_strength.png" width="250" alt="HimeSTRENGTH node"></a></td><td valign="top">

*The enchanted scale of weighted whispers.*

**What it's for:** giving more or less importance to parts of the prompt with a slider, without writing brackets and numbers.

There are ten text blocks, each with a switch and a strength. At 1.00 the text stays plain. At 0 it is left out.

**Example:** `watercolor` at 1.20, `paper texture` at 1.20 and `night` at 1.00:

`(watercolor:1.20), (paper texture:1.20), night`

With `combine_same_strength` on:

`(watercolor, paper texture:1.20), night`

**Good for:** keeping your styles in one place, and switching between them.

</td></tr>
</table>

### HimeSLIDER

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_slider.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_slider.png" width="250" alt="HimeSLIDER node"></a></td><td valign="top">

*Because every LoRA deserves its own dial.*

**What it's for:** using many LoRAs in one node, each with its own slider and switch, instead of one loader for each.

Make a folder inside `models/loras/slider/`, such as `slider/style/`, put your LoRAs there and restart. You get one node for each folder. Any LoRA works, not only the "slider" type.

At 0 a LoRA is not applied. Folders inside those folders are ignored.

**Goes in and out:** MODEL and CLIP, like a normal LoRA loader. The names in the picture are examples: no LoRA is included.

</td></tr>
</table>

### HimeLATENT

<table>
<tr><td valign="top" width="270"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_latent.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_latent.png" width="250" alt="HimeLATENT node"></a></td><td valign="top">

*Because every potion needs the right cauldron.*

**What it's for:** choosing the size of the image from a list, and switching between a new image and one of yours.

- `empty_latent_override` **on**: starts from an empty image, in the size you chose.
- **off**: starts from the picture you connect (`image` and `vae` are needed).

To change the list of sizes, edit `options/hime_latent_resolution.txt`.

**Goes out:** the latent for the KSampler, plus the image, width and height.

</td></tr>
</table>

---

# 📜 DOWNLOAD AND INSTALLATION 📜

## Which version to choose

The utility nodes are the same in every version. What changes is how detailed the HimeCHARACTER and HimeSCENE nodes are.

| Version | Choose it if | Download |
|---|---|---|
| **Full** | You want every group and every dropdown. *The great tome.* | [HimeNODES-full.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-full.zip) |
| **Light** | You want dropdowns, but fewer nodes. Clothes have separate lists for colour, pattern and material. *The travel edition.* | [HimeNODES-light.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-light.zip) |
| **Super-light** | You prefer to write. Text boxes only, good for models that understand natural language. *The blank notebook.* | [HimeNODES-superlight.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-superlight.zip) |
| **All** | You want to try them all. *The whole library.* | [HimeNODES-all.zip](https://github.com/redHime/HimeNODES/raw/main/downloads/HimeNODES-all.zip) |

**Not sure? Start with Light.** You can add another version later: extract its zip over the same folder.

One node from each version, to compare:

<table>
<tr><th>Full</th><th>Light</th><th>Super-light</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_hair_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_hair_full.png" width="260" alt="HimeCHARACTER hair node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_top_light.png" width="260" alt="HimeCHARACTER LIGHT top node"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_subject_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/node_character_subject_superlight.png" width="260" alt="HimeCHARACTER SUPERLIGHT subject node"></a></td></tr>
</table>

The character nodes in each version (click a picture to enlarge it; the explicit fields are covered in the pictures):

<table>
<tr><th>Full</th><th>Light</th><th>Super-light</th></tr>
<tr><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_full.png" width="260" alt="Full character nodes"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_light.png" width="260" alt="Light character nodes"></a></td><td valign="top"><a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_character_superlight.png" width="260" alt="Super-light character nodes"></a></td></tr>
</table>

<details>
<summary><b>See the scene nodes in each version</b></summary>

**Full**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_full.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_full.png" width="800" alt="Full scene nodes"></a>

**Light**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_light.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_light.png" width="800" alt="Light scene nodes"></a>

**Super-light**

<a href="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_superlight.png"><img src="https://raw.githubusercontent.com/redHime/HimeNODES/main/screenshots/group_scene_superlight.png" width="800" alt="Super-light scene nodes"></a>

</details>

**Mixing versions:** light and super-light recipes are interchangeable, and both composers can read recipes made with the full nodes. In the light clothing nodes, each colour, pattern or material makes its own tag: shirt + red + plaid gives `red_shirt, plaid_shirt`. Not every tag made this way is an official Danbooru tag.

## Installation

1. [Download a zip](#which-version-to-choose) and extract it.
2. Move the `HimeNODES` folder into `ComfyUI/custom_nodes/`. The result must be `ComfyUI/custom_nodes/HimeNODES/__init__.py`.
3. Restart ComfyUI and refresh the browser page.

**Requirements:** no other node pack is needed. On Python 3.10 or older, also run `pip install tomli`.

**Updating:** extract the new zip over the old folder. The redHime examples are replaced. Recipes in `CHARACTERS/` and `SCENES/` are kept. Files in `options/` that have the same name are replaced, so back up any you edited.

**Removing a version:** delete its `hime_tags_<version>_...` files from `options/character/` and `options/scene/`, then restart.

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

## Troubleshooting

| Problem | What to do |
|---|---|
| A node is missing | Read the ComfyUI console. Skipped files are listed there, with the reason. |
| A new tag does not appear | Restart ComfyUI and refresh the browser page. |
| HimeSLIDER does not appear | Put at least one LoRA in a subfolder of `models/loras/slider/`, then restart. |
| SAVE says there is nothing to save | Run the workflow once, then press SAVE again. |

## Feedback, community and support

- **Found a bug, or have an idea?** [Open an issue](https://github.com/redHime/HimeNODES/issues). Feedback is very welcome.
- **[Join the HimeWORLD](https://discord.gg/CJvH7Bqyqh)** on Discord: AI generation + human creation.
- **If you like my work,** you can [treat me to a tiramisu on Ko-fi](https://ko-fi.com/redhime_ai). 🍰

## License

MIT License with Commons Clause and additional conditions. This is a summary. The full text in [LICENSE.txt](LICENSE.txt) is what applies.

- You can use, modify and share HimeNODES free of charge.
- You can sell the images, videos and prompts you make with it.
- You cannot sell HimeNODES or a modified version, or include it in a paid product.
- Modified versions must keep all the notices, say that they are unofficial, and list the significant changes.

## Credits

The prompt cleanup and the previews use code adapted from [ComfyUI-Custom-Scripts](https://github.com/pythongosssss/ComfyUI-Custom-Scripts) by pythongosssss, under the MIT License. You don't need to install it. See [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt).
