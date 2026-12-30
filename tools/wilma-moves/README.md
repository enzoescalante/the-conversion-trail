# How Wilma's in-between pictures were made

Nothing here ships with the trail or runs when it is built. It is kept so a pose can be added or a move redrawn.

| Script | What it does |
|---|---|
| `rife.py` | Asks [RIFE](https://github.com/hzwer/ECCV2022-RIFE) v4.6 (MIT, by Zhewei Huang and others) how every point moves between two pictures, then moves the painted pixels at full quality |
| `size.py` | Lays each painting of Wilma at the size of the trotting one, measured on her head, collar and tag, and writes `wilma9-*.webp`. Run it first |
| `pose.py` | Lays every picture of Wilma on one canvas, front paws in one place |
| `guide.py`, `sniff.py`, `leap.py` | The moves too big for RIFE alone: joints placed by hand carry both pictures to the same in-between posture first |
| `make_moves.py` | Draws the 52 pictures between her poses and the 28 of her trot |
| `harness.py` | Paints Wilma's red chest harness on her in every picture, and the rolled paper, the peg and the stake, all in code, and notes where the harness's handle and her mouth are. Run it before `pack.py` |
| `hero-harness.py` | Puts the same harness on her in the start page's painting: `hero3.webp` (in the history of this repository) in, `hero4.webp` out. |
| `finale-harness.py` | The same for the ending's painting, where she faces us: `finale2.webp` (in the history of this repository) in, `finale3.webp` out. |
| `pack.py` | Trims them onto three sheets, none over 4096 pixels, and writes `moves.json`, the list called `MV` in `index.html` |
| `spring/` | The leap over the puddle: 34 pictures for `wilma13-leap.webp`, bent from two of her own pictures with a small skeleton (`skin.py`), posed in `keys.py` and timed in `leap.py`. In that folder, with `TRAIL` set to this repository, run `python leap.py 0 8`, then `8 16`, `16 24` and `24 40`, then `python pack.py`. The list it writes, `leapmv.json`, is `spring` in `MV` |
| `hero.py` | The start page: her tail, the path behind it and a closed eyelid |

RIFE runs on the processor through the `ncnn` package, with the model files of [rife-ncnn-vulkan](https://github.com/nihui/rife-ncnn-vulkan) (MIT): set `RIFE_MODEL` to its `models/rife-v4.6/flownet`. The rest needs `numpy`, `opencv-python-headless` and `Pillow`.
`TRAIL_ART` is a folder with Wilma's pictures as they were before this change, the `wilma6` stills, `wilma7-walk.webp` and `wilma7-sitdown.webp` among them, `TRAIL_IMG` is where the sheets go, and `OUT` is for working files. `python size.py`, `python make_moves.py`, then `python pack.py 66 46`.
