"""Test native callback ABI, H.264 decoding, JPEG output and disconnect."""
import mirror as m
import threading,subprocess,time,ctypes
from io import BytesIO
from PIL import Image
raw=subprocess.check_output(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=1920x1080:rate=30','-frames:v','12','-c:v','libx264','-preset','ultrafast','-tune','zerolatency','-f','h264','pipe:1'])
t=threading.Thread(target=m.decode,daemon=True)
t.start()
m.receive(4,None,0)
m.receive(2,b'1234',4)
assert m.pin and m.connected
parser=m.av.CodecContext.create('h264','r')
for pkt in parser.parse(raw)+parser.parse(b''):
    m.receive(0,bytes(pkt),pkt.size)
for _ in range(60):
    if m.sequence>=12:break
    time.sleep(.05)
print('Frames:',m.sequence,'JPEG bytes:',len(m.image))
assert m.sequence==12 and not m.pin
with Image.open(BytesIO(m.image)) as im:
    assert im.size==(1920,1080)
    im.verify()
m.receive(3,None,0)
assert not m.image and not m.connected
m.closing.set()
t.join()
