# Results

The [summary CSV](../results/summary.csv) reports the matched public tasks and the separate AMD weight comparison. [Run-level aggregates](../results/matched-abridged.json) retain the unpaced repetitions and per-cohort AMD P95s. The [methodology](METHODOLOGY.md) defines the schedules and measurement scopes.

## Paired AMD changes

| Change | Finding |
|---|---|
| Encoder workspace reserve from 400 to 64 frames | 1.31 GiB less persistent state at 16 sessions by accounting, with the attention window retained. |
| Ready-stream encoder batching and start-prefix priority | P95 improved from 5.93 to 1.72 s in one earlier matched 16-stream screen. This also addressed observed start-prefix starvation. |
| Fixed synthetic encoder start cache | In two earlier session-turnover pairs, P95 changed from 3.87/3.70 s to 2.19/2.20 s. |
| Direct F16 encoder K/V reads with stabilized decoder precision | Eight-client unpaced median 12.847 → 13.307 audio-s/s. Sixteen-client P95 1.616 → 1.498 s. One server per arm at each capacity. |
| Decoder projection tiling | About 14–15% improvement in selected projections and 4% in the fixed decoder replay. No repeatable call latency or capacity gain. |
| Q8 K/V | Little decoder memory benefit at short contexts. The encoder-cache recipe failed the development quality gate. |
| Graph/Ada cache and ready-row scheduling candidates | No consistent end-to-end gain in the tested configurations. |

These outcomes use different experiment controls. The percentages should not be added. The proposed baseline combines the qualified encoder changes and decoder precision policy while leaving decoder kernel overrides disabled.

## AMD rolling capacity

| Concurrent workers | Q8 reference P95 | Narrow-kernel candidate P95 | Completed per arm |
|---:|---:|---:|---:|
| 16 | 2.138 s | 2.209 s | 96/96 |
| 20 | 3.314 s | 3.850 s | 120/120 |
| 24 | 5.629 s | 5.431 s | 144/144 |

One 80–90 s closed-loop wave per arm/level, with concurrent background GPU services. Compare each pair within a level. Twenty-four workers completed their requests with higher tail delay. Sustained capacity needs a longer, independently scheduled load test.

## Quantization and quality

The AMD Up-Q4/Gate-Q6 recipe passed three checks on the development set. Adding Down-Q6 produced an empty German transcript and did not proceed to performance testing. Another quantization family produced mixed-script output despite competitive aggregate word-error counts. [Weights and release options](AMD-GGUF.md).

The NVIDIA matched quality comparison changed German WER from **4.987% to 5.143%** and English WER from **5.165% to 5.006%** from BF16/BF16 K/V to NVFP4/FP8 K/V. Its larger, exposed FLEURS panel and the AMD iterative gate have different roles. Extended NVIDIA recipes and run summaries accompany the [checkpoint](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120).
