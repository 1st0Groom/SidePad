"""SidePad. The AirPlay receiver and HTTP server share one process."""
import ctypes
from fractions import Fraction
import json
import os
import signal
from pathlib import Path
import queue
import secrets
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
if sys.platform == 'win32':
    sys.path.insert(0,str(ROOT/'packages'))
ICON = ROOT / ('sidepad/assets/sidepad.png' if sys.platform == 'win32' else 'docs/sidepad.png')
import av

HOST = '127.0.0.1:18792'
SESSION_CODE = str(1000+secrets.randbelow(9000))
def lan_address():
    if len(sys.argv)>1 and sys.argv[1]:
        return socket.inet_ntoa(socket.inet_aton(sys.argv[1]))
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
        s.connect(('192.0.2.1',9))
        return s.getsockname()[0]
packets = queue.Queue(maxsize=14)
lock = threading.Lock()
generation = 0
image = b''
sequence = 0
pin = ''
expiry = 0
connected = False
last = 0
last_packet = 0
decoded = 0
decode_errors = 0
encode_errors = 0
pending = None
available = threading.Condition(lock)
closing = threading.Event()
Callback = ctypes.CFUNCTYPE(None,ctypes.c_int,ctypes.c_void_p,ctypes.c_int)


def ingest(kind,data):
    global generation,image,pin,expiry,connected,last,last_packet,pending
    global decoded,decode_errors,encode_errors
    if kind in (0,1):
        if not data or len(data)>12000000:
            return
        with lock:
            epoch=generation
            last_packet=time.monotonic()
        # Interframes need earlier packets, including the original codec headers.
        # Backpressure the TCP reader without holding the session lock.
        while not closing.is_set():
            try:
                packets.put((epoch,kind,data),timeout=.1)
                return
            except queue.Full:
                with lock:
                    if epoch!=generation:
                        return
        return
    with lock:
        if kind==2:
            value=data.decode('ascii','ignore')
            if value.isdigit() and len(value)<=8:
                pin=value
                expiry=time.monotonic()+90
        elif kind==3:
            generation+=1
            image=b''
            pin=''
            last=last_packet=0
            decoded=decode_errors=encode_errors=0
            pending=None
            connected=False
        elif kind==4:
            connected=True


@Callback
def receive(kind,ptr,n):
    if not closing.is_set() and 0<=n<=12000000:
        ingest(kind,ctypes.string_at(ptr,n) if ptr and n else b'')


def decode():
    global decoded,decode_errors,pending
    decoder=current=None
    renderer=threading.Thread(target=render,daemon=True)
    renderer.start()
    try:
        while not closing.is_set():
            try:
                epoch,codec,raw=packets.get(timeout=.4)
            except queue.Empty:
                if current and current[0]!=generation:
                    current=decoder=None
                continue
            if epoch!=generation:
                continue
            try:
                if current!=(epoch,codec):
                    decoder=av.CodecContext.create('hevc' if codec else 'h264','r')
                    decoder.thread_count=1
                    current=(epoch,codec)
                for frame in decoder.decode(av.Packet(raw)):
                    if frame.width*frame.height>10000000:
                        continue
                    # A decoded picture is independent for display. Keep only
                    # the newest one while the JPEG encoder is busy.
                    with available:
                        if epoch==generation:
                            decoded+=1
                            pending=(epoch,frame)
                            available.notify()
            except Exception as exc:
                with lock:
                    if epoch==generation:
                        decode_errors+=1
                        if decode_errors==1:
                            print('Decoder:',type(exc).__name__,flush=True)
    finally:
        with available:
            available.notify_all()
        renderer.join(1)


def render():
    global image,sequence,pin,last,pending,encode_errors
    encoder=None
    config=None
    while not closing.is_set():
        with available:
            available.wait_for(lambda: pending is not None or closing.is_set(),timeout=.4)
            if pending is None or closing.is_set():
                if config and config[0]!=generation:
                    encoder=config=None
                continue
            (epoch,frame),pending=pending,None
        try:
            if config!=(epoch,frame.width,frame.height):
                encoder=av.CodecContext.create('mjpeg','w')
                encoder.width,encoder.height=frame.width,frame.height
                encoder.pix_fmt='yuvj444p'
                encoder.time_base=Fraction(1,30)
                encoder.qmin=2
                encoder.qmax=4
                encoder.thread_count=3
                config=(epoch,frame.width,frame.height)
            frame=frame.reformat(format='yuvj444p')
            frame.pts=None
            for jpg in encoder.encode(frame):
                with lock:
                    if epoch==generation:
                        image=bytes(jpg)
                        sequence+=1
                        last=time.monotonic()
                        pin=''
        except Exception as exc:
            # An output conversion failure must never reset the video decoder.
            encoder=config=None
            with lock:
                if epoch==generation:
                    encode_errors+=1
                    if encode_errors==1:
                        print('Encoder:',type(exc).__name__,flush=True)
        finally:
            frame=None


