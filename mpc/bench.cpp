// Native/ARM benchmark of the actual Memory Delay VST2 binary.
#include "mpc_vst2_abi.h"
#include <dlfcn.h>
#include <chrono>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <thread>
using Clock=std::chrono::steady_clock;
static VstIntPtr host(AEffect*,VstInt32 op,VstInt32,VstIntPtr,void*,float){return op==audioMasterVersion?2400:op==audioMasterGetSampleRate?44100:op==audioMasterGetBlockSize?128:0;}
int main(int argc,char**argv){
 if(argc<2)return 2;
 double secs=argc>2?std::atof(argv[2]):2.;if(!std::isfinite(secs)||secs<.1||secs>60)return 2;
 void* handle=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!handle){std::fprintf(stderr,"%s\n",dlerror());return 2;}
 auto entry=reinterpret_cast<AEffect*(*)(audioMasterCallback)>(dlsym(handle,"VSTPluginMain"));if(!entry)return 2;
 AEffect* e=entry(host);if(!e||e->magic!=kEffectMagic||e->numInputs!=2||e->numOutputs!=2||e->numParams!=23)return 2;
 auto call=[&](int op,VstIntPtr v=0,float f=0,void* p=nullptr){return e->dispatcher(e,op,0,v,p,f);};
 call(effOpen);call(effSetSampleRate,0,44100);call(effSetBlockSize,128);call(effMainsChanged,1);call(effStartProcess);
 constexpr int N=128;constexpr double budget=1e6*N/44100.;const int blocks=int(secs*44100/N);
 std::array<float,N> l{},r{},ol{},orr{};float* in[]={l.data(),r.data()};float* out[]={ol.data(),orr.data()};
 bool failed=false;unsigned long long pos=0;
 std::puts("model,mode,mean_us,p99_us,max_us,overruns,blocks,chunk_max_us,peak");
 for(int model=0;model<6;++model)for(int mode=0;mode<2;++mode){
  e->setParameter(e,6,model/5.f);e->setParameter(e,12,float(mode));e->setParameter(e,5,0);e->setParameter(e,13,1);e->setParameter(e,2,1);
  std::vector<double> timings;timings.reserve(blocks);int misses=0;double sum=0,chunkMax=0;float peak=0;auto deadline=Clock::now();
  for(int b=-20;b<blocks;++b){
   for(int i=0;i<N;++i,++pos){l[i]=float(.2*std::sin(pos*.0157));r[i]=float(.23*std::sin(pos*.019));}
   auto start=Clock::now();e->processReplacing(e,in,out,N);double us=std::chrono::duration<double,std::micro>(Clock::now()-start).count();
   if(b<0)continue;timings.push_back(us);sum+=us;misses+=us>budget;
   for(int i=0;i<N;++i){failed|=!std::isfinite(ol[i])||!std::isfinite(orr[i]);peak=std::max({peak,std::abs(ol[i]),std::abs(orr[i])});}
   if(b%86==0){void* chunk=nullptr;auto t=Clock::now();auto len=call(effGetChunk,0,0,&chunk);chunkMax=std::max(chunkMax,std::chrono::duration<double,std::micro>(Clock::now()-t).count());failed|=len<=0||!chunk;}
   deadline+=std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double,std::micro>(budget));std::this_thread::sleep_until(deadline);
  }
  std::sort(timings.begin(),timings.end());
  std::printf("%d,%d,%.2f,%.2f,%.2f,%d,%d,%.2f,%.6f\n",model,mode,sum/blocks,timings[std::min(blocks-1,int(.99*blocks))],timings.back(),misses,blocks,chunkMax,peak);
 }
 call(effStopProcess);call(effMainsChanged,0);call(effClose);dlclose(handle);return failed?1:0;
}
