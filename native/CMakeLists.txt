cmake_minimum_required(VERSION 3.16)
project(AirScreen VERSION 1.0.0 LANGUAGES C CXX)
option(SIDEPAD_PORTABLE "Build the stand-alone Windows app" OFF)
if(SIDEPAD_PORTABLE)
    set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded")
endif()

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(WIN32)
    add_definitions(-DWIN32 -D_WIN32 -DNOMINMAX)
    add_definitions(-D_CRT_SECURE_NO_WARNINGS -D_CRT_NONSTDC_NO_DEPRECATE -D_WINSOCK_DEPRECATED_NO_WARNINGS)
elseif(CMAKE_SYSTEM_NAME STREQUAL "Linux" OR CMAKE_SYSTEM_NAME STREQUAL "Darwin")
    set(CMAKE_POSITION_INDEPENDENT_CODE ON)
    find_package(Threads REQUIRED)
else()
    message(FATAL_ERROR "SidePad supports Windows, Linux and macOS")
endif()
add_definitions(-DSTANDALONE -D__STDC_CONSTANT_MACROS -D__STDC_LIMIT_MACROS -D_REENTRANT)
add_definitions(-D_LARGEFILE64_SOURCE -D_FILE_OFFSET_BITS=64 -DNOHOLD)
add_definitions(-DHAVE_CONFIG_H -DLIBPLIST_STATIC -DPLIST_210 -DPLIST_230)
add_definitions(-DOPENSSL_API_COMPAT=0x10101000L)

list(APPEND CMAKE_MODULE_PATH "${CMAKE_SOURCE_DIR}/cmake")

# OpenSSL: vcpkg, Shining Light, or OPENSSL_ROOT_DIR
if (DEFINED ENV{OPENSSL_ROOT_DIR} AND NOT OPENSSL_ROOT_DIR)
    set(OPENSSL_ROOT_DIR "$ENV{OPENSSL_ROOT_DIR}")
endif()
if (WIN32 AND NOT OPENSSL_ROOT_DIR)
    foreach (_p
        "C:/Program Files/OpenSSL-Win64"
        "C:/Program Files/OpenSSL"
        "C:/OpenSSL-Win64"
        "${CMAKE_SOURCE_DIR}/third_party/vcpkg_installed/x64-windows"
        "${CMAKE_SOURCE_DIR}/third_party/prebuilt/openssl")
        if (EXISTS "${_p}/include/openssl/ssl.h")
            set(OPENSSL_ROOT_DIR "${_p}")
            break()
        endif()
    endforeach()
endif()
find_package(OpenSSL 1.1.1 REQUIRED COMPONENTS Crypto)



set(UXPLAY_DIR "${CMAKE_SOURCE_DIR}/third_party/uxplay")
set(PLIST_DIR "${CMAKE_SOURCE_DIR}/third_party/libplist")
if(WIN32)
    set(COMPAT_DIR "${CMAKE_SOURCE_DIR}/third_party/win_compat")
endif()

# --- libplist (binary + XML, no libxml2) ---
file(GLOB PLIST_SRC
    "${PLIST_DIR}/src/plist.c"
    "${PLIST_DIR}/src/bplist.c"
    "${PLIST_DIR}/src/xplist.c"
    "${PLIST_DIR}/src/jplist.c"
    "${PLIST_DIR}/src/oplist.c"
    "${PLIST_DIR}/src/hashtable.c"
    "${PLIST_DIR}/src/bytearray.c"
    "${PLIST_DIR}/src/ptrarray.c"
    "${PLIST_DIR}/src/time64.c"
    "${PLIST_DIR}/src/base64.c"
    "${PLIST_DIR}/src/common.c"
    "${PLIST_DIR}/src/jsmn.c"
    "${PLIST_DIR}/src/out-default.c"
    "${PLIST_DIR}/src/out-limd.c"
    "${PLIST_DIR}/src/out-plutil.c"
    "${PLIST_DIR}/libcnary/node.c"
    "${PLIST_DIR}/libcnary/node_list.c"
)
add_library(plist STATIC ${PLIST_SRC})
target_include_directories(plist PUBLIC
    "${PLIST_DIR}/include"
    "${PLIST_DIR}"
    "${PLIST_DIR}/src"
    "${PLIST_DIR}/libcnary/include"
)
target_compile_definitions(plist PUBLIC LIBPLIST_STATIC HAVE_CONFIG_H)
if(NOT WIN32)
    target_compile_definitions(plist PRIVATE HAVE_STRNDUP HAVE_LOCALTIME_R HAVE_GMTIME_R)
endif()

