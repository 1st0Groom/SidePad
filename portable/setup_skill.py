"""Register the portable executable without copying it or enabling autostart."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import tempfile

def executable():
    name=ctypes.create_unicode_buffer(32768)
    if not ctypes.windll.kernel32.GetModuleFileNameW(None,name,len(name)):
        raise ctypes.WinError()
    return Path(name.value).resolve()

def register(exe,home,source):
    target=home/'skills'/'sidepad'
    config=target/'scripts'/'receiver.json'
    if target.exists() and (not config.is_file() or json.loads(config.read_text('utf-8')).get('owner')!='sidepad-portable'):
        raise FileExistsError('Another sidepad skill exists. Back it up first.')
    target.mkdir(parents=True,exist_ok=True)
    paths=('assets/sidepad.png','SKILL.md','agents/openai.yaml','scripts/launch.ps1')
    with exe.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    data=dict(owner='sidepad-portable',executable=str(exe),sha256=digest)
    for path in (*paths,'scripts/receiver.json'):
        dst=target/path
        dst.parent.mkdir(exist_ok=True)
        blob=json.dumps(data,ensure_ascii=False).encode() if dst==config else (source/path).read_bytes()
        with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as tmp:
            tmp.write(blob)
        os.replace(tmp.name,dst)
    return target

if __name__=='__main__':
    home=Path(os.environ.get('CODEX_HOME') or Path.home()/'.codex')
    try:
        path=register(executable(),home,Path(__file__).parent/'sidepad')
        msg='스킬 등록 완료\nChatGPT Work의 새 대화에서 “사이드패드 켜줘”라고 요청하세요.\n\n'+str(path)
    except Exception as exc:
        msg='스킬 등록 실패\n'+str(exc)
    ctypes.windll.user32.MessageBoxW(None,msg,'SidePad',0)
