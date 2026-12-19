#!/usr/bin/env python3
"""Make a labelled contact sheet; --style-check uses the six phase-A references."""
import argparse,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--style-check',action='store_true');p.add_argument('--ids',nargs='+');p.add_argument('--size',type=int,default=256);p.add_argument('--columns',type=int,default=8);a=p.parse_args()
    ids=a.ids or [i['id'] for i in json.loads((ROOT/'data.json').read_text())['icons']]
    if a.style_check:ids=['heart','gift','chat','success','coffee','home'];a.size=512;a.columns=6
    w=a.size;h=w+48;out=Image.new('RGB',(a.columns*w,math.ceil(len(ids)/a.columns)*h),'#e6e2df');d=ImageDraw.Draw(out)
    font=ImageFont.load_default(size=24)
    for n,id in enumerate(ids):
        im=Image.open(ROOT/'png/front'/str(a.size)/f'{id}.png').convert('RGBA');x=n%a.columns*w;y=n//a.columns*h
        out.paste(im,(x,y),im);d.text((x+w/2,y+w+8),id,font=font,anchor='mt',fill='#24201e')
    a.output.parent.mkdir(parents=True,exist_ok=True);out.save(a.output)

if __name__=='__main__':main()
