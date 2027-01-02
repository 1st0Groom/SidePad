#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python_bin=${PYTHON:-python3}
options=()
case "$(uname -s)" in
    Darwin)
        platform=macos
        library=libsidepad.dylib
        if command -v brew >/dev/null; then
            if [[ -z "${PYTHON:-}" ]]; then
                brew_python="$(brew --prefix)/bin/python3"
                if [[ -x "$brew_python" ]]; then python_bin="$brew_python"; fi
            fi
            if [[ -z "${OPENSSL_ROOT_DIR:-}" ]]; then
                options+=("-DOPENSSL_ROOT_DIR=$(brew --prefix openssl@3)")
            fi
        fi
        ;;
    Linux)
        platform=linux
        library=libsidepad.so
        ;;
    *) echo "Linux 또는 macOS에서 실행하세요." >&2; exit 1 ;;
esac
"$python_bin" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else "Python 3.12 이상이 필요합니다. PYTHON 경로를 지정하세요.")'
"$python_bin" -m venv build/venv
build/venv/bin/python -m pip install --only-binary=:all: 'av==19.1.0'
if command -v cmake >/dev/null; then
    cmake_bin=cmake
else
    build/venv/bin/python -m pip install --only-binary=:all: 'cmake>=3.16,<5'
    cmake_bin=build/venv/bin/cmake
fi
"$cmake_bin" -S native -B "build/$platform" -DCMAKE_BUILD_TYPE=Release ${options[@]+"${options[@]}"}
"$cmake_bin" --build "build/$platform" --parallel 4
build/venv/bin/python -c 'import av, ctypes, sys; ctypes.CDLL(sys.argv[1]); av.CodecContext.create("h264", "r"); av.CodecContext.create("mjpeg", "w")' "./build/$platform/$library"
echo "SidePad 설치 완료. ./sidepad 로 실행하세요."
