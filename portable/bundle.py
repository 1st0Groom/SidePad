from pathlib import Path
import sys,struct,zipfile,io,ctypes as c,hashlib
root=Path(__file__).resolve().parents[1]
dest=root/'portable'/'generated'
dest.mkdir(exist_ok=True)
py=Path(sys.base_prefix)
assert sys.version_info[:2]==(3,13)
files={}
def add(path,name=None):
    files[name or path.name]=path.read_bytes()
std=io.BytesIO()
with zipfile.ZipFile(std,'w',zipfile.ZIP_STORED) as z:
    for p in sorted((py/'Lib').rglob('*.py')):
        rel=p.relative_to(py/'Lib')
        if not set(rel.parts)&{'site-packages','test','tests','turtledemo','ensurepip','idlelib','tkinter','venv','lib2to3','__pycache__'}:
            z.writestr(rel.as_posix(),p.read_bytes())
files['python313.zip']=std.getvalue()
files['python313._pth']=b'python313.zip\n.\n'
for name in ['python313.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll']:
    add(py/name)
for name in ['_asyncio','_bz2','_ctypes','_decimal','_hashlib','_lzma','_multiprocessing','_overlapped','_queue','_socket','_ssl','_uuid','select','unicodedata','pyexpat']:
    add(py/'DLLs'/(name+'.pyd'))
for name in ['libffi-8.dll','libcrypto-3.dll','libssl-3.dll','zlib1.dll']:
    add(py/'DLLs'/name)
add(root/'deps/Library/bin/libcrypto-3-x64.dll')
for folder in ['av','av.libs']:
    for p in sorted((root/'packages'/folder).rglob('*')):
        if p.suffix in ['.py','.dll','.pyd']:
            add(p,p.relative_to(root/'packages').as_posix())
for name in ['mirror.py','mirror.html']:
    add(root/name)
add(root/'portable'/'setup_skill.py')
add(root/'portable'/'entry.py')
for p in sorted((root/'distribution/sidepad').rglob('*')):
    if p.is_file() and p.suffix in ['.md','.png','.ps1','.yaml']:
        add(p,p.relative_to(root/'distribution').as_posix())
data=bytearray()
for name,content in files.items():
    path=name.encode('ascii')
    data+=struct.pack('<II',len(path),len(content))+path+content
api=c.WinDLL('cabinet',use_last_error=True)
ctx=c.c_void_p()
assert api.CreateCompressor(4,None,c.byref(ctx))
raw=bytes(data)
size=c.c_size_t()
api.Compress(ctx,raw,len(raw),None,0,c.byref(size))
buf=c.create_string_buffer(size.value)
assert api.Compress(ctx,raw,len(raw),buf,len(buf),c.byref(size))
api.CloseCompressor(ctx)
blob=hashlib.sha256(raw).hexdigest()[:16].encode()+struct.pack('<I',len(raw))+buf.raw[:size.value]
(dest/'payload.bin').write_bytes(blob)
(dest/'bundle.rc').write_text('1 ICON "'+(root/'portable/sidepad.ico').as_posix()+'"\n101 RCDATA "'+(dest/'payload.bin').as_posix()+'"\n',encoding='utf-8')
print(len(files),'files',len(raw),'->',len(blob))
