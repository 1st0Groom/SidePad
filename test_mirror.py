"""Exercise the video callback, including a burst with just one keyframe."""
from io import BytesIO
import subprocess
import threading
import time

from PIL import Image

import mirror as m


def stream(source, count):
    raw = subprocess.check_output([
        'ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', source,
        '-frames:v', str(count), '-c:v', 'libx264', '-preset', 'ultrafast',
        '-g', '300', '-sc_threshold', '0', '-tune', 'zerolatency', '-f', 'h264', '-',
    ])
    parser = m.av.CodecContext.create('h264', 'r')
    frames = [bytes(pkt) for pkt in parser.parse(raw) + parser.parse(b'')]
    assert len(frames) == count
    return frames


def wait_for(check):
    limit = time.monotonic() + 5
    while not check():
        assert time.monotonic() < limit, m.video_status()
        time.sleep(.01)


def send(frames):
    for data in frames:
        m.receive(0, data, len(data))


def final_is_blue():
    if not m.image:
        return False
    with Image.open(BytesIO(m.image)) as im:
        red, _, blue = im.getpixel((320, 180))
        return blue > 200 and red < 40


def main():
    # Fill the compressed queue before starting the consumer. Only the final
    # picture is blue, so a stale but valid JPEG cannot pass this check.
    frames = stream("color=red:size=640x360:rate=30,drawbox=color=blue:t=fill:enable='eq(n,89)'", 90)
    worker = threading.Thread(target=m.decode, daemon=True)
    producer = threading.Thread(target=send, args=(frames,), daemon=True)
    m.receive(4, None, 0)
    m.receive(2, b'1234', 4)
    assert m.pin and m.connected
    epoch = m.generation
    producer.start()
    wait_for(m.packets.full)
    worker.start()
    try:
        producer.join(5)
        assert not producer.is_alive() and m.generation == epoch
        wait_for(final_is_blue)
        assert m.decoded == 90 and not m.decode_errors and not m.encode_errors
        assert not m.pin and m.video_status()['state'] == 'live'
        print('Burst: all 90 pictures decoded, final blue picture displayed')
        with m.lock:
            m.last -= 10
            assert m.video_status()['state'] == 'stalled'
            m.last_packet -= 10
            assert m.video_status()['state'] == 'idle'
        m.receive(3, None, 0)
        assert not m.image and not m.connected and not m.decoded
        assert m.video_status()['state'] == 'waiting'
        m.receive(4, None, 0)
        for data in stream('testsrc2=size=1920x1080:rate=30', 12):
            before = m.sequence
            send([data])
            wait_for(lambda: m.sequence > before)
        assert m.decoded == 12
        with Image.open(BytesIO(m.image)) as im:
            assert im.size == (1920, 1080)
            im.verify()
        # Disconnect with more work in flight. An old JPEG must never return.
        send(frames)
        m.receive(3, None, 0)
        wait_for(m.packets.empty)
        assert not m.image and not m.connected
        print('Reconnect, 12 full-HD pictures and disconnect passed')
    finally:
        m.closing.set()
        worker.join(2)
        assert not worker.is_alive() and not m.image


if __name__ == '__main__':
    main()
