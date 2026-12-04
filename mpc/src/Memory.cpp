#include "mpc_plugin.h"
#include "../../source/dsp.h"
class Memory final:public mpc::Plugin {
 Jerzy::Engine engine; double tempo=120,rate=44100,clock=0; unsigned samples=0;
 std::array<double,4> energy{};std::array<float,4> peak{};
 static mpc::PluginInfo makeInfo(){mpc::PluginInfo i;i.name="Jerzy Memory Delay";i.vendor="Jerzy Audio";i.uniqueId=MPC_FOURCC('J','M','d','1');i.version=111;i.numInputs=2;i.numOutputs=2;i.isInstrument=false;i.tailSamples=0;return i;}
 void meter(int i,double x){if(std::isfinite(x)){peak[i]=std::max(peak[i],float(std::abs(x)));energy[i]+=x*x;}}
 void display(int i,float v){v=std::clamp(v,0.f,1.f);if(std::abs(getNormalised(i)-v)>.001f){setNormalised(i,v);notifyHostParameterChanged(i);}}
 void publish(){display(14,engine.peak()>.8?1.f:0.f);for(int i=0;i<4;++i)for(int k=0;k<2;++k){float x=k?float(std::sqrt(energy[i]/std::max(1u,samples))):peak[i];float db=20*std::log10(std::max(1e-6f,x));display(15+i*2+k,std::round(std::clamp((db+60)/66,0.f,1.f)*60)/60);}energy.fill(0);peak.fill(0);samples=0;}
public:
 Memory():mpc::Plugin(makeInfo()){
  using namespace Jerzy;
  addParam(mpc::floatParam("blend","Blend",0,100,40,"%"));
  addParam(mpc::floatParam("level","Level",-12,12,0,"dB"));
  addParam(mpc::floatParam("feedback","Feedback",0,116,float(defaults[Feedback]*116),"%"));
  addParam(mpc::floatParam("rate","Mod Rate",.15f,8,float(.15+7.85*defaults[ModRate]),"Hz"));
  addParam(mpc::floatParam("depth","Depth",0,100,18,"%"));
  addParam(mpc::floatParam("delay","Delay",20,550,float(delayMs(defaults[Delay])),"ms"));
  std::vector<std::string> models;for(auto n:modelNames)models.emplace_back(n);
  addParam(mpc::choiceParam("model","Circuit",models,3));
  addParam(mpc::choiceParam("wave","Wave",{"Sine","Triangle"},0));
  addParam(mpc::boolParam("bypass","Bypass",false));
  addParam(mpc::boolParam("boost","Boost",false));
  addParam(mpc::floatParam("squelch","Squelch",0,100,35,"%"));
  addParam(mpc::boolParam("mod","Modulation",true));
  addParam(mpc::boolParam("sync","Tempo Sync",false));
  std::vector<std::string> notes;for(auto n:divisions)notes.emplace_back(n.name);
  addParam(mpc::choiceParam("division","Division",notes,6));
  const char* names[]={"Overload","In L Peak","In L RMS","In R Peak","In R RMS","Out L Peak","Out L RMS","Out R Peak","Out R RMS"};
  for(auto n:names){auto p=mpc::floatParam(n,n,0,1,0,"",3);p.automatable=false;p.telemetry=true;addParam(p);}
 }
 void prepare(double sr,int) override{rate=sr;engine.prepare(sr);reset();}
 void reset() override{engine.reset();energy.fill(0);peak.fill(0);samples=0;clock=0;}
 void process(mpc::ProcessContext& ctx) override{
  if(ctx.transport.tempoValid&&Jerzy::validTempo(ctx.transport.bpm))tempo=ctx.transport.bpm;
  Jerzy::Parameters p;for(int i=0;i<Jerzy::Count;++i)p.set(i,getNormalised(i));
  for(int n=0;n<ctx.numFrames;++n){double in[2]{},out[2]{};
   for(int c=0;c<2;++c){if(ctx.inputs&&c<ctx.numInputs&&ctx.inputs[c])in[c]=ctx.inputs[c][n];meter(c,in[c]);}
   engine.tick(in,out,2,p,tempo);
   for(int c=0;c<2;++c){meter(c+2,out[c]);if(ctx.outputs&&c<ctx.numOutputs&&ctx.outputs[c])ctx.outputs[c][n]=float(out[c]);}
   ++samples;if(++clock>=rate/15){clock-=rate/15;publish();}
  }
 }
};
MPC_PLUGIN_ENTRY(Memory)
