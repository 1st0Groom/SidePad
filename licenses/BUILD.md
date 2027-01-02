# SidePad portable 0.2.1 (Windows x64)

This build adapts AirScreen v1.1.0 (8b4c07e85d3cd8f578871623d2737c85fab0fec4) under GPLv3.
The receiver, embedded web application and portable bootstrap are distributed under GPLv3. See native/LICENSE and native/NOTICE.
The local changes replace the desktop UI with a callback, add a loopback HTTP viewer, session password, LAN selection and a Windows launcher with an embedded Python runtime. There is no warranty.

## Rebuild

1. Use Windows x64, CPython 3.13.7 on PATH and Visual Studio 2022 with C++ and CMake.
2. From the source root run python -m pip install --target packages --only-binary=:all: av==19.1.0 zstandard==0.26.0
3. Obtain the conda-forge win-64 openssl-3.5.10-hcddeb53_0.conda package (SHA-256 9573f874b2873e225e42fff83afa3c37dadab6d4cdf7b511385dbcaef3248d61).
   Extract the pkg-*.tar.zst archive under deps so deps/Library/bin/libcrypto-3-x64.dll and deps/Library/lib/libcrypto.lib exist.
4. Run Build-Portable.cmd to create distribution/SidePad.exe. Use the patched native tree as supplied.
5. Run SidePad.exe --self-test and inspect %LOCALAPPDATA%\SidePad\self-test.txt and exit code. This only tests local dependencies, codecs and isolated HTTP. python test_mirror.py additionally requires FFmpeg and Pillow at build/test time.
6. Keep the original conda archive as ssl.conda and run python portable/package.py to generate the Windows ZIP.
7. For a fresh install, keep Setup-Skill.cmd next to SidePad.exe and run it. The skill files under distribution/sidepad are bundled into the executable.

## Dependencies

AirScreen https://github.com/donerfolk/airscreen/tree/v1.1.0
CPython https://www.python.org/downloads/release/python-3137/
PyAV https://github.com/PyAV-Org/PyAV/tree/v19.1.0
FFmpeg https://ffmpeg.org/ (PyAV win_amd64 wheel, libavcodec 63.24.100)
OpenSSL https://github.com/openssl/openssl/tree/openssl-3.5.10
See licenses/ for notices. This test archive includes the application source. Verify corresponding sources and redistribution terms for all third-party wheel binaries before a public release.
