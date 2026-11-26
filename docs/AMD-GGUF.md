# Selective GGUF variants for AMD Vulkan

The checked [manifest](../models/amd-manifest.json) lists the exact files, byte counts, SHA-256 and role. The derived candidates came from audited payloads of the original BF16 conversion, using importance data from 64 public FLEURS clips. All tensors outside the selected families retain the reference representation.

| Variant | Intended status | Evidence |
|---|---|---|
| Q8_0 | Runtime reference | Broadest local runtime evidence. |
| Up Q4_K | Recommended first HF variant | 26 Up projections replaced. Multiple full comparisons passed the development gate. Approximately 350 MiB less card memory at 16 clients. |
| Up Q4_K + Gate Q6_K | Experimental secondary HF variant | 52 projections replaced. One full comparison and three passing quality checks in the final series. Approximately 520 MiB less card memory. |
| Additional Down Q6_K | Excluded | Empty German output in the preceding gate. |

Both candidates use the same BF16 audio projector and F16 K/V. The kernel policy retains higher-precision activations. Measured throughput was practically unchanged in the final comparison. Review these outputs on unseen domain data before deployment.

The [Hugging Face release](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-Selective-GGUF) contains both candidate decoder files, the shared BF16 projector, their SHA-256 digests and the applicable license and notices. The reference Q8 file remains available from the [pinned upstream conversion](https://huggingface.co/ggml-org/Voxtral-Mini-4B-Realtime-2602-GGUF/tree/0b0f7ac97a2bc290053ec2339b70227c59ae6386).
