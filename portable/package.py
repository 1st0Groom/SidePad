from pathlib import Path
import hashlib,sys,zipfile,tarfile
sys.path.insert(0,'packages')
import zstandard
d=Path('distribution')
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sources():
    for p in Path('native').rglob('*'):
        if p.is_file() and not set(p.parts)&{'.git','.github','fuzz','__pycache__','test','tests','scripts'}:
            yield p
    for p in ['licenses/FFmpeg-sources.md','portable/sidepad.ico','portable/package.py','Build-Portable.cmd','mirror.py','mirror.html','test_mirror.py','portable/BUILD.md','portable/bundle.py','portable/entry.py','portable/setup_skill.py','distribution/Setup-Skill.cmd','distribution/시작하기.txt']:
        yield Path(p)
    for p in (d/'sidepad').rglob('*'):
        if p.suffix in ('.yaml','.md','.png','.ps1'):yield p
args=dict(compression=zipfile.ZIP_DEFLATED,compresslevel=6)
with zipfile.ZipFile(d/'SidePad-Source.zip','w',**args) as z:
    for p in sources():z.write(p,p.as_posix())
licenses=d/'licenses'
licenses.mkdir(exist_ok=True)
for file,short in [('native/LICENSE','GPL-3.0.txt'),('native/NOTICE','AirScreen.txt'),('native/third_party/libplist/COPYING.LESSER','libplist.txt'),('native/third_party/uxplay/lib/llhttp/LICENSE-MIT','llhttp.txt'),(Path(sys.base_prefix)/'LICENSE.txt','Python.txt'),('packages/av-19.1.0.dist-info/licenses/LICENSE.txt','PyAV.txt'),('packages/av-19.1.0.dist-info/licenses/AUTHORS.rst','PyAV-Authors.rst'),('portable/BUILD.md','BUILD.md'),('licenses/FFmpeg-sources.md','FFmpeg-sources.md')]:
    (licenses/short).write_bytes(Path(file).read_bytes())
with zipfile.ZipFile('ssl.conda') as pkg:
    with zstandard.ZstdDecompressor().stream_reader(pkg.open(next(n for n in pkg.namelist() if n.startswith('info-')))) as f:
        with tarfile.open(fileobj=f,mode='r|') as t:
            for m in t:
                if m.name=='info/licenses/LICENSE.txt':
                    (licenses/'OpenSSL.txt').write_bytes(t.extractfile(m).read())
                    break
if not (licenses/'OpenSSL.txt').is_file():
    raise FileNotFoundError('OpenSSL notice missing from package')
files=[d/n for n in ('SidePad.exe','Setup-Skill.cmd','시작하기.txt','SidePad-Source.zip')]
files+=list(licenses.iterdir())+[p for p in (d/'sidepad').rglob('*') if p.suffix in ('.md','.png','.ps1','.yaml')]
(d/'SHA256SUMS.txt').write_text(''.join(f'{digest(p)}  {p.relative_to(d).as_posix()}\n' for p in files),encoding='utf-8')
archive=Path('SidePad-0.2.1-Windows-x64.zip')
with zipfile.ZipFile(archive,'w',**args) as z:
    for p in files+[d/'SHA256SUMS.txt']:z.write(p,'SidePad/'+p.relative_to(d).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert not any(n.endswith(('.log','.key','receiver.json')) for n in z.namelist())
    assert hashlib.sha256(z.read('SidePad/SidePad.exe')).hexdigest()==digest(d/'SidePad.exe')
    print(len(z.namelist()),'files',archive.stat().st_size,'bytes',digest(archive))
