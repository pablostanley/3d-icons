# Puffy icon build tools

Use Blender **5.3.1** at `/opt/homebrew/bin/blender`. The older application in
`/Applications` cannot open these sources. Plain Python needs Pillow; `ffmpeg`
needs `libvpx-vp9`. These are already installed on the authoring machine. On a
fresh machine, install Python dependencies in a virtual environment, not the
system interpreter:

```sh
python3 -m venv /private/tmp/puffy-venv
/private/tmp/puffy-venv/bin/pip install Pillow
PYTHON_BIN=/private/tmp/puffy-venv/bin/python tools/build.sh success
```

## One icon

```sh
tools/build.sh success
tools/build.sh coffee
```

The entry point builds the model, fits the five cameras, saves the Blender file,
renders five 1024 px stills and 512 px animation frames, exports GLB/FBX/USDZ/STL,
encodes derivatives, and updates the site. Raw frames and build timings stay in
`/private/tmp/puffy-build/{id}`. Override this with `PUFFY_SCRATCH`; also supported:
`BLENDER_BIN`, `PYTHON_BIN`, and `PUFFY_DEVICE=auto|metal|cpu`.

`auto` selects Metal when available, otherwise CPU. Metal and CPU were compared
at 96 samples on this machine: mean per-channel differences were below 0.1/255,
with no visible lighting or color change. The first Metal kernel compilation may
add about 90 seconds. A runtime driver failure should be retried with `cpu`.

## Work in stages

For look approval without changing any committed assets:

```sh
tools/build.sh --preview coffee
```

This builds the model and fits all five cameras normally, then renders **only**
frame 0 of the front camera at 1024 px / 96 samples. It writes `{id}.png` and a
JSON report with opaque fill (alpha > 0.5) under
`/private/tmp/claude-501/s/209561395558/scratchpad/preview/` and exits before any
Blender save, export, animation, derivative or site update. The equivalent
Blender argument is `--preview`; it cannot be combined with stage/view/resume
options. `PUFFY_SCRATCH` does not redirect approval previews.

```sh
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/build_icon.py -- coffee --stage draft --views front right
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/build_icon.py -- coffee --stage stills
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/build_icon.py -- coffee --stage animation --resume
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/build_icon.py -- coffee --stage export
python3 tools/publish.py coffee
python3 tools/publish.py --site-only
```

Pass the same `--scratch PATH` to both Python scripts if overriding the default.
`draft` uses 512 px but retains all 96 Cycles samples. `--resume` skips existing
frames; use it only for an interrupted render of **unchanged** model/tool code.
A normal build overwrites its own outputs. Every stage starts from `home.blend`,
builds the requested model again, and saves it. No source reference is modified.

`publish.py --stills-only coffee` creates PNG sizes, thumbnails, and the OG card
without publishing incomplete metadata. `--site-only success coffee` refreshes
the named icons' exact sizes and pages from their existing outputs/manifests.
With no ids, it only reconciles the site from `data.json`.

When another session owns an icon's outputs, pass `--preserve-pages {other-id}`
to `publish.py` to leave that existing icon page untouched, including its pack
labels. Pass the same option to `verify.py`; it checks that page against HEAD.
Render the requested ids with `build_icon.py`, then publish them explicitly:

```sh
python3 tools/publish.py meeting event coffee
python3 tools/verify.py meeting event coffee
```

Fill failures are reported while the other deliverable/site checks continue;
verification still exits nonzero if any requested icon falls below its fill gate.

## Add a model

Add `tools/models/{id}.py` with:

- `META`: ordered `id`, `title`, `tags`, `look`, `move` strings.
- `LAST`: last animated frame (typically 55–80); the scene adds 15 hold frames.
- `build()`: create and return a root empty named `{id}`.

Use `common.py` for palette materials appended from the original blends, rounded
surfaces and tubes, pivots, baked transforms, and per-camera fitting. Mesh names
start with `{id}-`, have one material and only the `Smoother` Subsurf modifier
(viewport 0, render 1). Camera positions/rotations, the five lights and world are
inherited untouched. Only lens, ortho scale and shift are fitted to an 8% margin.
All animated transforms have a key at every integer frame with constant
extrapolation. Frame 0 and the last action frame must be the identical rest pose.

