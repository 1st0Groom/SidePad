#include <winsock2.h>
#include <windows.h>
#include <shlobj.h>
#include <compressapi.h>
#include <filesystem>
#include <fstream>
#include <vector>
#include <string>
#include <stdexcept>
#include <cstring>
#include <iphlpapi.h>
#include <ws2tcpip.h>
namespace fs=std::filesystem;
static void require(bool ok) { if(!ok) throw std::runtime_error("SidePad initialization failed"); }

// Prefer an active LAN with a gateway over virtual interfaces.
static std::wstring lanAddress(){
    ULONG len=16384;
    std::vector<unsigned char> bytes(len);
    auto list=[&](){return reinterpret_cast<IP_ADAPTER_ADDRESSES*>(bytes.data());};
    auto query=[&](){return GetAdaptersAddresses(AF_INET,GAA_FLAG_INCLUDE_GATEWAYS,nullptr,list(),&len);};
    ULONG result=query();
    if(result==ERROR_BUFFER_OVERFLOW){bytes.resize(len);result=query();}
    if(result!=NO_ERROR)return L"";
    int best=-100000; std::wstring ip;
    for(auto a=list();a;a=a->Next){
        if(a->OperStatus!=IfOperStatusUp || (a->IfType!=6 && a->IfType!=71))continue;
        for(auto u=a->FirstUnicastAddress;u;u=u->Next){
            auto sa=reinterpret_cast<sockaddr_in*>(u->Address.lpSockaddr);
            if(!sa || sa->sin_family!=AF_INET)continue;
            auto addr=ntohl(sa->sin_addr.s_addr);
            if(addr>>16==0xa9fe || addr>>24==127)continue;
            int score=(a->FirstGatewayAddress?20000:0)-int(a->Ipv4Metric);
            if((addr>>24)==10 || (addr>>20)==0xac1 || (addr>>16)==0xc0a8)score+=1000;
            if(score<=best)continue;
            wchar_t buf[48]={};
            if(InetNtopW(AF_INET,&sa->sin_addr,buf,48)){ip=buf;best=score;}
        }
    }
    return ip;
}

static fs::path unpack(){
    wchar_t base[MAX_PATH];
    require(SUCCEEDED(SHGetFolderPathW(nullptr,CSIDL_LOCAL_APPDATA,nullptr,0,base)));
    auto resource=FindResourceW(nullptr,MAKEINTRESOURCEW(101),RT_RCDATA);
    require(resource!=nullptr);
    auto src=static_cast<const char*>(LockResource(LoadResource(nullptr,resource)));
    size_t n=SizeofResource(nullptr,resource);
    require(src && n>20);
    std::string version(src,16);
    require(version.find_first_not_of("0123456789abcdef")==std::string::npos);
    fs::path dir=fs::path(base)/L"SidePad"/("runtime-"+version);
    unsigned int length;
    memcpy(&length,src+16,4);
    require(length>0 && length<300000000);
    std::vector<char> raw(length);
    DECOMPRESSOR_HANDLE ctx;
    require(CreateDecompressor(COMPRESS_ALGORITHM_XPRESS_HUFF,nullptr,&ctx));
    SIZE_T actual=0;
    auto ok=Decompress(ctx,const_cast<char*>(src+20),n-20,raw.data(),length,&actual);
    CloseDecompressor(ctx);
    require(ok && actual==length);
    size_t pos=0;
    while(pos<length){
        unsigned int m,b;
        require(length-pos>=8);
        memcpy(&m,&raw[pos],4);memcpy(&b,&raw[pos+4],4);pos+=8;
        require(m && m<256 && length-pos>=size_t(m)+b);
        std::string rel(&raw[pos],m);pos+=m;
        require(rel.find("..")==std::string::npos && rel.find_first_of(":\\")==std::string::npos && rel.front()!='/');
        fs::path file=dir/rel;
        fs::create_directories(file.parent_path());
        bool same=false;
        if(fs::is_regular_file(file) && fs::file_size(file)==b){
            std::ifstream in(file,std::ios::binary);
            std::vector<char> old(b);
            same=bool(in.read(old.data(),b)) && (!b || !memcmp(old.data(),raw.data()+pos,b));
        }
        if(!same){
            std::ofstream out(file,std::ios::binary|std::ios::trunc);
            out.write(raw.data()+pos,b);out.close();require(bool(out));
        }
        pos+=b;
    }
    return dir;
}

int WINAPI wWinMain(HINSTANCE,HINSTANCE,PWSTR args,int){
    bool setup=std::wstring(args)==L"--setup-skill";
    bool test=std::wstring(args)==L"--self-test";
    try{
        auto singleton=CreateMutexW(nullptr,FALSE,test?L"Local\\SidePad.Test":setup?L"Local\\SidePad.SkillSetup":L"Local\\SidePad.Server");
        if(!singleton || GetLastError()==ERROR_ALREADY_EXISTS)return 0;
        require(SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32|LOAD_LIBRARY_SEARCH_USER_DIRS));
        auto dir=unpack();
        require(AddDllDirectory(dir.c_str())!=nullptr);
        fs::current_path(dir);
        auto py=LoadLibraryW((dir/L"python313.dll").c_str());
        require(py!=nullptr);
        auto run=reinterpret_cast<int(*)(int,wchar_t**)>(GetProcAddress(py,"Py_Main"));
        require(run!=nullptr);
        std::wstring name=(dir/L"python.exe").wstring(),script=(dir/L"entry.py").wstring();
        std::wstring lan=lanAddress();
        wchar_t iso[]=L"-I",noSite[]=L"-S",noCache[]=L"-B";
        std::wstring mode=test?L"test":setup?L"setup":L"run";
        wchar_t *argv[]={name.data(),iso,noSite,noCache,script.data(),lan.data(),mode.data(),nullptr};
        int result=run(7,argv);
        require(result==0);
        return result;
    }catch(...){
        if(!test)MessageBoxW(nullptr,L"SidePad could not start. Check the LAN connection, local storage and ports 7000 and 18792.",L"SidePad",MB_ICONERROR);
        return 1;
    }
}
