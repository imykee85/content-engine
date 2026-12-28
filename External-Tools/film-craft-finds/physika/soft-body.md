# Soft Body in Blender

*Soft bodies are new: how firm one is at a given setting can still change a little with a later version.*

Physika computes Blender's own Soft Body modifier. You press another button, and the frames go into the modifier's own cache, so scrubbing,
saving, Disk Cache, Delete Bake, undo and rendering work as with Blender's bake. They are kept from
going through bodies, themselves, cloth and each other; [where that can fail](limits.md#soft-bodies).

* **What has an inside is a solid:** jelly, rubber, foam, flesh. It is filled and keeps its volume. The mesh needn't be closed: a monkey
  with open eyes, text without a back, a face too many inside or points that lie on top of each other make no difference.
* **A sheet, a wire or a loose point is a net of springs,** as in Blender. So is everything with **Material Model → Springs**.
* One mesh may have both, a head with whiskers for example.

<img src="images/guide/soft.webp" width="800" alt="A red ring of jelly drops on its edge, gives, tips over and comes to rest lying flat, round again">

## The first bake

1. Select a mesh, for example a torus above a plane, and turn on **Physics Properties → Soft Body**.
2. Turn off **Goal**, or it hangs where it is, as in Blender.
3. Give the plane **Collision**.
4. Click **Bake with Physika** in the Soft Body panel, and play.

For something that holds its shape set Pull and Push to .9 and Bending to 1, and turn on **Stiff Quads**. Blender's own settings make something very soft.

**A thin solid needs small faces.** With few large ones a strap, a board or a bar bends far too little. We held a bar of 30 x 2 x 2 cm at one
end: the other end sinks by 2 cm if the bar has 6 faces, by 23 cm if it is cut finely. So before you bake, cut it in Edit Mode, with
Subdivide or Loop Cut, until its faces are no longer than half its thickness. With faces as long as it is thick it still hangs up to a tenth
too little. A Subdivision modifier doesn't help: Blender takes none in front of a soft body, and one behind it only rounds what is drawn.

Text and curves have to be a mesh first: click **Convert to Mesh** in the Soft Body panel. Unlike Blender's own Convert it keeps the Soft Body and its settings.

While a bake of ours plays, **Edges** is off in Blender's panel, or Blender would build all its springs at every change. **Delete Bake** brings it back.

It needs a [supported graphics card](cloth.md#which-computer-it-needs). Esc, Go On from Frame, Compute while Playing and Blender's
Distances work as for [cloth](cloth.md#stop-go-on-change). A second is a second here, too: at 24 fps a **Speed** of .76 gives
the pace of Blender's own.

## What the sliders do

In a net Pull, Push, Bending, Stiff Quads, Goal and the groups mean what they mean in Blender.

For a solid Blender's numbers, which describe springs on the surface, are turned into a material. At the same settings Blender's body gets softer the finer you cut
the mesh. Ours hangs and gives about as Blender's does with a thousand points, however fine the mesh and however large the body is.
Only a thin one with large faces is firmer than that, see above.

| Setting | In a solid |
|---|---|
| Mass | The weight of its skin, .3 kg/m² for each kg, as for cloth. So a ball and the blanket under it fit each other. More: it hangs further |
| Pull, Push | How firm it is, by the mean of the two |
| Bending, Stiff Quads | Firmer. Slender things come out firmer than round ones, as in Blender |
| Damping | The solid's own. More: it settles sooner |
| Friction | Air, as in Blender. It also hands on the force fields: with 0 wind does nothing |
| Goal | Each point is drawn to where the animated mesh has it. A weight of 1 is held |
| Spring Length | Size at rest in percent. 0 is 100 |
| Speed | Time goes by faster or slower |
| Collision Collection, Field Weights, Unit Scale | As in Blender |
| Mass Group, Spring Group | Count as their mean: a solid is alike all through |
| Edges, Self Collision, Ball | Not needed: a solid has them by itself |
| Plasticity | Not used: a dent goes back |

The panel names a setting that you have changed and that means nothing here. Settings may have keyframes.

Instead of the sliders you can give a solid measured values under **Physika** in the panel, or in Python:

```python
import bpy, physika as v

obj = bpy.context.object
obj.physika_young = 30000       # Pa. Jelly 5,000, flesh 15,000, soft rubber 1,200,000
obj.physika_poisson = 0.2       # Else .49 for what is soft, less for what hardly gives. Foam loses volume when pressed: lower
obj.physika_density = 1000      # kg/m³
result = v.bake_cloth(obj)      # bakes a soft body, too
print(result["frames"], result["unsolved"])
obj.property_unset("physika_density")  # from the slider again
```

`obj.physika_model = "springs"` makes a net of it, `"volumetric"` a solid again. `unsolved` counts the frames that are slightly inexact.

## Several at once

Soft bodies and cloths that have a Collision modifier, too, and heed each other through their
Collision Collections are computed together, whichever of them you bake. One without
it is pushed by what it meets and pushes nothing back.

Solids that start partly inside each other or inside the floor come apart before the first frame moves, each as a
whole and in its own shape. One wholly inside another is refused: move the two apart.

[What it can't do](limits.md#soft-bodies)
