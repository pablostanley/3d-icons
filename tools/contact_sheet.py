#!/usr/bin/env python3
"""Make a labelled contact sheet; --style-check uses the six phase-A references."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--jpg-width',type=int);p.add_argument('--style-check',action='store_true');p.add_argument('--ids',nargs='+');p.add_argument('--size',type=int,default=256);p.add_argument('--columns',type=int,default=8);a=p.parse_args()
    ids=a.ids or [i['id'] for i in json.loads((ROOT/'data.json').read_text())['icons']]
    if a.style_check:ids=['heart','gift','chat','success','coffee','home'];a.size=512;a.columns=6
    w=a.size;h=w+48;out=Image.new('RGB',(a.columns*w,math.ceil(len(ids)/a.columns)*h),'#e6e2df');d=ImageDraw.Draw(out)
    font=ImageFont.load_default(size=24)
    for n,id in enumerate(ids):
        im=Image.open(ROOT/'png/front/1024'/f'{id}.png').convert('RGBA').resize((a.size,a.size),Image.Resampling.LANCZOS);x=n%a.columns*w;y=n//a.columns*h
        out.paste(im,(x,y),im);d.text((x+w/2,y+w+8),id,font=font,anchor='mt',fill='#24201e')
    a.output.parent.mkdir(parents=True,exist_ok=True);out.save(a.output)
    if a.jpg_width:
        out.resize((a.jpg_width,round(out.height*a.jpg_width/out.width)),Image.Resampling.LANCZOS).save(a.output.with_suffix('.jpg'),quality=92,optimize=True)
    print(f'{a.output}: {len(ids)} icons, {out.width} × {out.height}')

if __name__=='__main__':main()
