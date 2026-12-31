# Quill: notes for AI agents

An adjustable quill pen for Blender: a goose feather cut to a nib, with every barb of the feather modelled. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Quill.blend` | The adjustable model. The node group is called `Quill` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Quill.blend", link=False) as (src, dst):
    dst.node_groups = ["Quill"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Quill", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.22, "Ink": 0.4, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** the tip of the nib, in the middle of the shaft. The quill lies along +X and curves up towards +Z.
- **To lay it on a table,** raise it by half of `Barrel`.
- **The top of the nib,** with the slit, faces +Z.
- **The shaft and each barb** are separate closed pieces in one mesh.
- **Attributes:** `soot` (ink), `cavity`, `grime` and `tone`, on points, 0 to 1.
- **Materials:** two slots, `Shaft` and `Feather`. They are filled with `Quill shaft` and `Feather`, which are made in `make.py` and use no images.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `quill/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
