"""Portable entry point. Never log a screen, pairing code or environment."""
from pathlib import Path
import sys,traceback
root=Path(__file__).resolve().parent

def check():
    import ctypes,threading,http.client,json
    import mirror as m
    ip=m.lan_address()
    assert Path(m.av.__file__).is_relative_to(root)
    assert Path(sys.base_prefix).resolve()==root
    assert m.av.CodecContext.create('h264','r')
    assert m.av.CodecContext.create('mjpeg','w')
    dll=ctypes.CDLL(str(root/'libcrypto-3-x64.dll'))
    k=ctypes.windll.kernel32
    k.GetModuleHandleW.restype=ctypes.c_void_p
    assert ctypes.CDLL('',handle=k.GetModuleHandleW(None)).pad_start
    with m.ThreadingHTTPServer(('127.0.0.1',0),m.Handler) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            client=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=4)
            client.request('GET','/health',headers={'Host':m.HOST,'X-PadView':'1'})
            assert json.loads(client.getresponse().read())['ready']
            client.request('GET','/',headers={'Host':m.HOST})
            assert b'PadView' in client.getresponse().read()
            client.close()
        finally:
            server.shutdown()
            thread.join()
    (root.parent/'self-test.txt').write_text('OK '+ip+' '+m.av.__version__+' '+root.name)

try:
    mode=sys.argv.pop()
    if mode=='test':
        check()
    elif mode=='setup':
        import runpy
        runpy.run_path(str(root/'setup_skill.py'),run_name='__main__')
    else:
        import mirror
        mirror.main()
except Exception:
    (root.parent/'startup-error.txt').write_text(traceback.format_exc(),encoding='utf-8')
    raise
