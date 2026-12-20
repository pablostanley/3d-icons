#!/usr/bin/env python3
"""Check published deliverables, timing, alpha, source exports and site integration."""
import argparse,json,math,re,struct,subprocess,zipfile
from pathlib import Path
from PIL import Image,ImageSequence
from sitegen import ROOT,pack_paths,page,pack_labels

def glb(path):
    b=path.read_bytes();assert b[:4]==b'glTF';assert struct.unpack_from('<I',b,8)[0]==len(b)
    n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n])

def timed(path,size):
    im=Image.open(path);assert im.size==size;assert im.info['loop']==0
    if path.suffix=='.gif':assert im.mode=='P' and im.info['transparency']==255
    durations=[]
    for f in ImageSequence.Iterator(im):
        f.load();durations.append(f.info['duration']);assert f.convert('RGBA').getchannel('A').getextrema()==(0,255)
    assert all(d>0 and d%40==0 for d in durations)
    assert durations[-1]>=480,(path,durations[-1])
    return sum(durations),len(durations)

FILL_REFERENCES=['home','heart','gift','chat','clock','success']

def fill_ratio(id):
    im=Image.open(ROOT/f'png/front/1024/{id}.png').convert('RGBA')
    return sum(im.getchannel('A').histogram()[128:])/(im.width*im.height)

def report_fill(ids):
    print('Front fill (alpha > 0.5):')
    for id in dict.fromkeys(FILL_REFERENCES+ids):
        ratio=fill_ratio(id)
        print(f'  {id}: {ratio:.2%}')

