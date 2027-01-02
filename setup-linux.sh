#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$(realpath -- "$0")")"

if [[ "$(uname -s)" != Linux ]]; then
    echo "Linux에서 실행하세요." >&2
    exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else "Python 3.12 이상이 필요합니다.")'
python3 -m venv build/venv
build/venv/bin/python -m pip install --only-binary=:all: 'av==19.1.0'
if command -v cmake >/dev/null; then
    cmake_bin=cmake
else
    build/venv/bin/python -m pip install --only-binary=:all: 'cmake>=3.16,<5'
    cmake_bin=build/venv/bin/cmake
fi
"$cmake_bin" -S native -B build/linux -DCMAKE_BUILD_TYPE=Release
"$cmake_bin" --build build/linux --parallel 4
build/venv/bin/python -c 'import av, ctypes; ctypes.CDLL("./build/linux/libsidepad.so"); av.CodecContext.create("h264", "r"); av.CodecContext.create("mjpeg", "w")'
echo "SidePad 설치 완료. ./sidepad 로 실행하세요."
