# Selective GGUF variants for AMD Vulkan

The checked [manifest](../models/amd-manifest.json) lists the exact files, byte counts, SHA-256 and role. The derived candidates came from audited payloads of the original BF16 conversion, using importance data from 64 public FLEURS clips. All tensors outside the selected families retain the reference representation.

| Variant | Intended status | Evidence |
|---|---|---|
| Q8_0 | Runtime reference | Broadest local runtime evidence. |
| Up Q4_K | Recommended first HF variant | 26 Up projections replaced. Multiple full comparisons passed the development gate. Approximately 350 MiB less card memory at 16 clients. |
| Up Q4_K + Gate Q6_K | Experimental secondary HF variant | 52 projections replaced. One full comparison and three passing quality checks in the final series. Approximately 520 MiB less card memory. |
| Additional Down Q6_K | Excluded | Empty German output in the preceding gate. |

Both candidates use the same BF16 audio projector and F16 K/V. The kernel policy retains higher-precision activations. Measured throughput was practically unchanged in the final comparison. Review these outputs on unseen domain data before deployment.

The initial HF package should include the two candidate decoder files, the exact projector reference and hash, the Apache-2.0 license and NOTICE, and a model card describing the matched runtime and test scope. Keep the baseline download as a pinned upstream reference. Add the GitHub exchange link to the existing NVIDIA model card after GitHub publication.

Proposed HF ID: `lspohn/Voxtral-Mini-4B-Realtime-2602-Selective-GGUF`.
