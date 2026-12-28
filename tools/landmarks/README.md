# How the newer pictures were made

Nothing here ships with the trail or runs when it is built. It is kept so a picture can be redrawn or a new landmark added.

| Script | What it makes |
|---|---|
| `library.py`, `landmarks.py` (with `kit.py`) | Models the eight landmarks in [Blender](https://www.blender.org/) 5.3 as the `bpy` Python package and renders each on a clear background |
| `post.py`, `finish.py` | Turns a render into a picture that sits with the painted art: brush-like smoothing, grain, and the trail's own painted flowers at the foot |
| `wilma.py` (with `sr.py`) | Brings the walking and sitting-down strips to twice the size with Real-ESRGAN (BSD 3-Clause), matches the coat to the standing picture, and sets her painted face, collar and tag on every frame |
| `shrub.py`, `map_creek.py` | Cleans the edge of the shrubs, and paints the creek into the map |
| `trees2x.py`, `newtrees.py`, `spruce.py` | The five trees at twice the size (Real-ESRGAN), four more bent and recolored from them, and a spruce painted stroke by stroke |
| `skyline.py` | The second half of each sky, with its own clouds, buildings and trees, joined to the first half at both ends |
| `gate.py` | The gateway on the footbridge and its two plates, put together from the trail's own sign, lamp and branch |
| `ship.py` | Saves the skies and trees at both sizes |
| `share-picture.mjs` | The picture a chat or email shows when someone shares the trail's link |

`TRAIL_ART` is a folder with the pictures as they were before this change (the first version in this repository, commit acaeec1, `public/img/`), and `OUT` is where results go. `wilma.py` and `shrub.py` expect the Real-ESRGAN weights `realesr-general-x4v3.pth` as `m.pth` in `OUT`.

For `skyline.py`, `SKY_ART` is a folder with `far.webp` and `far2.webp` as they were at commit c0cfbe1 (`public/img/2x/`). Run the tree scripts first: the new skyline is planted with those trees.
