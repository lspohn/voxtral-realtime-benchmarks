# Voxtral Realtime on Consumer GPUs

Dr. Lucas Spohn · Idana AG, Freiburg, Germany

Where does the throughput of an optimized AMD streaming stack approach a comparable NVIDIA stack, and where does finalization latency still diverge? We tested the two systems with [Mistral Voxtral Mini 4B Realtime 2602](https://huggingface.co/mistralai/Voxtral-Mini-4B-Realtime-2602) (Apache-2.0).
This repository documents two tested serving recipes, the measurements behind them, and the limits of what those measurements show.

**On 24 matched public clips, the RX 9070 XT reached 82% of the RTX 5070 Ti throughput.** The RTX maintained a shorter tail delay in separately paced cohorts. On AMD, encoder and scheduling changes mattered more to call behavior than the tested decoder kernel tweaks.

## Systems under test

Each system is a complete serving recipe.
Hardware, runtime, quantization, and context and cache policy differ between the two, so every result describes the whole stack.

- **AMD Radeon RX 9070 XT (gfx1201).** Adapted llama.cpp on Vulkan with Q8_0 decoder weights, a BF16 audio projection, and F16 encoder and decoder KV, in the No-A8 configuration. The card ran with a 250 W cap.
- **NVIDIA GeForce RTX 5070 Ti (SM120).** vLLM 0.33.0 with selective NVFP4 on 78 decoder MLP linears, BF16 activations, FP8 E4M3 KV, and Marlin W4A16 kernels. The checkpoint is published as [Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120).

Model files are on Hugging Face. [AMD selective GGUFs](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-Selective-GGUF) · [NVIDIA vLLM checkpoint](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120) · [NVIDIA NVFP4 MLP weights](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-MLP-SM120).

Quantized weight storage alone does not select a native low-precision operation.
The formats above describe how weights and caches are stored, and the kernels named are the ones that executed.

## Matched public inputs

Both systems received identical public inputs in two separate workloads.
The unpaced workload sends 24 clips from eight clients and reports throughput in audio seconds per wall-clock second.
The paced workload streams 10–16 s clips in real time with three cohorts per concurrency level.
Finalization is final text arrival minus nominal audio end, and it includes pacing lateness.

| Workload | Metric | RX 9070 XT recipe | RTX 5070 Ti recipe |
|---|---|---|---|
| Unpaced, 24 clips, 8 clients | Throughput (audio s/s) | 13.307 | 16.213 |
| Paced, 8 clients | Finalization p95 (s) | 0.692 | 0.362 |
| Paced, 16 clients | Finalization p95 (s) | 1.498 | 0.436 |

On unpaced throughput the AMD recipe reaches 82.1% of the NVIDIA recipe.
The throughput row draws on 3 AMD runs and 6 historical NVIDIA runs.
Under pacing the gap widens with load, and at 16 clients the AMD recipe's tail finalization is more than three times that of the NVIDIA recipe.

## Results from other workloads

The figures in this section come from different workloads and should be read separately from the table above and from each other.

### AMD memory candidates

A separate 16-client workload compared three AMD weight mixes.
Peak memory is whole-card and includes background services.

| Decoder mix | Card peak | Throughput (audio s/s) |
|---|---:|---:|
| Q8 reference | 10.942 GiB | 23.952 |
| Up Q4_K | 10.597 GiB | 23.955 |
| Up Q4_K + Gate Q6_K | 10.434 GiB | 23.953 |

All other weights stayed unchanged.
The final Q6 trial has one full run per arm, and the earlier Up-Q4 comparison had two runs.
Both variants and their shared BF16 audio projector are available in the [AMD selective GGUF release](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-Selective-GGUF).

### AMD runtime work

The AMD recipe includes five runtime changes on top of upstream llama.cpp.

- A smaller encoder work reserve that keeps the attention window
- Batching of ready encoder work across independent streams
- Priority for the start prefix
- Caching of the fixed synthetic encoder initialization
- Removal of redundant FP16 key/value layout copies with stable decoder precision

Individual ablation gains are measured under different conditions and should not be summed.
Negative results are reported as well.
A decoder tile kernel gained about 14–15% in a projection microbenchmark and about 4% in fixed replay, with no repeatable call-level speedup.
Broader mixed quantization failed quality checks.
Q8 KV variants showed little benefit or a quality regression under the tested policy.

### NVIDIA checkpoint

Against its own reference, the NVFP4 checkpoint lowers model load allocation from 8.43 to 5.52 GiB.
Throughput rises 31–43% over the matched BF16-weight, BF16-KV configuration from one to eight clients, measured in six counterbalanced pairs.
Quality was evaluated on 2,000 FLEURS clips across German and English.

## Reproducibility

- [docs/METHODOLOGY.md](docs/METHODOLOGY.md) defines workloads, pacing, and metrics.
- [docs/RESULTS.md](docs/RESULTS.md) holds the full result tables, with a machine-readable summary in [results/summary.csv](results/summary.csv).
- [docs/REPRODUCE.md](docs/REPRODUCE.md) describes the procedure for both systems.
- [docs/AMD-GGUF.md](docs/AMD-GGUF.md) covers the AMD weight files and quantization mixes.
- [docs/LICENSING.md](docs/LICENSING.md) covers model and code licensing.

The AMD runtime is pinned to upstream llama.cpp commit `6b9c0cfcba5ef1e86c14f0d4925578e245274d95` with project-specific patches.
The reproduction guide includes the Vulkan build, a local launch profile and a common WebSocket benchmark. A [fresh single-clip smoke test](results/portable-rx-smoke.json) confirms that the reconstructed Vulkan runtime works with the upstream Q8 decoder and both selective GGUFs.

## Limitations

- The comparison holds at the system level only. Software, quantization, and context and cache policy all differ, so no result isolates the GPU.
- Run counts are small and uneven. The NVIDIA throughput runs are historical, and the final Q6 trial has a single run per arm.
- The 2,000 FLEURS clips were previously exposed during development, so they are not a held-out test set.
- The larger NVIDIA panel and the 25-case iterative AMD panel differ in scope, and their quality results are not interchangeable.
- Medical examples in the development screen cannot establish clinical or independent quality.
- 32 successful short streams on the RTX do not establish long-stream capacity.
- Whole-card memory peaks include background services and will vary by host.
