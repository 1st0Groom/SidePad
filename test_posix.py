"""Exercise Linux and macOS receiver startup, the native video bridge and the local viewer."""
import ctypes
import http.client
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

import mirror


def request(path, method="GET", headers=None, expected=200):
    client = http.client.HTTPConnection(mirror.HOST, timeout=3)
    try:
        client.request(method, path, headers=headers or {})
        response = client.getresponse()
        assert response.status == expected, (path, response.status)
        return response.read()
    finally:
        client.close()


def check_receiver():
    headers = {"X-SidePad": "1"}
    assert b"SidePad" in request("/")
    assert request("/sidepad.png").startswith(b"\x89PNG")
    assert json.loads(request("/health", headers=headers))["ready"]
    request("/frame?0", expected=403)
    request("/quit", "POST", headers, expected=403)
    waiting = json.loads(request("/frame?0", headers=headers))
    assert len(waiting["pin"]) == 4 and waiting["pin"].isdecimal()

    # Inject a test picture through the same C entry point as a mirrored frame.
    video = subprocess.check_output([
        "ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x360",
        "-frames:v", "1", "-c:v", "libx264", "-tune", "zerolatency", "-f", "h264", "-"
    ])
    lib = mirror.load_receiver()
    lib.pad_packet.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    lib.pad_packet.restype = None
    lib.pad_packet(video, len(video), 0)
    for _ in range(60):
        if mirror.sequence:
            break
        time.sleep(0.05)
    assert request("/frame?0", headers=headers).startswith(b"\xff\xd8")
    mirror.ingest(3, b"")
    assert not json.loads(request("/health", headers=headers))["streaming"]
    request("/quit", "POST", dict(headers, Origin="http://" + mirror.HOST), 204)


def main():
    with tempfile.TemporaryDirectory() as state:
        os.environ["HOME"] = state
        os.environ["XDG_STATE_HOME"] = state
        sys.argv = [sys.argv[0], "127.0.0.1"]
        errors = []

        def run_checks():
            try:
                check_receiver()
                assert (mirror.state_dir() / "receiver.key").stat().st_mode & 0o077 == 0
            except Exception as exc:
                errors.append(exc)
                mirror.closing.set()

        checker = threading.Thread(target=run_checks)
        mirror.main(on_ready=checker.start)
        checker.join()
        if errors:
            raise errors[0]
        print("Receiver, video callback, viewer and shutdown passed")


if __name__ == "__main__":
    main()