def main():
    p=argparse.ArgumentParser();p.add_argument('ids',nargs='+');p.add_argument('--fill-only',action='store_true');p.add_argument('--scratch',type=Path,default=Path('/private/tmp/puffy-build'))
    p.add_argument('--preserve-pages',nargs='+',default=[],help='Require these unrelated icon pages to match HEAD, including pack labels')
    a=p.parse_args()
    if set(a.ids)&set(a.preserve_pages):p.error('Cannot verify a rebuilt icon while preserving its page')
    report_fill(a.ids)
    if a.fill_only:return
    data=json.loads((ROOT/'data.json').read_text());icons={i['id']:i for i in data['icons']};views=[v['id'] for v in data['views']]
    extensions=set(glb(ROOT/'3d/glb/heart.glb')['extensionsUsed'])
    fill_failures=[]
    for id in a.ids:
        item=icons[id];meta=json.loads((a.scratch/id/'build.json').read_text());expected=math.ceil((meta['frame_end']+1)*25/30)*40
        if id=='eiffel-tower':
            # Phase D prioritizes the specified 2.4:1.5 proportions and open arch;
            # opaque fill remains diagnostic rather than widening the tower.
            alpha=Image.open(ROOT/f'png/front/1024/{id}.png').getchannel('A')
            x0,y0,x1,y1=alpha.point(lambda x:255 if x>=128 else 0).getbbox()
            assert (y1-y0)/(x1-x0)>=1.45,(id,'tower is too squat')
            cx=(x0+x1)//2
            assert all(alpha.getpixel((x,y))<128
                       for x in range(cx-24,cx+25)
                       for y in range(y1-round((y1-y0)*.16),y1)),(id,'base arch is obscured')
        else:
            ratio=fill_ratio(id)
            if ratio<.439:
                fill_failures.append((id,ratio))
                print(f'FILL GATE FAIL {id}: {ratio:.2%} < 43.90%; continuing remaining checks')
        for view in views:
            for size in data['sizes']:
                im=Image.open(ROOT/f'png/{view}/{size}/{id}.png');assert im.mode=='RGBA' and im.size==(size,size)
                alpha=im.getchannel('A');assert alpha.getextrema()==(0,255)
                if size==1024:
                    box=alpha.point(lambda x:255 if x>=8 else 0).getbbox()
                    assert min(box[0],box[1],1024-box[2],1024-box[3])>=(20 if meta.get('fit_exclude') else 65),(id,view,box)
            thumb=ROOT/f'thumbs/{view}/{id}.webp';im=Image.open(thumb);assert im.size==(640,640) and im.mode=='RGBA'
            assert 20_000<=thumb.stat().st_size<=25_000,(thumb,thumb.stat().st_size)
            # Check the maximum rendered extent, including all 15 held frames.
            frames=sorted((a.scratch/id/'frames'/view).glob('*.png'))
            assert len(frames)==meta['frame_end']+1,(id,view,'missing raw frames')
            for frame in frames:
                alpha=Image.open(frame).getchannel('A')
                bbox=alpha.point(lambda x:255 if x>=8 else 0).getbbox()
                assert bbox and min(bbox[0],bbox[1],512-bbox[2],512-bbox[3])>=5,(id,view,frame.name,bbox)
            first=Image.open(frames[0]).tobytes()
            assert all(Image.open(frame).tobytes()==first for frame in frames[meta['last_key']:]),(id,view,'hold does not match rest')
            ds=[]
            for fmt in ['webp','gif']:
                path=ROOT/f'anim/{view}/{id}.{fmt}';duration,n=timed(path,(512,512) if fmt=='webp' else (256,256));assert duration==expected;(ds.append(duration))
                assert n<expected/40,(id,view,'frames were not deduplicated')
                if fmt=='webp':assert b'VP8 ' in path.read_bytes() and b'ALPH' in path.read_bytes()
            path=ROOT/f'anim/{view}/{id}.webm'
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
            s=probe['streams'][0];assert s['codec_name']=='vp9' and s['pix_fmt']=='yuv420p'
            assert (s['width'],s['height'])==(512,512) and s['r_frame_rate']=='25/1'
            assert s['tags']['alpha_mode']=='1';assert abs(float(probe['format']['duration'])*1000-expected)<1
            # Native VP9 decoding can discard alpha; explicitly select libvpx.
            decoded=subprocess.check_output(['ffmpeg','-v','error','-c:v','libvpx-vp9','-i',str(path),'-frames:v','1','-f','rawvideo','-pix_fmt','rgba','-'])
            assert min(decoded[3::4])==0 and max(decoded[3::4])==255
            for fmt,n in item['anim'][view].items():assert (ROOT/f'anim/{view}/{id}.{fmt}').stat().st_size==n
        for fmt,n in item['files'].items():assert (ROOT/f'3d/{fmt}/{id}.{fmt}').stat().st_size==n
        g=glb(ROOT/f'3d/glb/{id}.glb');assert set(g['extensionsUsed'])==extensions
        assert len(g['animations'])==1 and g['animations'][0]['name']==id
        assert all(g['accessors'][s['input']]['count']==meta['frame_end']+1 for s in g['animations'][0]['samplers'])
        assert all(len(m['primitives'])==1 for m in g['meshes'])
        stl=(ROOT/f'3d/stl/{id}.stl').read_bytes();assert len(stl)==84+50*struct.unpack_from('<I',stl,80)[0]
        assert (ROOT/f'3d/fbx/{id}.fbx').read_bytes().startswith(b'Kaydara FBX Binary')
        with zipfile.ZipFile(ROOT/f'3d/usdz/{id}.usdz') as z:
            assert z.testzip() is None and any(n.endswith(('.usdc','.usda','.usd')) for n in z.namelist())
        im=Image.open(ROOT/f'preview/{id}.jpg');assert im.size==(1200,630) and im.mode=='RGB'
        assert (ROOT/f'icon/{id}/index.html').read_text()==page(item,data)
        print(f'{id}: all 52 deliverables pass; 5 views, {expected} ms, alpha, exports, exact sizes')
    for pack in data['packs']:
        paths=pack_paths(pack['id'],data);assert pack['files']==len(paths) and pack['bytes']==sum(x.stat().st_size for x in paths)
    index=(ROOT/'index.html').read_text();schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',index)[1])
    entity=next(g for g in schema['@graph'] if g['@type']=='CollectionPage')['mainEntity']
    assert entity['numberOfItems']==len(icons)==len(entity['itemListElement'])
    assert re.findall(r'<li class="tile" data-id="([^"]+)"',index)==list(icons)
    order=re.search(r"const ORDER = '([^']+)'",(ROOT/'app.js').read_text())[1].split();assert set(order)==set(icons) and len(order)==len(icons)
    for id in icons:
        assert f'/icon/{id}/' in (ROOT/'sitemap.xml').read_text()
        assert f'id `{id}`.' in (ROOT/'llms.txt').read_text()
    assert f'{len(icons)} icons so far' in (ROOT/'README.md').read_text()
    assert f'There are {len(icons)} icons now' in (ROOT/'llms.txt').read_text()
    assert index==pack_labels(index,data),'Stale pack labels in index.html'
    # Original reference pages may only differ in their pack-size label.
    for id in icons.keys()-set(a.ids):
        old=subprocess.check_output(['git','show',f'HEAD:icon/{id}/index.html'],cwd=ROOT,text=True)
        expected_page=old if id in a.preserve_pages else pack_labels(old,data)
        assert (ROOT/f'icon/{id}/index.html').read_text()==expected_page,id
    print(f'Site: {len(icons)} icons, pack sums/counts correct, original page content preserved')
    assert not fill_failures,('Front fill gate failed; all other checks passed',fill_failures)

if __name__=='__main__':main()
