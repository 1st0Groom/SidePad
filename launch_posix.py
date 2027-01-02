"""Launch or reuse the local SidePad receiver on Linux or macOS."""
import argparse
import http.client
import ipaddress
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import mirror


def ready():
    conn = http.client.HTTPConnection(mirror.HOST, timeout=0.5)
    try:
        conn.request("GET", "/health", headers={"X-SidePad": "1"})
        response = conn.getresponse()
        if response.status == 200:
            status = json.loads(response.read(4096))
            return isinstance(status, dict) and status.get("app") == "SidePad" and status.get("ready") is True
    except (OSError, http.client.HTTPException, ValueError):
        pass
    finally:
        conn.close()
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lan", type=ipaddress.IPv4Address, help="IPv4 address to advertise")
    parser.add_argument("--foreground", action="store_true", help="Run until Ctrl+C or viewer shutdown")
    parser.add_argument("--open", action="store_true", help="Open the viewer in the default browser")
    args = parser.parse_args()
    if args.open and args.foreground:
        parser.error("--open and --foreground cannot be combined")
    if not ready():
        start(args)
    url = f"http://{mirror.HOST}/"
    print(f"SidePad 실행 중  {url}")
    if args.open:
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.run([opener, url], check=True)


def start(args):
    cmd = [sys.executable, str(Path(mirror.__file__))]
    if args.lan:
        cmd.append(str(args.lan))
    if args.foreground:
        os.execv(sys.executable, cmd)

    child = subprocess.Popen(cmd, start_new_session=True, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(80):
            if child.poll() is not None:
                break
            if ready():
                return
            time.sleep(0.1)
    except BaseException:
        child.terminate()
        raise
    child.terminate()
    raise SystemExit("SidePad 실행 실패. ./sidepad --foreground 로 네트워크와 포트 오류를 확인하세요.")


if __name__ == "__main__":
    main()
