# Puffy 3D icons

Free puffy 3D icons for your site, as PNGs, animations and 3D files. Each one comes from five angles, and you can spin it to pick your own.

**[3d-icons.pablostanley.com](https://3d-icons.pablostanley.com/)**

![Puffy 3D icons](preview.jpg)

40 icons so far, more coming. They are real 3D models, soft and matte, rendered with a clear background.

## What's in here

This repo is the site, and the site is the pack. Every file follows the same pattern:

| What | Where |
| --- | --- |
| PNG | `png/{angle}/{size}/{id}.png` |
| Animation | `anim/{angle}/{id}.{webp,gif,webm}` |
| 3D file | `3d/{format}/{id}.{format}`: `glb`, `blend`, `fbx`, `usdz`, `stl` |

- Angles: `front`, `left`, `right`, `iso-left`, `iso-right`
- Sizes: `64`, `128`, `256`, `512`, `1024`
- The full list, with ids and file sizes, is in [`data.json`](data.json). There is a guide for AI tools in [`llms.txt`](llms.txt).

## Download

The zips are on the [latest release](https://github.com/pablostanley/3d-icons/releases/latest): everything, one pack per angle, all PNGs, the animations, or the 3D files.

## Run it

It's a static site with no build step.

```sh
python3 -m http.server 4173
```

## License

[CC0 1.0](LICENSE.txt), public domain. Use them for anything, paid work too. No credit needed.

The site uses [three.js](lib/three-LICENSE.txt) and [fflate](lib/fflate-LICENSE.txt), both MIT.

By [Pablo Stanley](https://pablostanley.com).
