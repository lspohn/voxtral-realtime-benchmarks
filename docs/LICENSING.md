# Licensing and attribution

- The proposed release terms for original research code and documentation are Apache-2.0, consistent with the existing NVIDIA release. Its copyright attribution is Dr. Lucas Spohn and Idana AG (2026). Approval for releasing this specific new source bundle is an organizational decision.
- The modifications in [the llama.cpp patch](../patches/llama-realtime.patch) derive from the MIT-licensed [pinned upstream revision](https://github.com/ggml-org/llama.cpp/blob/6b9c0cfcba5ef1e86c14f0d4925578e245274d95/LICENSE). The original license is [retained](../licenses/llama.cpp-MIT.txt).
- The base [Voxtral Mini 4B Realtime 2602](https://huggingface.co/mistralai/Voxtral-Mini-4B-Realtime-2602) and its [ggml-org GGUF conversion](https://huggingface.co/ggml-org/Voxtral-Mini-4B-Realtime-2602-GGUF) are Apache-2.0. Derived model cards identify the original model, quantization and changes. Keep the upstream license and applicable notices with the weights.
- [vLLM](https://github.com/vllm-project/vllm/blob/main/LICENSE) is Apache-2.0. The separately released NVIDIA runtime integration carries its own notices. CUDA, PyTorch, Vulkan drivers and other dependencies are obtained separately.
- The FLEURS metadata references [Google FLEURS](https://huggingface.co/datasets/google/fleurs), CC BY 4.0. Audio and reference text are reconstructed from upstream and kept in local run folders. See the [FLEURS paper](https://arxiv.org/abs/2205.12446).

The public evidence contains approved attribution, public fixture indexes, aggregate metrics and code. Internal audio, transcriptions, customer or patient records, and local device/service identifiers are excluded.
