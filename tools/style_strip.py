#!/usr/bin/env python3
"""Compare one icon with two references, at the same three angles and 256 px."""
import argparse
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('id');p.add_argument('references',nargs=2);p.add_argument('--output',type=Path);a=p.parse_args()
ids=[a.id,*a.references];views=['front','right','iso-left'];tile=256
out=Image.new('RGB',(9*tile,tile+54),'#e6e2df');d=ImageDraw.Draw(out);font=ImageFont.load_default(size=17)
for i,id in enumerate(ids):
    for j,view in enumerate(views):
        im=Image.open(ROOT/f'png/{view}/1024/{id}.png').convert('RGBA').resize((tile,tile),Image.Resampling.LANCZOS)
        x=(i*3+j)*tile;out.paste(im,(x,0),im);d.text((x+tile/2,tile+8),f'{id} / {view}',font=font,anchor='mt',fill='#24201e')
path=a.output or Path('/private/tmp/puffy-build')/a.id/'style-strip.png';path.parent.mkdir(parents=True,exist_ok=True);out.save(path);print(path)
