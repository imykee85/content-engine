# What it can't do

What we refuse, what we do worse than Blender, and what isn't there yet, for [cloth](cloth.md), [soft bodies](soft-body.md) and [hair](hair.md)
in Blender, and [one thing about smoke on a Mac](#smoke-and-fire-on-a-mac). When the button refuses something it says so in words and changes nothing. What it doesn't say is what you
should read here.

## Where Blender's own bake is the better choice

* **Small scenes.** Below about a thousand points Blender can be done sooner: a kerchief of 300 points, for one. Where a small
  fault doesn't matter it is quicker for cushions and pillows, too.
* **Small cloth on a Mac.** Under some 4,000 points Blender is mostly done sooner there, often several times.
* **Cushions sewn from two flat pieces.** Creases can stay in ours where Blender's gets smooth. A pillow with a low Pressure
  goes flat when it falls on an edge, in Blender as well: raise [Pressure](cloth.md#pressure), the panel suggests how far.
* **Computers without a [supported card](cloth.md#which-computer-it-needs).** AMD and Intel graphics and Intel Macs can't compute it at all.
* **What is refused below**, if you need it.

## Cloth that looks wrong without a word

* **Coarse meshes hang too stiff.** Once faces are larger than about 2 cm, cotton stands off where real cotton droops: with 3 cm
  faces clearly so. Set **Finer Cloth**. The panel speaks up only when a mesh is so coarse that folds look angular.
* **A square cloth hangs differently at its corners** on an even mesh of quads. Two corners across from each other stand out wide, the other two fall narrow, as every quad is computed as two triangles cut along
  the same diagonal. In the [first bake of the guide](cloth.md#the-first-bake) they are 230, 417, 261 and 422 mm wide, on a tablecloth of our tests 156, 285, 122 and 279. What helped, tried on one scene, that of the guide: in Edit Mode select everything and take **Face → Poke Faces** before you bake.
  Then they were 269, 272, 304 and 270 mm. That cuts every face into four triangles for good, so keep a copy of the mesh. It has twice as many points, and the bake took 14.4 s instead of 9.2. Finer Cloth 1 helps halfway: 222, 317, 251 and 319 mm. It is the first thing we are changing.
* **Soft, flowing fabrics** such as viscose or thin silk hang a little stiffer than real ones, on fine meshes as well.
* **Creases don't stay.** Trousers are smooth again after sitting, and nothing can be ironed in.
* **A body that folds onto itself**, as at the hip, the elbow or the knee, can press cloth so hard that it goes into the body there. Of our 61 test scenes two show
  it: a pleated skirt when its wearer sits down, up to 8 mm deep, and pyjama trousers in a deep squat, behind the knees. There the waistband also slips
  a few centimetres off its pins. It doesn't go through itself. Leave some room between the parts of the body.
* **Small jagged teeth where layers touch**, a few millimetres high, on a mesh of quads: the cloth beside them shows through, though it was computed without going through
  itself. It takes a quad that is folded sharply, or is concave, on the first frame, as cutting with Boolean often leaves; one is enough. Make the cloth triangles before
  you bake: a **Triangulate** modifier in front of Cloth, or Ctrl T in Edit Mode. Its **Quad Method** matters. Cloth cut with Boolean, or with other concave quads: **Shortest Diagonal**, as
  the modifier comes, or **Beauty**. Fixed can fold a concave quad over, and then the bake can stop. A cushion sewn from two sides: **Fixed**, as the others can drop a
  triangle at a corner, and a cushion that isn't closed loses its firmness.
* **The timeline plays more slowly after a bake** if the cloth got a [Physika Triangulate](cloth.md#blenders-settings) modifier, as cloth with sharp folds does: on a mesh of 10,000 points 9 ms a frame for .2, on 90,000 84 ms for 1.5. Switch the
  modifier's display in the viewport off while you work. Then folds can show teeth there, but rendering still uses it.
* **A Solidify that is thick for its faces, or points outwards** (Offset above -1): in a sharp fold a single face of its second side can be cut along the other diagonal than it was computed. A small dent
  then sits a few millimetres elsewhere. Of 57 scenes one showed it, a ribbon with Offset 1, in a few frames. A **Triangulate** modifier between Cloth and Solidify, with **Quad Method** on Fixed, prevents it.
* **Cloth cut with Boolean** is mended before it is computed: points next to nothing apart become one, and very thin triangles are cut anew. In a place that is curved some can stay. One of
  our tests, a gown cut with spheres, is inexact in nearly every frame for it and takes some five times as long as the gown cut with cubes. The panel says so.
* **Cloth that starts deep in the edge of a thin board**, such as a curtain whose folds go through the window sill, may stay
  caught there, and then every frame is slow. The panel says so from the first frames on, and again after the bake. If nothing holds the cloth and a part of it is
  inside the board, the bake is refused. Move the two apart on the first frame.
* **A stray point** left over from modelling, one that belongs to no face, can end up inside a body. Delete it: in Edit Mode **Select → All by Trait → Loose Geometry**.
* **Far from the origin**, beyond some 2 km, positions in Blender are too coarse for cloth that lies this close: it can cut a body by hundredths of a millimetre.
  Move the scene to the origin.
* **Cushions** whose narrow sides are cut as often as their wide ones come out fuller than in Blender, where all those points hold the rim down.
  Lower [Pressure](cloth.md#pressure). A flag with a finely cut hem flies higher for the same reason: lower the wind.
* **Wind** isn't held back by a cloth that is computed together with others. A body, or cloth that is baked already, does that.
  Wind inside a collection that is shown as an instance isn't met.
* **What is hidden on the first frame** by its monitor switch isn't met when keyframes show it later. Key **Collision** in the
  Collision panel instead.
* **Long bakes** with heavy bodies keep much memory until you close the file.

## What is refused for cloth, although Blender bakes it

| Refused | Instead |
| --- | --- |
| Pressure with a Vertex Group | Clear the group, or make the part that is blown up an object of its own |
| Fluid Density under Pressure | Set it to 0 |
| Two cloths that shall meet but have different cache frames, Speed Multiplier or Collision Collections | Give them the same, or bake one after the other |
| Several cloths together whose Collision is switched by keyframes | Clear the keyframes. On bodies they work |
| A modifier in front of Cloth that changes the number of points on the way, for example Build | Move it behind Cloth |
| Disk Cache, or Compute while Playing, in a file without a name | Save it |
| More than a million points | A coarser mesh, and Subdivision Surface behind Cloth |
| Compute while Playing together with Time Stretching | Bake |

Not read at all: the **Cloth Dynamics** node asset of Blender 5.2, and simulation zones of your own. Add a Cloth modifier.

Cloth doesn't push rigid bodies, hair or anything else that isn't cloth or a soft body.

## Soft bodies

They are still changing. As it stands today:

* **What has an inside is a solid here**, not a net of springs. It keeps its volume and can look firmer or softer than in Blender at the
  same settings. **Material Model → Springs** gives the net.
* **Thin solids with large faces** bend far too little: straps, boards, bars. [Cut them finer](soft-body.md#the-first-bake) before you bake, until the faces are
  no longer than half the thickness.
* **Parts of one solid that lie nearly on each other**, closed lips for one, hold each other off, but such a body takes several times longer
  to bake. Violent shaking can still push them through each other for a few frames. If they touch as drawn, they sink into each other: leave
  a gap of a tenth of a millimetre.
* **Very thin parts**, fins or ears of a few millimetres on a large body, can end a bake with the words "This can't be solved here",
  or take very long. Make them thicker, or choose Springs.
* **A soft body forced through a gap** much narrower than itself can keep small dents.
* **Plasticity** isn't there: a dent goes back. The panel says so.
* **Tearing** isn't there. The attributes `physika_strength` and `physika_break_force` are refused.
* **Mass and Spring groups** count as their mean in a solid. It is alike all through. In a net they work as in Blender.
* **Texts, curves and surfaces** can't be baked as they are. **Convert to Mesh** in the Soft Body panel makes a mesh of them and keeps the settings. **Lattices** can't be
  baked at all; use Blender's own Bake.
* **Very many edges at one point** together with Bending are refused, from 20 million springs on.

## Hair

It is a preview: how hair moves and what its settings mean can still change. On a Mac the processor computes it, not the
graphics. [What else to know about hair](hair.md#known-limits)

## Smoke and fire on a Mac

If several programs compute on the Mac's graphics at once, a bake of smoke, fire or dust can make the graphics hang. We saw it once in our tests of this version, on an M2 Pro with five other programs of
ours beside it. We don't know the cause yet, and couldn't bring it about again in 800 tries beside fewer programs. The screen may stand still for a moment. Blender stays open, but this bake ends with an error that contains **Caused GPU Hang Error** or **InnocentVictim**, and its frames are lost. Close the other bakes and
programs that use the graphics heavily, then bake again.

## Tears

A tear runs along the edges of the mesh, and only along those that you marked. [How to tear cloth](tearing.md)

Found something that isn't here? [Open an issue](https://github.com/voyager-so/physika/issues) with the .blend.
