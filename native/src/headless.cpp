#include "receiver.h"
#include <memory>
#include <cstdlib>
#ifdef _WIN32
extern "C" __declspec(dllimport) int Py_Main(int, wchar_t **);
#define PAD_EXPORT __declspec(dllexport)
#else
#define PAD_EXPORT
#endif
using Callback = void (*)(int,const void*,int);
static Callback receive;
static std::unique_ptr<airscreen::Receiver> rx;

extern "C" void pad_packet(const void *data, int len, int hevc) {
    if (receive) receive(hevc, data, len);
}
static std::string session_code;
const char *pad_password(int *len) {
    *len = static_cast<int>(session_code.size());
    return session_code.c_str();
}
extern "C" PAD_EXPORT int pad_start(Callback cb,const char *lan,int code) {
    if(code < 1000 || code > 9999) return 0;
    session_code = std::to_string(code);
#ifdef _WIN32
    _putenv_s("PADVIEW_LAN",lan);
#else
    if (setenv("PADVIEW_LAN", lan, 1) != 0) return 0;
#endif
    receive=cb;
    airscreen::Settings config;
    config.name="SidePad";
    config.max_fps=30;
    config.require_pin=true;
    config.pin=10000+code;
    rx=std::make_unique<airscreen::Receiver>();
    return rx->start(nullptr,config,[](airscreen::UiEvent e,const std::string &s) {
        using E=airscreen::UiEvent;
        if(e==E::Pin) receive(2,s.data(),(int)s.size());
        if(e==E::Disconnected) receive(3,nullptr,0);
        if(e==E::Connected) receive(4,nullptr,0);
        if(e==E::VideoSize) receive(5,s.data(),(int)s.size());
    });
}
extern "C" PAD_EXPORT void pad_stop() {
    rx.reset();
    receive=nullptr;
}
#if defined(_WIN32) && !defined(SIDEPAD_PORTABLE)
int wmain(int argc,wchar_t **argv) {
    return Py_Main(argc,argv);
}
#endif
