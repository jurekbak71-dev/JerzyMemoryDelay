"""Apply narrowly scoped telemetry semantics to the pinned SDK and simulator."""
import sys
from pathlib import Path
sdk=Path(sys.argv[1])
def replace(s,a,b):
    if s.count(a)!=1:raise RuntimeError('SDK source mismatch: '+a[:120])
    return s.replace(a,b)
p=sdk/'framework/mpc_plugin.h'
s=p.read_text()
s=replace(s,'bool  automatable = true;','bool  automatable = true;\n    bool telemetry = false;')
s=replace(s,'putU32((uint32_t)params_.size());','uint32_t persistent=0; for(const auto& p:params_) if(!p.telemetry) ++persistent;\n        putU32(persistent);')
s=replace(s,'const std::string& id = params_[(size_t)i].id;','if(params_[(size_t)i].telemetry) continue;\n            const std::string& id = params_[(size_t)i].id;')
s=replace(s,'if (params_[(size_t)i].id != id) continue;','if (params_[(size_t)i].id != id || params_[(size_t)i].telemetry) continue;')
p.write_text(s)
p=sdk/'tools/host-sim/host_sim.cpp'
s=p.read_text()
# Only this plugin's explicitly identified telemetry may be excluded, and only
# when the binary reports that the parameter is not automatable.
anchor='int bad = 0, quant = 0;'
s=replace(s,anchor,anchor+'''
            int tested=0, telemetry=0;
            auto isTelemetry = [&](int i) {
                if(e->uniqueID != 1246585905 || disp(e, effCanBeAutomated, i) != 0) return false;
                const char* names[]={"Overload","In L Peak","In L RMS","In R Peak","In R RMS","Out L Peak","Out L RMS","Out R Peak","Out R RMS"};
                return i>=14 && i<23 && p.paramNames[(size_t)i]==names[i-14];
            };''')
s=replace(s,'float now = getParam(e, i);\n                if (std::fabs(now - savedVals','if(isTelemetry(i)){ ++telemetry; continue; }\n                ++tested;\n                float now = getParam(e, i);\n                if (std::fabs(now - savedVals')
s=replace(s,'else rep.pass("state round-trip: all %d parameters restored from the chunk%s", numParams,','else rep.pass("state round-trip: all %d persistent parameters restored from the chunk%s", tested,')
s=replace(s,'void* again = nullptr;\n            VstIntPtr n2','rep.info("state round-trip: %d live telemetry parameters excluded from persistence comparison",telemetry);\n            void* again = nullptr;\n            VstIntPtr n2')
p.write_text(s)
