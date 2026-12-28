# Cloth in Blender

Physika computes Blender's own Cloth modifier. You set up the cloth as you know it and press another button. The frames
go into the modifier's own cache, so the file plays, renders and opens like any other baked cloth, also on a computer
without the extension.

[Install](#install) · [First bake](#the-first-bake) · [Blender's settings](#blenders-settings) ·
[What looks different](#what-looks-different-and-why) · [Our own settings](#our-own-settings) ·
[Stop and go on](#stop-go-on-change) · [Several cloths](#several-cloths-bodies-and-hair) · [Rendering](#render-and-pass-on) ·
[Command line and Python](#command-line-and-python) · [Which computer](#which-computer-it-needs) ·
[When it says no](#when-it-says-no) · [What it can't do](limits.md)

## Install

Blender 4.5 or later, and a [supported graphics card](#which-computer-it-needs).

In Blender: **Edit → Preferences → Add-ons**, the arrow at the top right, **Install from Disk**, choose Physika's ZIP
for your system. Or from a terminal: `uvx physika install-blender`.

In the Cloth panel there is now a button **Bake with Physika**, under Speed Multiplier.

<img src="images/guide/cloth-button.webp" width="492" alt="The Cloth panel with the button Bake with Physika under Speed Multiplier, then Finer Cloth and a closed panel named Physika">

## The first bake

A cloth over the default cube:

1. Open a new General file. Select the cube, **Physics Properties → Collision**.
2. **Add → Mesh → Grid**. In the box at the lower left of the viewport set X and Y Subdivisions to 100, Size to 3.5 m and
   Location Z to 1.2 m. Right-click, **Shade Smooth**.
3. **Physics Properties → Cloth**. Open **Cache** there and set End to 120.
4. Click **Bake with Physika**, then play.
5. Save the file. The bake is saved with it. In a file that has no name yet the panel reminds you.

<img src="images/guide/cloth-first.webp" width="600" alt="A red cloth lies on a box, its corners hang down in folds">

On a GeForce GTX 16 or RTX 20 to 40, and on server cards of that age, the first bake starts at once. Of these we have tried only the L4. On an RTX 50, or a
newer or rarer card, the first bake after installing or after a new driver waits up to a minute while the driver prepares itself. The panel says
so, and Esc stops it. Later ones start at once.

For finer folds set **Finer Cloth** to 1 before you bake; it then takes two to three times as long.

If the top of the cube shows through in speckles, that is only the viewport: the cloth lies on it as close as real cloth
does. Set **View → Clip Start** in the sidebar (N) to 0.1 m. Renders don't show it.

### Then your own scene

* **Size.** The cloth is as large as it is in the scene. A shirt 20 m tall behaves like a tent. Model in real metres, or set
  Unit Scale.
* **Fabric.** Choose one of Blender's presets next to the word Cloth. They stand for [real fabrics](#fabrics) here.
* **Mesh.** Folds can't be smaller than a face. For finer ones set **Finer Cloth**. It takes longer to compute. If the panel says that the mesh is coarse and folds will
  look angular, which it does below about 40 faces from side to side, the button **Subdivide** under it does the same. While there is a bake use **Delete Bake** first.
* **Vertex Mass.** It is the weight of the fabric per area here, whatever the mesh: .3 is cotton. A finer mesh doesn't need less.

<img src="images/guide/cloth-finer.webp" width="800" alt="The same tablecloth twice. Left, on a mesh of 22 by 22 faces, it hangs in large stiff flaps. Right, with Finer Cloth at 3, it falls in many round folds">

*The same tablecloth of 22 × 22 faces, as it is and with Finer Cloth at 3.*

## Blender's settings

In the order of the panel. "As in Blender" means that it does what its name says there; the fabric itself is ours.

| Setting | With Physika |
| --- | --- |
| Quality Steps, also under Collisions | Not used. Steps are taken as the cloth needs them |
| Speed Multiplier | As in Blender, also with keyframes. [But a second is a second](#time) |
| Vertex Mass | The weight of the fabric per area, whatever the mesh. A finer mesh doesn't need less, and less does no harm: below the weight of the lightest measured fabric (cotton, 81 g/m²) it counts as "finer mesh", and the fabric stays that heavy |
| Air Viscosity | As in Blender |
| Bending Model | Always Angular |
| Stiffness: Tension, Shear, Bending | Between the [fabrics](#fabrics). More is stiffer all the way |
| Stiffness: Compression | Not used. Cloth buckles by its own measure |
| Damping | Not used. Fabric comes to rest by its own friction |
| Internal Springs | As in Blender |
| Pressure | As in Blender, with Custom Volume. Vertex Group and Fluid Density are [refused](limits.md) |
| Cache | Start, End and Disk Cache as in Blender. Bake and Delete Bake are Blender's own |
| Shape: Pin Group, Stiffness | Weight 1 is held, below 1 is a spring as strong as Blender's. Pins follow armature, hook, shape keys, Geometry Nodes and the object's own motion |
| Shape: Sewing | Draws together what loose edges join. Max Sewing Force acts [differently](#sewing) |
| Shape: Shrinking Factor, Dynamic Mesh, Rest Shape Key | As in Blender |
| Object Collisions: on or off, Vertex Group, Collision Collection | As in Blender |
| Self Collisions: on or off | Always on, except for points in its Vertex Group |
| Self Collisions: Friction | As in Blender |
| Distance, both | Not used, unless you turn on [Blender's Distances](#our-own-settings) |
| Impulse Clamping, both | Not used |
| Property Weights | As in Blender |
| Field Weights, and Wind, Force, Vortex, Magnetic, Harmonic, Drag and Turbulence fields | As in Blender, with the same push on every point. So a finer mesh moves less, as in Blender: with four times as many points it takes four times the Strength to blow the cloth as far. Finer Cloth sees to that by itself. At the presets' Vertex Mass a Wind of 500 hardly lifts a flag, there as here: give it ten times the Strength, or a tenth of the Vertex Mass |

All of them may have keyframes.

On the body that the cloth meets, **Collision → Friction** counts, and so do its animation and keyframes that switch Collision. Not used are
Thickness Outer (unless Blender's Distances is on), Thickness Inner, Damping, Single Sided and Override Normals: a
body holds cloth from both sides.

**Cloth lies taut where Blender's sinks in,** as a blanket over a raised knee does. That is friction, not stiffness: at 5 a body holds cloth here as
firmly as was measured for the fabric, while Blender's slides more easily. Set **Collision →
Friction** to 1 on the body that it lies on, and it slips down and folds. We tried that with a blanket over a person.

Modifiers after Cloth, such as Subdivision Surface or Solidify, work on the result as always. Cloth leaves room for what they add: for
the thickness of a Solidify, and for how far a Subdivision Surface cuts a corner of the body.

After a bake you may find a modifier named **Physika Triangulate** on the cloth. Blender cuts a bent face into triangles anew in every
frame, and in a sharp fold otherwise than it was computed: the fold gets teeth, or shows the cloth going through something. The modifier keeps the cut. It goes away with **Delete Bake**.
Modifiers behind it that build on edges, such as Wireframe or Skin, see triangles then: switch it off if that disturbs.

When you have changed a setting that isn't used, the panel says so by name. Open **Physika** below that line to read what
happens instead.

<img src="images/guide/cloth-more.webp" width="486" alt="The panel says Not used as in Blender: Damping, Distance, Quality Steps. Below it the opened Physika panel holds Compute while Playing, Blender's Distances and Tear Strength, and a sentence for each of the three">

## What looks different, and why

### Fabrics

Blender's presets are sets of numbers. Here each of them stands for a fabric that somebody measured: how much it weighs, how it
stretches, shears and bends, how thick it is and how it rubs. That holds for cotton, denim, silk and Cotton Jersey, a preset that the
extension adds. For leather and rubber some of the numbers are reckoned; `physika_fabrics.py` in the extension
names the source of each.

Settings between two presets give a fabric between the two, nearer to the nearer one.

**Our cotton can look stiffer than Blender's.** In Blender every point of the mesh has the weight that Vertex Mass says, so the same preset
hangs limper the finer the mesh: a dust sheet of 63,000 points weighs 19 tonnes there and falls in folds far softer than cotton's. Ours
bends like the measured fabric on any fine mesh. If you want the softer look you are used to, lower **Stiffness → Bending** to a tenth
of the preset's value, for cotton from .5 to .05. The folds get finer and rounder, and the cloth stretches no more than before. The
Silk preset alone is only a little softer than cotton, and a lower Vertex Mass changes nothing.

### Time

A second is a second. In Blender's own cloth 1/31.6 s passes in every frame, whatever the frame rate: at 24 fps it moves
in slow motion, at 60 fps nearly twice too fast. Ours falls as fast as things fall. For Blender's pace set
**Speed Multiplier** to the frame rate divided by 31.6: .76 at 24 fps.

### Distance

Layers lie as close to each other and to a body as the fabric is thick, .3 mm for cotton. Blender's default
leaves about 3.5 cm to the body. If your scene counts on that gap, turn on **Blender's Distances**.

### Pressure

How much Pressure a cushion needs depends on its mesh, as in Blender: every point has weight, so the finer, the more. If yours is too weak,
the Cloth panel says so, with a button that sets one that fills it: for a flat box of cotton, 80 cm wide, 4 with faces of 4 cm and 15 with
faces of 2 cm. It is some 20 cm high then. A ball takes about five times as much to stay round, and a thin mattress swells into a pillow, as
in Blender. Finer Cloth doesn't change what it needs.

### Sewing

Without a limit a stitch holds as much as a real seam. In Blender Max Sewing Force also slows the thread down, here
it is only the pull at which the thread gives. With a small limit a seam that stays closed in Blender can fall open here: raise the
limit or set it to 0, which is none.

### Where things start inside each other

What starts partly inside a body or another cloth is moved apart before the first frame moves, to the side that most of it is
on. Nothing falls or blows meanwhile. Cloth wholly inside a closed body stays in it, as in a drum. Cloth deep in the edge of a
[thin board](limits.md#cloth-that-looks-wrong-without-a-word) may stay caught there, which is slow: move the two apart yourself.

### Pins

Pinned cloth stays where it is pinned, unless that would take it through itself, another cloth or a body. There
it gives way, and comes back once the way is free.

## Our own settings

| Setting | What it does |
| --- | --- |
| **Finer Cloth** | Cuts every edge in half, once for each step, with a Subdivision modifier that it puts in front of Cloth. The weight, wind, pressure and pins stay what they are |
| **Compute while Playing** | Computes the cloth as the timeline plays, without a bake. Play from the first frame of the cache, with Playback set to Play Every Frame. After a change it goes on from there |
| **Blender's Distances** | Keeps layers and bodies as far apart as the Distance sliders and the body's Thickness Outer say |
| **Tear Strength** | Lets the cloth [tear](tearing.md) along edges that are marked as sharp |

The last three are in the **Physika** panel, which is closed at first.

## Stop, go on, change

While it reads the scene the timeline runs once and nothing can be changed. Then you can go on working; what you
change in the scene now doesn't count for this bake. **Esc** stops. Undo stops it, too, and redo
brings back what was done. A render started now waits for each frame until it is computed.

<img src="images/guide/cloth-go-on.webp" width="800" alt="Left, during a bake the panel shows Frame 45 of 120, Esc stops. Right, after stopping there are two buttons, Bake with Physika and Go On from Frame 30, and the line Stopped at frame 63 of 120">

* **Stopped in the middle:** the frames so far stay and play, and the panel says **Stopped at frame … of …**. After them the cloth
  stands still. If a bake was there before that goes further, that one stays instead.
* **Go on:** put the timeline on the last good frame and click **Go On from Frame …**. What lies before it stays to the bit. The rest is
  computed with the settings and bodies as they are now. Only another cloth that would have to be computed along needs a new bake;
  the panel then says **No Go On**. A bake that was started with another version of Physika can't go on either. Its frames stay.
* **Change something first:** Blender's sliders look grey while there is a bake, but you can click into them and type. For our own, such as
  Finer Cloth, use **Delete Bake** under Cache. Go On is still there afterwards, as long as you haven't closed the file or
  changed the mesh.
* **Blender's own bake is never replaced.** If there is one in the cache, the panel says so, and ours goes into a second cache beside
  it. Choose between them in the list under Cache.
* **After opening the file again** a stopped bake can still go on, from the frame at which it stopped. Click Go On before Delete Bake then, for with
  the bake its frames are gone. A bake that is whole can be gone on with only until you close the file.

After the bake the status bar says how many frames there are. If many of them are *not exact*, the panel says so, during the bake and after it, and where to look: "Frames
30 to 92 are not exact: the cloth is pulled to 2.4 times its length there. Look for a body that moves out through its pins, or for pins that go
apart." Mostly something in the scene pulls the cloth through a body, a pin that stays behind while the character walks on for example, or two bodies
press it between them and go through each other. Such a bake also takes long: Esc, mend the animation, bake again. A few frames in which a step found no exact balance, and that nobody
can see, aren't mentioned; Python [counts them](#command-line-and-python). If something *still goes through something as on the first frame*, move the two apart
there. The panel says that during the bake as well, as it can make it slow.

### Cloth baked with Physika 0.3

Version 0.3 hid the cloth and played its frames on a second object. That one still plays. To bake anew delete it, and show the original
again in the Outliner, for the viewport and for rendering.

## Several cloths, bodies and hair

* **Cloths that shall meet each other** both need a Collision modifier, too. They are then baked together, whichever button you
  press; the panel says **Baked together with …**. They need the same frames, Speed Multiplier and Collision
  Collection.
* **One after the other** works as well: a cloth that is baked and has Collision is a body for the next one. It isn't
  moved any more. The panel then says that the other one **keeps its bake and doesn't feel this one**. To let the two move each other,
  use Delete Bake on both, then bake. If you bake the first one again, the second is baked again with it, as it was made to fit the first.
  Two that were baked together are always baked together again, also after Delete Bake on that one alone.
* **[Soft bodies](soft-body.md)** with Collision are computed together with cloth.
* **[Hair](hair.md)** meets cloth that is baked, and doesn't push it.
* **Rigid bodies** are met if they also have a Collision modifier. Cloth doesn't push them.

## Render and pass on

Render as always, on any computer and with any engine. Nobody needs the extension to open, play or render the file.

* The frames are in the .blend. With **Disk Cache** they are in a folder next to it, for `shot.blend` in `blendcache_shot`. Send the folder
  along. It belongs to the file by its name: after renaming the file or **Save As**, copy the folder under the new name, too, or
  the cloth stands unbaked.
* In a Subdivision modifier *in front of* Cloth, Levels Viewport and Render must be the same, as with Blender's own bakes.
  Otherwise the render shows the cloth unbaked. Finer Cloth takes care of that itself.
* Motion Blur works as usual.

## Command line and Python

```sh
physika bake curtain.blend --cloth "Curtain" -o curtain-baked.blend --json
```

All frames are in the new file. An existing file is refused unless you add `--overwrite`; `--in-place` writes into the
project itself. The project's own Disk Cache stays as it is. `physika doctor --json` says whether Blender and the extension are
found. [All commands](../python/README.md)

In Blender's Python:

```python
import bpy, physika as v

banner = bpy.context.object
v.cloth(banner, material="denim", pins="Hem")   # a Cloth modifier with a preset; "Hem" is a vertex group
bpy.ops.wm.save_as_mainfile(filepath="banner.blend")
result = v.bake_cloth(banner)                   # any Cloth modifier, also one that you made yourself
print(result["frames"], result["unsolved"], result["device"])
bpy.ops.wm.save_mainfile()
```

`unsolved` counts all frames in which a step found no exact balance, also those that nobody can see. `v.bake_cloth(banner, from_this_frame=True)` goes on from the
current frame. If something is refused, a `ValueError` says what.

The same scene gives the same frames to the last bit on the same computer. On another kind of card, folds
that could fall either way can fall the other way.

## Which computer it needs

The same for cloth, soft bodies, hair and fur:

<!-- supported -->
| Computer | |
| --- | --- |
| NVIDIA GTX 16, RTX 20 and later, and workstation or server cards of the same age (T4, L4), driver 520 or later, on Windows or Linux | Supported. Tried on a T4 and an L4 |
| Mac with an Apple chip, macOS 13 or later | Supported. Tried on an M2 and an M2 Pro with 16 GB. M1, M3, M4 and Macs with 8 GB should work and are not tried yet |
| Older NVIDIA cards (GTX 10 and before), older drivers | Not supported. A newer driver is free, from nvidia.com/drivers |
| AMD and Intel graphics, computers without a graphics card, Macs with an Intel processor | Not supported |
<!-- /supported -->

On any other computer the button is grey and the panel says what is missing. What was baked elsewhere still plays.
To try something without a card, start Blender with `PHYSIKA_PROCESSOR=1` in its environment. It takes many times longer.

<img src="images/guide/no-card.webp" width="486" alt="The panel says that no supported graphics card was found and what is needed, above a grey button">

## When it says no

| It says | Do this |
| --- | --- |
| Save the file first, then play | Compute while Playing needs a file with a name |
| Disk Cache keeps the frames beside the file, and this one has no name yet | Save the file, or turn Disk Cache off |
| … push each other and are computed together. Give them the same … | Give both cloths the same cache frames, Speed Multiplier or bodies. Or bake one after the other |
| … has other points, edges or faces from frame … on | A modifier in front of Cloth changes how many points there are. Move it behind Cloth, or keep it still |
| … has another mesh than in this bake, so it can't go on | Undo what was changed in Edit Mode, or in a modifier in front of Cloth, then Go On works again. Or bake from the start |
| … has other pins or groups than in this bake, so it can't go on | In cloth that was cut they decide how very thin triangles are mended. Put them back, or bake from the start |
| Vertex Mass has to be above zero | .3 is cotton |
| The cloth can't get out of a tight place here | On that frame two bodies, or a body and pinned points, go through each other. Correct the animation there |
| Something starts inside something else, and the graphics card can't pull that apart yet | Move the two apart on the first frame |
| This bake was started with another version of Physika and can't go on | Its frames stay. Bake from the start |
| The cloth can't be solved here | Look for a body or pinned points that jump on that frame, or for very thin, flat triangles in the cloth's mesh |
| The graphics card has too little free memory | Close other programs that use it, or use a coarser mesh |
| This is more than a million points | Use a coarser mesh, and put Subdivision Surface behind Cloth |

The frames before the trouble stay. [What it can't do, and what Blender does better](limits.md)
