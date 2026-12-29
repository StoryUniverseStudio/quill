# Quill

An adjustable quill pen for Blender: a goose feather cut to a nib, with every barb of the feather modelled.

![A full feather, a stripped quill and a trimmed one](images/preview.jpg)

- **A real nib:** hollow, scooped, and slit up the middle
- **Real barbs:** hundreds of separate strands, with gaps where the feather has come apart
- **Ink** on the nib, as much as you like
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Quill.blend`, or append the **Quill** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a ready-made one,** append it from the Hero, Standard or Background file.
3. The ready-made ones already have materials for the shaft and feather.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Barrel, Curve | The size and bend of the shaft |
| Nib length, Nib width | How the pen is cut |
| Ink | How far up it is stained |
| Bare | How much of the shaft is stripped |
| Feather width | 0 leaves only the shaft |
| Splits | Gaps in the feather |
| Seed | A different feather for each number |
| Handling | Scratches and dirt |
| Shaft, Feather | The materials |
| Detail | Hero, Standard or Background |

## Ready-made pieces

| Piece | For |
|---|---|
| Trimmed quill 235 | An everyday pen |
| Stripped quill 215 | With all of the feather taken off |
| Full feather 300 | Hardly trimmed |

Names, sizes and origins match in every file, so you can swap one level for another.

| Level | File | Faces on Trimmed quill 235 |
|---|---|---|
| Hero | `Quill - Hero.blend` | 118,208 |
| Standard | `Quill - Standard.blend` | 6,592 |
| Background | `Quill - Background.blend` | 468 |

![The slit and the ink](images/nib.jpg)

Clerks usually stripped most of the feather from their pens, because it got in the way.

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included, and the quill uses no images. The wooden boards in the pictures are [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) with [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged), which use the textures below.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.0.0:** first version
