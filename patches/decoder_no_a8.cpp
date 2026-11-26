// Isolated diagnostic interposer for this pinned llama.cpp ABI.
// Apply the existing model precision policy before context graph construction.
#include "llama-model.h"
#include <cstdlib>
#include <cstdio>
#include <cstring>
#include <dlfcn.h>
extern "C" llama_context * llama_init_from_model(llama_model * model,llama_context_params params) {
    using init_fn=llama_context * (*)(llama_model *,llama_context_params);
    auto next=reinterpret_cast<init_fn>(dlsym(RTLD_NEXT,"llama_init_from_model"));
    if(!next)std::abort();
    if(const char * flag=std::getenv("VOXTRAL_DECODER_NO_A8")) {
        if(std::strcmp(flag,"1")!=0 || !model || llama_model_n_embd_inp(model)!=3072)std::abort();
        int selected=0;
        for(const auto & entry:model->tensors_by_name) {
            if(entry.first=="token_embd.weight" || !ggml_is_quantized(entry.second->type) || ggml_n_dims(entry.second)!=2)continue;
            model->prec_policy.prec_src1[entry.second]=GGML_PREC_F16;
            ++selected;
        }
        if(selected!=234)std::abort();
        std::fprintf(stderr,"VOXTRAL_DECODER_NO_A8 selected=%d src1=f16 before_context=1\n",selected);
    }
    return next(model,params);
}