Choose a total frame count divisible by 12 when practical: this lands on both
30 fps and 25 fps timing grids (the 2026 additions use 84 frames / 2.8 seconds).
Publishing resamples at 25 fps, rounds duration up to the next 40 ms tick,
merges consecutive identical frames for WebP/GIF, and retains the final hold.
Identical Blender poses share an actual render, including the hold frames.
This cache assumes rigid-part transform animation; animated materials or mesh
deformation would need their state included in the cache key.

GLB exports one scene animation named `{id}`, sampled at 30 fps, with the same
clearcoat/specular/sheen extensions as `heart.glb`. FBX and USDZ are animated.
STL is binary and evaluates Subsurf at level 1. WebM has VP9 alpha and BT.709
metadata; like the reference, looping is controlled by the consuming video
player (`loop`), since WebM does not have GIF/WebP's infinite-loop field.

## Site generation and review

`sitegen.py` derives counts and pack sizes from the actual included files, places
new ids beside related icons in `app.js`'s display order, and updates the home wall, structured data,
README, llms and sitemap. The legacy page template reproduces all 32 original icon
pages byte-for-byte (including Heart). Existing icon pages change only in pack-size labels; named
new pages are generated fully from data. The app cache version changes only in
`index.html`, and only when the display order changes. The unchanged home OG card
has no numeric count in its alt text.

Pack sizes shown on the site are the real zip sizes. After publishing icons, run
`python3 tools/zips.py`: it rebuilds every pack in `zips/` and updates the sizes.
`zips/` is not in git. The site serves packs from the **latest GitHub release**, so
when the icons go live, make a release and let GitHub build its zips:
`gh workflow run packs.yml --ref <branch> -f tag=<release tag>`.

```sh
python3 tools/contact_sheet.py /private/tmp/all-icons.png
python3 tools/contact_sheet.py /private/tmp/style-check.png --style-check
python3 tools/verify.py success coffee --scratch /private/tmp/puffy-build
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/verify_blend.py -- success coffee
/opt/homebrew/bin/blender -b --python-exit-code 1 --python tools/verify_exports.py -- success coffee
```

The standard contact sheet downsamples every canonical `png/front/1024` image to 256 px. The style sheet uses
512 px fronts in this order: heart, gift, chat, success, coffee, home. Compare
scale, bevel softness, palette and lighting, and inspect all five views and
animation poses before publishing. Scratch files and `__pycache__` are not assets.

## Framing gate

After the five stills, compare the new icon at 256 px against two originals:

```sh
python3 tools/style_strip.py coffee gift home
python3 tools/verify.py success coffee failure empty meeting arcade event send --fill-only
```

The strip uses front, right and iso-left for all three icons. The verifier prints
1024-front opaque fill (alpha > 0.5) for each requested icon and home, heart,
gift, chat, clock and success. Home/heart/gift are about 44–50%, and new icons
must reach 43.9% unless `MIN_FILL` in `verify.py` gives an airier shape (a paper
plane, confetti, open flaps) its own floor. Inspect it at 64 px and beside
pin and rocket in the 256 px style strip. Keep steam and confetti close and chunky.

Keep meshes light: `forms.fuse` thins its result to a vertex `budget`, because the
original set stays under about 1.6 MB per GLB and 4.3 MB per STL.
An optional model `FIT_EXCLUDE` tuple leaves named decorative meshes out of the
rest fit. When used, the fitter caps zoom against every part at every animation
frame, retaining at least 2.5% margin.

`verify_blend.py` checks every animation frame in all five cameras, including the
maximum extent. `verify.py` also checks every rendered frame for cropped alpha
and confirms the complete hold matches frame zero. All builds retain 96 samples.

The final sheet follows `data.json` order and can emit a smaller JPEG companion:

```sh
python3 tools/contact_sheet.py /private/tmp/claude-501/s/209561395558/scratchpad/contact-sheet.png --jpg-width 1600
```

## Archived models

`tools/models/archive/` keeps model scripts that were dropped from the set
(eiffel-tower, December 2026). They are not built or published; move one back
into `tools/models/` to revive it.