# --- UxPlay protocol pieces ---
file(GLOB PLAYFAIR_SRC "${UXPLAY_DIR}/lib/playfair/*.c")
add_library(playfair STATIC ${PLAYFAIR_SRC})
target_include_directories(playfair PUBLIC "${UXPLAY_DIR}/lib/playfair")
if (MSVC)
    target_compile_options(playfair PRIVATE /bigobj /wd4244 /wd4267)
endif()

file(GLOB LLHTTP_SRC "${UXPLAY_DIR}/lib/llhttp/*.c")
add_library(llhttp STATIC ${LLHTTP_SRC})
target_include_directories(llhttp PUBLIC "${UXPLAY_DIR}/lib/llhttp")

file(GLOB MDNSD_SRC "${UXPLAY_DIR}/lib/mdnsd/*.c")
add_library(dnssd STATIC ${MDNSD_SRC})
target_include_directories(dnssd PUBLIC ${COMPAT_DIR} "${UXPLAY_DIR}/lib/mdnsd" "${UXPLAY_DIR}/lib")

file(GLOB AIRPLAY_SRC "${UXPLAY_DIR}/lib/*.c")
add_library(airplay STATIC ${AIRPLAY_SRC})
if(WIN32)
    target_sources(airplay PRIVATE "${COMPAT_DIR}/win_compat.c")
    target_link_libraries(dnssd PUBLIC ws2_32 iphlpapi)
    target_link_libraries(airplay PUBLIC ws2_32 iphlpapi crypt32 bcrypt)
endif()
target_include_directories(airplay PUBLIC
    ${COMPAT_DIR}
    "${UXPLAY_DIR}/lib"
    "${UXPLAY_DIR}/lib/playfair"
    "${UXPLAY_DIR}/lib/llhttp"
    "${PLIST_DIR}/include"
)
target_link_libraries(airplay PUBLIC
    playfair
    llhttp
    dnssd
    plist
    OpenSSL::Crypto
)
if(CMAKE_SYSTEM_NAME STREQUAL "Linux" OR CMAKE_SYSTEM_NAME STREQUAL "Darwin")
    add_library(sidepad SHARED src/headless.cpp src/receiver.cpp)
    target_link_libraries(sidepad PRIVATE airplay Threads::Threads)
    if(NOT APPLE)
        target_link_options(sidepad PRIVATE -Wl,--no-undefined)
    endif()
    return()
endif()
if (MSVC)
    target_compile_options(airplay PRIVATE /wd4244 /wd4267 /wd4018 /wd4996 /FI"${COMPAT_DIR}/airscreen_types.h")
    target_compile_options(plist PRIVATE /wd4244 /wd4267 /wd4996 /wd4018 /FI"${COMPAT_DIR}/airscreen_types.h")
    target_compile_options(dnssd PRIVATE /wd4244 /wd4267 /FI"${COMPAT_DIR}/airscreen_types.h")
endif()

if (MSVC)
    set(CMAKE_RC_FLAGS "${CMAKE_RC_FLAGS} /I\"${CMAKE_SOURCE_DIR}/src/app\"")
    set_property(SOURCE src/app/airscreen.rc APPEND PROPERTY
        OBJECT_DEPENDS "${CMAKE_SOURCE_DIR}/src/app/app.ico")
endif()


if(SIDEPAD_PORTABLE)
    add_executable(SidePad WIN32 src/portable.cpp src/headless.cpp src/receiver.cpp src/settings.cpp src/openssl_applink.c
        "../portable/generated/bundle.rc")
    set_property(SOURCE "../portable/generated/bundle.rc" APPEND PROPERTY OBJECT_DEPENDS "${CMAKE_SOURCE_DIR}/../portable/generated/payload.bin")
    target_compile_definitions(SidePad PRIVATE SIDEPAD_PORTABLE _WIN32_WINNT=0x0A00)
    target_link_options(SidePad PRIVATE /DELAYLOAD:libcrypto-3-x64.dll)
    target_link_libraries(SidePad PRIVATE cabinet delayimp)
else()
    add_executable(SidePad src/headless.cpp src/receiver.cpp src/settings.cpp src/openssl_applink.c)
    target_link_libraries(SidePad PRIVATE "C:/Python313/libs/python313.lib")
endif()
target_include_directories(SidePad PRIVATE src src/app "${UXPLAY_DIR}/lib" "${COMPAT_DIR}" "C:/Python313/include")
target_compile_definitions(SidePad PRIVATE UNICODE _UNICODE)
target_link_libraries(SidePad PRIVATE airplay shell32 advapi32 ole32 user32)
set_source_files_properties(src/headless.cpp src/receiver.cpp src/settings.cpp PROPERTIES COMPILE_OPTIONS "/utf-8;/W3;/wd4996;/FI${COMPAT_DIR}/airscreen_types.h")
target_link_options(SidePad PRIVATE /EXPORT:OPENSSL_Applink)
