# Glass

Two rows of glass objects on a striped backdrop. The back row shows the three transmission models, the front row shows absorption. Read the stripes through each object: they tell whether it refracts the light that crosses it.

{{ example_08_glass_screenshot }}

## What it shows

Nyx picks how a transmissive material transmits light from its thickness and its sidedness, see {ref}`Transmission models <transmission-models>`. The back row, from left to right, then the front row:

| Object | How it is declared | Model | What to look for |
|---|---|---|---|
| 1 | `Glass` on a `Sphere` | Closed volume | The stripes are flipped and bent: light is refracted when it enters the ball and when it leaves it. |
| 2 | `Glass(double_sided=True)` on the same `Sphere` | Thin wall | The stripes stay in place: the sphere is a bubble. |
| 3 | `Glass(double_sided=True)` on a quad | Thin wall | The stripes stay in place: the pane only tints them. |
| 4 | The same quad with the material of its glTF file | Thick wall | The stripes are shifted sideways: the pane refracts as a slab of the thickness the file gives. |
| Front row | A glTF block with an absorbing material, at three depths | Closed volume | The deeper the block, the darker and the more saturated the glass. |

A few things worth noting:

- **`double_sided` decides between a ball and a bubble.** A `Glass` surface on a closed mesh is a solid piece of glass. The same surface with `double_sided=True` is a shell with no inside.
- **Use `double_sided=True` on open meshes.** A window modelled as one layer of triangles has no exit face. Left single sided, it is treated as a closed volume and the exit trace finds nothing.
- **The thick wall only comes from a glTF file.** No Genesis surface sets a thickness on an open mesh. `glass_quad.gltf` carries it in `KHR_materials_volume` (`thicknessFactor`) with `doubleSided`, and the entity takes no `surface=`, so the material of the file is kept.
- **A `Glass` surface replaces the model of the file.** Objects 3 and 4 load the same file. The `Glass` surface on object 3 turns its thick wall into a thin one.
- **Absorption only comes from a glTF file too.** The colour of a Genesis `Glass` is a tint at the interface: a thick piece is not darker than a thin one. `glass_block.gltf` sets `attenuationColor` and `attenuationDistance`, and the three blocks differ only by their scale.
- **The two rows do not overlap in the image.** This is on purpose, because of the next point.
- **One layer of glass per pixel.** `Forward` and `FastPathTracer` shade the closest transparent or transmissive surface of each pixel: a glass object behind another one is not seen through it. `RefPathTracer` has no such limit. See {doc}`../advanced/render_modes`.

## Source

```{literalinclude} ../../../../examples/08_glass.py
:language: python
:linenos:
```

Run it:

```bash
uv run python examples/08_glass.py
```

The PNG is written to `examples/out/08_glass.png`. The Sphinx build copies it to `_static/generated/examples/08_glass.png` and embeds it at the top of this page.

## See also

- {doc}`../advanced/materials` — Opacity modes, transmission, and glass on a glTF mesh.
- {doc}`../advanced/gltf_import` — What is read from a glTF material.
- {doc}`../advanced/render_modes` — How each render mode handles transparency.
- {doc}`materials` — The common `gs.surfaces` variants side by side.
