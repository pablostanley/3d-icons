"""Idempotent static-site generation from data.json, preserving legacy page markup."""
import html,json,math,re
from pathlib import Path
from string import Template
ROOT=Path(__file__).resolve().parents[1]
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'
BASE='https://3d-icons.pablostanley.com'
PERSON={'@type':'Person','@id':'#pablo','name':'Pablo Stanley','sameAs':['https://pablostanley.substack.com/','https://x.com/pablostanley']}
FORMATS={'glb':('GLB','Websites','model/gltf-binary'),'blend':('Blender','Change anything','application/x-blender'),'fbx':('FBX','Other 3D apps','application/octet-stream'),'usdz':('USDZ','iPhone and iPad','model/vnd.usdz+zip'),'stl':('STL','3D printing','model/stl')}
ANIM={'webp':('WebP','Best for sites'),'gif':('GIF','Works anywhere'),'webm':('WebM','Video, not Safari')}
SVG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v10.5m-4.7-4.5 4.7 4.7 4.7-4.7M5.5 19.500h13"/></svg>'

def compact(o):return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def size(n):
    if n<1_000_000:return f'{math.floor(n/1000+.5)} KB'
    return f'{math.floor(n/100_000+.5)/10:g} MB' if n<10_000_000 else f'{math.floor(n/1_000_000+.5)} MB'

def page(icon,data):
    id=icon['id'];name=icon['title']+' 3D icon';alt=f"{name}: {icon['look']}";description=alt+'. '+icon['move']
    images=[]
    for v in data['views']:
        images.append({'@type':'ImageObject','contentUrl':f"../../png/{v['id']}/1024/{id}.png",'thumbnailUrl':f"../../png/{v['id']}/256/{id}.png",'width':1024,'height':1024,'encodingFormat':'image/png','name':f"{name}, {v['title']}",'caption':alt,'license':LICENSE,'acquireLicensePage':f'../../icon/{id}/','creditText':'Pablo Stanley','creator':PERSON,'copyrightNotice':'Public domain (CC0)'})
    enc=[{'@type':'MediaObject','contentUrl':f'../../3d/{f}/{id}.{f}','encodingFormat':FORMATS[f][2],'contentSize':size(n)} for f,n in icon['files'].items()]
    structured={'@context':'https://schema.org','@graph':[{'@type':'3DModel','name':name,'description':description,'url':f'../../icon/{id}/','keywords':', '.join([icon['title'].lower()]+icon['tags'].split()),'license':LICENSE,'isAccessibleForFree':True,'creator':PERSON,'image':images,'encoding':enc},{'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Puffy 3D icons','item':'../../'},{'@type':'ListItem','position':2,'name':icon['title']}]}]}
    def row(path,download,title,note,n):
        return f'<li><a href="../../{path}" download="{download}"><b>{title}</b><span>{note}</span><small>{size(n)}</small>{SVG}</a></li>'
    values={k:html.escape(icon[k],quote=True) for k in ['id','title','look','move']}
    values.update(lower_title=html.escape(icon['title'].lower()),structured=compact(structured),pack_size=size(data['packs'][0]['bytes']),
        anim_files=''.join(row(f'anim/right/{id}.{f}',f'{id}-3-4-right.{f}',*ANIM[f],n) for f,n in icon['anim']['right'].items()),
        model_files=''.join(row(f'3d/{f}/{id}.{f}',f'{id}.{f}',*FORMATS[f][:2],n) for f,n in icon['files'].items()))
    return Template((ROOT/'tools/templates/icon.html').read_text()).substitute(values)

def pack_paths(pack,data):
    ids=[i['id'] for i in data['icons']];views=[v['id'] for v in data['views']]
    mapping={'front':'front','3-4-left':'left','3-4-right':'right','isometric-left':'iso-left','isometric-right':'iso-right'}
    if pack in mapping:views=[mapping[pack]]
    paths=[]
    if pack in mapping or pack in ['everything','all-png']:
        paths.extend(ROOT/'png'/v/str(s)/f'{id}.png' for id in ids for v in views for s in data['sizes'])
    if pack in ['everything','animated']:
        paths.extend(ROOT/'anim'/v/f'{id}.{f}' for id in ids for v in views for f in ANIM)
    if pack in ['everything','3d']:
        paths.extend(ROOT/'3d'/f/f'{id}.{f}' for id in ids for f in FORMATS)
    return paths

def update_packs(data):
    # tools/zips.py records the real download sizes; keep them while the contents match.
    for p in data['packs']:
        paths=pack_paths(p['id'],data);zipped=ROOT/p['file']
        p['files']=len(paths)
        if zipped.exists():p['bytes']=zipped.stat().st_size