def video_status():
    # Called under lock. An unchanged screen can legitimately stop sending video.
    now=time.monotonic()
    age=round(now-last,1) if last else None
    packet_age=round(now-last_packet,1) if last_packet else None
    if age is not None and age<=4:
        state='live'
    elif packet_age is not None and packet_age<=4 and (image or decode_errors or encode_errors):
        state='stalled'
    elif image:
        state='idle'
    else:
        state='waiting'
    return dict(connected=connected,state=state,age=age,packet_age=packet_age,
                sequence=sequence,decoded=decoded,decode_errors=decode_errors,
                encode_errors=encode_errors)


class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'

    def log_message(self,*args):
        pass

    def reply(self,code,body=b'',mime='application/json',seq=None):
        self.send_response(code)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Content-Security-Policy',"default-src 'none'; connect-src 'self'; img-src 'self' blob:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        if seq is not None:
            self.send_header('X-Frame',str(seq))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def authorized(self):
        return (self.headers.get('Host')==HOST and self.headers.get('X-SidePad')=='1'
            and self.headers.get('Sec-Fetch-Site','same-origin')=='same-origin')

    def do_GET(self):
        if self.headers.get('Host')!=HOST:
            return self.reply(403)
        if self.path=='/sidepad.png':
            return self.reply(200,ICON.read_bytes(),'image/png')
        if self.path=='/':
            return self.reply(200,(ROOT/'mirror.html').read_bytes(),'text/html; charset=utf-8')
        if not self.authorized():
            return self.reply(403)
        if self.path=='/health':
            with lock:
                status=video_status()
            status.update(app='SidePad',ready=not closing.is_set(),
                          streaming=status['state']=='live',version='0.2.0')
            return self.reply(200,json.dumps(status).encode())
        if self.path.startswith('/frame?'):
            with lock:
                seq,jpg=sequence,image
                status=video_status()
                status['pin']='' if jpg else SESSION_CODE
            if jpg and self.path!='/frame?'+str(seq):
                return self.reply(200,jpg,'image/jpeg',seq)
            return self.reply(200,json.dumps(status).encode())
        self.reply(404)

    def do_POST(self):
        if self.path!='/quit' or not self.authorized() or self.headers.get('Origin')!='http://'+HOST:
            return self.reply(403)
        self.reply(204)
        closing.set()


def state_dir():
    if sys.platform == 'darwin':
        return Path.home() / 'Library/Application Support/SidePad'
    base = os.environ.get('XDG_STATE_HOME') or Path.home() / '.local/state'
    return Path(base).resolve() / 'sidepad'


def load_receiver():
    if sys.platform in ('linux', 'darwin'):
        # Keep the receiver identity across restarts, separate from the session PIN.
        state = state_dir()
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        identity = state / 'device-id'
        if not identity.exists():
            device_id = '02:' + secrets.token_bytes(5).hex(':').upper()
            identity.write_text(device_id, encoding='ascii')
        os.environ['SIDEPAD_DEVICE_ID'] = identity.read_text(encoding='ascii').strip()
        os.environ['SIDEPAD_KEYFILE'] = str(state / 'receiver.key')
        library = 'macos/libsidepad.dylib' if sys.platform == 'darwin' else 'linux/libsidepad.so'
        return ctypes.CDLL(str(ROOT / 'build' / library))

    k=ctypes.windll.kernel32
    k.GetModuleHandleW.restype=ctypes.c_void_p
    return ctypes.CDLL('',handle=k.GetModuleHandleW(None))


def main(on_ready=None):
    LAN=lan_address()
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as probe:
        probe.bind((LAN,0))
    if sys.platform in ('linux', 'darwin'):
        os.umask(0o077)
        signal.signal(signal.SIGTERM, lambda *_: closing.set())
        signal.signal(signal.SIGINT, lambda *_: closing.set())
    with ThreadingHTTPServer(('127.0.0.1',18792),Handler) as server:
        lib = load_receiver()
        lib.pad_start.argtypes = [Callback, ctypes.c_char_p, ctypes.c_int]
        lib.pad_stop.restype = None
        server.timeout=.4
        worker=threading.Thread(target=decode,daemon=True)
        worker.start()
        try:
            if not lib.pad_start(receive,LAN.encode(),int(SESSION_CODE)):
                raise RuntimeError('AirPlay startup failed')
            print('SidePad ready',HOST,LAN,flush=True)
            if on_ready:
                on_ready()
            while not closing.is_set():
                server.handle_request()
        finally:
            closing.set()
            lib.pad_stop()
            worker.join(2)


if __name__=='__main__':
    main()
