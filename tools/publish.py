#!/usr/bin/env python3
"""Encode rendered files and publish metadata/static pages. Requires Pillow and ffmpeg."""
import argparse,io,json,math,shutil,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops
from sitegen import ROOT,integrate
VIEWS=['front','left','right','iso-left','iso-right']

def run(*args):subprocess.run([str(a) for a in args],check=True)

def stills(id):
    profile=Image.open(ROOT/'png/front/1024/heart.png').info.get('icc_profile')
    for view in VIEWS:
        source=ROOT/'png'/view/'1024'/f'{id}.png';im=Image.open(source).convert('RGBA')
        assert im.size==(1024,1024)
        for size in [64,128,256,512,1024]:
            out=ROOT/'png'/view/str(size)/f'{id}.png';out.parent.mkdir(parents=True,exist_ok=True)
            im.resize((size,size),Image.Resampling.LANCZOS).save(out,optimize=True,icc_profile=profile)
        out=ROOT/'thumbs'/view/f'{id}.webp';out.parent.mkdir(parents=True,exist_ok=True)
        thumb=im.resize((640,640),Image.Resampling.LANCZOS)
        # Seek the reference's 20–25 KB range without padding or changing dimensions.
        low,high=70,100;best=None
        while low<=high:
            q=(low+high)//2;buffer=io.BytesIO()
            thumb.save(buffer,format='WEBP',quality=q,method=6,lossless=False)
            blob=buffer.getvalue();distance=abs(len(blob)-22500)
            if best is None or distance<best[0]:best=(distance,blob)
            if 20_000<=len(blob)<=25_000:break
            if len(blob)<20_000:low=q+1
            else:high=q-1
        if len(best[1])>25_000:
            # Disconnected confetti adds alpha edges. Preserve the usual search,
            # then find the highest lower quality that satisfies the byte cap.
            low,high=1,69
            while low<=high:
                q=(low+high)//2;buffer=io.BytesIO()
                thumb.save(buffer,format='WEBP',quality=q,method=6,lossless=False)
                blob=buffer.getvalue()
                if len(blob)<=25_000:
                    best=(abs(len(blob)-22500),blob);low=q+1
                else:high=q-1
        out.write_bytes(best[1])

def gif_frame(im):
    im=im.resize((256,256),Image.Resampling.LANCZOS)
    # The reference GIF uses a pale edge matte, with palette index 255 reserved.
    rgb=Image.new('RGB',im.size,'white');rgb.paste(im,mask=im.getchannel('A'))
    p=rgb.quantize(colors=255,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG)
    pal=p.getpalette()[:765]+[255,255,255];p.putpalette(pal)
    p.paste(255,mask=im.getchannel('A').point(lambda a:255 if a<128 else 0))
    p.info['transparency']=255
    return p

def animations(id,work,manifest):
    count=manifest['frame_end']+1
    n=math.ceil(count*25/30);duration=n*40
    for view in VIEWS:
        src=work/'frames'/view;dst=ROOT/'anim'/view;dst.mkdir(parents=True,exist_ok=True)
        sequence=work/'resampled'/view;sequence.mkdir(parents=True,exist_ok=True)
        unique=[];durations=[];last=None
        for i in range(n):
            source=src/f'{min(count-1,math.floor(i*30/25+.5)):04d}.png'
            im=Image.open(source).convert('RGBA');blob=im.tobytes()
            target=sequence/f'{i:04d}.png';shutil.copyfile(source,target)
            if blob==last:durations[-1]+=40
            else:unique.append(im);durations.append(40);last=blob
        unique[0].save(dst/f'{id}.webp',save_all=True,append_images=unique[1:],duration=durations,loop=0,
            quality=82,method=4,lossless=False,allow_mixed=False,minimize_size=False,background=(0,0,0,0))
        frames=[gif_frame(im) for im in unique]
        frames[0].save(dst/f'{id}.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0,
            transparency=255,disposal=2,optimize=False,background=255)
        run('ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','25','-start_number','0','-i',sequence/'%04d.png',
            '-frames:v',n,'-c:v','libvpx-vp9','-pix_fmt','yuva420p','-b:v','0','-crf','28','-deadline','good','-cpu-used','2',
            '-auto-alt-ref','0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',dst/f'{id}.webm')
        print(f'{id}/{view}: {len(unique)} unique frames, {duration} ms',flush=True)

def font(size,bold=False):
    folder=Path('/System/Library/Fonts/Supplemental')
    choices=[folder/('Arial Black.ttf' if bold else 'Arial Bold.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
    for p in choices:
        if p.exists():return ImageFont.truetype(str(p),size)
    return ImageFont.load_default(size=size)

def preview(id,title):
    im=Image.new('RGB',(1200,630),'#e6e2df');d=ImageDraw.Draw(im)
    title_size=116
    while d.textbbox((0,0),title,font=font(title_size,True))[2]>540:title_size-=1
    d.text((60,64),title,font=font(title_size,True),fill='#1d1b1a',anchor='lt')
    d.text((60,194),'Free puffy 3D icon',font=font(34),fill='#605d5a',anchor='lt')
    d.text((60,238),'PNG, GIF, GLB and more',font=font(34),fill='#605d5a',anchor='lt')
    d.rounded_rectangle((630,60,1140,570),radius=100,fill='#f6f5f4')
    hero=Image.open(ROOT/f'png/right/1024/{id}.png').resize((510,510),Image.Resampling.LANCZOS)
    im.paste(hero,(630,60),hero)
    for n,v in enumerate(VIEWS):
        x=60+n*108;d.rounded_rectangle((x,472,x+98,570),radius=20,fill='#f6f5f4')
        tile=Image.open(ROOT/f'png/{v}/256/{id}.png').resize((98,98),Image.Resampling.LANCZOS);im.paste(tile,(x,472),tile)
    (ROOT/'preview').mkdir(exist_ok=True);im.save(ROOT/'preview'/f'{id}.jpg',quality=90,progressive=True,optimize=True)

def metadata(id,work):
    meta=json.loads((work/'build.json').read_text())['meta']
    meta['files']={f:(ROOT/'3d'/f/f'{id}.{f}').stat().st_size for f in ['glb','blend','fbx','usdz','stl']}
    meta['anim']={v:{f:(ROOT/'anim'/v/f'{id}.{f}').stat().st_size for f in ['webp','gif','webm']} for v in VIEWS}
    return meta

def main():
    p=argparse.ArgumentParser();p.add_argument('ids',nargs='*');p.add_argument('--scratch',type=Path,default=Path('/private/tmp/puffy-build'))
    p.add_argument('--site-only',action='store_true');p.add_argument('--stills-only',action='store_true')
    p.add_argument('--preserve-pages',nargs='+',default=[],help='Leave these existing icon pages untouched during site integration')
    args=p.parse_args()
    if set(args.ids)&set(args.preserve_pages):p.error('Cannot publish an icon while preserving its page')
    data=json.loads((ROOT/'data.json').read_text())
    for id in args.ids:
        work=args.scratch/id;manifest=json.loads((work/'build.json').read_text())
        if not args.site_only:
            stills(id);preview(id,manifest['meta']['title'])
            if not args.stills_only:animations(id,work,manifest)
        if not args.stills_only:
            entry=metadata(id,work);existing=next((i for i,x in enumerate(data['icons']) if x['id']==id),None)
            if existing is None:data['icons'].append(entry)
            else:data['icons'][existing]=entry
    if not args.stills_only:integrate(data,args.ids,preserve_pages=args.preserve_pages)

if __name__=='__main__':main()