def pack_labels(text,data):
    # Only rewrite labels on links to packs; don't touch any icon metadata.
    for p in data['packs']:
        # "Everything" goes through Gumroad (name a price, or $0), the smaller packs are direct zips.
        href=r'https://pablostanley\.gumroad\.com/l/puffy-3d-icons' if p['id']=='everything' else r'(?:\.\./\.\./)?'+re.escape(p['file'])
        pat=r'(<a\b[^>]*href="'+href+r'"[^>]*>.*?<small>)(.*?)(</small>)'
        def sub(m):
            label=f"{p['files']:,} files, {size(p['bytes'])}" if 'files,' in m[2] else size(p['bytes'])
            return m[1]+label+m[3]
        text=re.sub(pat,sub,text,flags=re.S)
    return text

def integrate(data,new_ids=(),preserve_pages=()):
    update_packs(data)
    (ROOT/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    count=len(data['icons']);ids=[i['id'] for i in data['icons']]
    app_path=ROOT/'app.js';app=app_path.read_text();m=re.search(r"const ORDER = '([^']+)'",app)
    order=[id for id in m[1].split() if id in ids]+[id for id in ids if id not in m[1].split()]
    # Related icons sit together even when they are published in separate batches.
    for anchor,group in [('shield',['success','failure','empty']),('chat',['meeting']),('mail',['send']),('clock',['coffee']),('play',['arcade']),('calendar',['event'])]:
        present=[id for id in group if id in ids]
        order=[id for id in order if id not in present]
        at=order.index(anchor)+1
        order[at:at]=present
    changed=' '.join(order)!=m[1]
    if changed:
        app=app[:m.start(1)]+' '.join(order)+app[m.end(1):];app_path.write_text(app)
    path=ROOT/'index.html';index=path.read_text()
    pattern=r'(<script type="application/ld\+json">)(.*?)(</script>)'
    m=re.search(pattern,index);schema=json.loads(m[2])
    collection=next(g for g in schema['@graph'] if g['@type']=='CollectionPage')['mainEntity']
    collection['numberOfItems']=count
    collection['itemListElement']=[{'@type':'ListItem','position':n+1,'url':f"icon/{i['id']}/",'name':i['title']+' 3D icon'} for n,i in enumerate(data['icons'])]
    index=index[:m.start(2)]+compact(schema)+index[m.end(2):]
    tile=Template((ROOT/'tools/templates/tile.html').read_text())
    wall=''.join(tile.substitute({k:html.escape(i[k],quote=True) for k in ['id','title','look']}) for i in data['icons'])
    index=re.sub(r'(?<=<!-- wall: made by seo.py, app.js replaces it -->).*?(?=<!-- /wall -->)',lambda m:wall,index,flags=re.S)
    # Support the legacy marker verbatim, even if its explanatory text changes.
    index=re.sub(r'(<ul class="wall" id="wall"><!--.*?-->).*?(<!-- /wall -->)',lambda m:m[1]+wall+m[2],index,flags=re.S)
    index=pack_labels(index,data)
    if changed:
        import zlib
        version=f'{zlib.crc32(app.encode()):08x}'
        index=re.sub(r'(src="app\.js\?v=)[^"]+',lambda m:m[1]+version,index)
    path.write_text(index)
    for i in data['icons']:
        if i['id'] in preserve_pages:continue
        p=ROOT/'icon'/i['id']/'index.html';p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(page(i,data) if i['id'] in new_ids or not p.exists() else pack_labels(p.read_text(),data))
    p=ROOT/'README.md';p.write_text(re.sub(r'\d+ icons so far',f'{count} icons so far',p.read_text()))
    p=ROOT/'llms.txt';s=p.read_text();s=re.sub(r'There are \d+ icons now',f'There are {count} icons now',s)
    lines=[]
    for i in data['icons']:
        look=i['look'][0].upper()+i['look'][1:]
        lines.append(f"- [{i['title']}](icon/{i['id']}/): id `{i['id']}`. {look}. {i['move']} Good for: {', '.join(i['tags'].split())}.")
    s=re.sub(r'- \[Home\]\(icon/home/\):.*?(?=\n\n## Packs)',lambda m:'\n'.join(lines),s,flags=re.S)
    s=re.sub(r'(## Packs\n\n).*?(?=\n\n## More)',lambda m:m[1]+'\n'.join(f"- [{p['title']}]({p['file']}): {p['files']:,} files, {size(p['bytes'])}" for p in data['packs']),s,flags=re.S);p.write_text(s)
    urls=[BASE+'/']+[f'{BASE}/icon/{id}/' for id in ids]
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc></url>\n' for u in urls)+'</urlset>\n')
