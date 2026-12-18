import json,hashlib,zipfile,pathlib
root=pathlib.Path('dist')
source=json.load(open('phrases.json'))
assert len(source)==101
result=json.load(open('catalog.json'))
assert len(result)==1
import urllib.request
first=result[0]
url='https://github.com/michkomisha-ai/polski-na-glos-audio/releases/download/'+first[6]+'/'+first[4]+'.mp3'
raw=urllib.request.urlopen(url,timeout=90).read()
assert hashlib.sha256(raw).hexdigest()==first[4]
with zipfile.ZipFile('audio.zip','w') as archive:
    archive.writestr(first[4]+".mp3",raw)
    for i,(name,rows,group) in enumerate(source):
        p=json.loads((root/f'{i:03}.json').read_text())
        assert p[:3]==[name,rows,group] and len(rows)==25 and len(p[3])==50
        f=root/(p[4]+'.mp3')
        assert f.stat().st_size==p[5] and hashlib.sha256(f.read_bytes()).hexdigest()==p[4]
        archive.write(f,f.name)
        result.append(p)
assert len({r.split('|')[0] for p in result for r in p[1]})==2550
pathlib.Path('catalog.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')))
