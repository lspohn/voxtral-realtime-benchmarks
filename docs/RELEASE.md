# Release contents

The public repository provides the patched Vulkan build, the common realtime client, public fixture indices, aggregate results, licensing and citation files.

A local full build from the pinned source and streaming smoke tests on three AMD model recipes passed. Each smoke test uses one public clip. The historical load metrics remain tied to the original runs. [Reproduction](REPRODUCE.md) · [Results](RESULTS.md).

Model weights and model cards are hosted on Hugging Face. [AMD selective GGUFs](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-Selective-GGUF) · [NVIDIA vLLM checkpoint](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120) · [NVIDIA NVFP4 MLP weights](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-MLP-SM120).
