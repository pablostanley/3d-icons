#!/usr/bin/env python3
"""Build every download pack in zips/ and record its real size in data.json.

zips/ is not in git: the site serves these files from the latest GitHub release.
"""
import argparse, json, zipfile
from pathlib import Path
from sitegen import ROOT, integrate, pack_paths

README = ROOT / '.github/pack/README.txt'
ANGLES = {'front': 'front', 'left': '3-4-left', 'right': '3-4-right',
          'iso-left': 'isometric-left', 'iso-right': 'isometric-right'}


def arcname(path):
    """Friendly folder names inside the packs."""
    parts = path.relative_to(ROOT).parts
    if parts[0] == 'png':
        return '/'.join(('png', ANGLES[parts[1]], *parts[2:]))
    if parts[0] == 'anim':
        return '/'.join(('animated', path.suffix[1:], ANGLES[parts[1]], path.name))
    return '/'.join(parts)


def build(pack, data, out):
    paths = pack_paths(pack['id'], data)
    dst = out / Path(pack['file']).name
    tmp = dst.with_suffix('.part')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo('README.txt', (2026, 12, 23, 0, 0, 0)), README.read_bytes(), zipfile.ZIP_DEFLATED)
        z.write(ROOT / 'LICENSE.txt', 'LICENSE.txt')
        for p in paths:
            squash = p.suffix in {'.blend', '.fbx', '.glb', '.stl'}
            z.write(p, arcname(p), zipfile.ZIP_DEFLATED if squash else zipfile.ZIP_STORED)
    tmp.replace(dst)
    return len(paths), dst.stat().st_size


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--out', type=Path, default=ROOT / 'zips')
    out = a.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    data = json.loads((ROOT / 'data.json').read_text())
    for pack in data['packs']:
        files, size = build(pack, data, out)
        pack['files'], pack['bytes'] = files, size
        print(f"{pack['file']}: {files:,} files, {size:,} bytes", flush=True)
    integrate(data)


if __name__ == '__main__':
    main()
