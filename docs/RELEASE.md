# Release preparation

The proposed repository is `lspohn/voxtral-realtime-benchmarks`. The first revision contains a curated tree with no inherited development history. Inspect the organizational approval for releasing these patches and the exact proposed license before changing visibility.

The maintained release surface is the patched Vulkan build, common realtime client, public fixture indices, aggregate results, licensing and citation files. A local full build from the pinned source and streaming smoke tests on three AMD model recipes passed. The historical load metrics remain tied to the original runs. The smoke ran one public clip per recipe.

After the repository is public, use the [NVIDIA model-card update](../models/NVIDIA-HF-LINK.md). For an AMD HF release, use the [reviewed weight selection](AMD-GGUF.md) and match the published hashes. The HF package lives outside Git. The independent AMD evaluation can follow using previously untouched, licensed public fixtures. A single-domain WER comparison, tail latency and failed requests are useful release follow-ups.
