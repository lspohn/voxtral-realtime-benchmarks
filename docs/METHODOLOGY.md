# Methodology

## Keep the workloads distinct

| Workload | Inputs and schedule | Measurement |
|---|---|---|
| Matched throughput | Same 24 public FLEURS clips on both platforms. Eight active clients, sent without real-time pacing. Three AMD and six historical NVIDIA repetitions. | Median input audio seconds processed per wall second. |
| Matched finalization | Identical public 10–16 s FLEURS inputs, three paced cohorts at each level and platform. Eight or 16 simultaneous sessions. | P95 across completed requests. |
| AMD quantization | On the RX, an unpaced 16-clip task and a separate 48-request paced wave of 20–30 s calls. Each of 16 workers opens three successive sessions. Initial starts 37 ms apart, following requests 150 ms after completion. | Full-card VRAM peak, throughput and finalization. One full trial per recipe in the final comparison. |
| AMD rolling capacity | Three short sessions per worker and per repeated workload rotation, with a new call after completion. The selected clip subset differs by concurrency. | P95 and completed count at 16, 20 and 24 workers. |
| NVIDIA quality | 2,000 previously evaluated FLEURS recordings, 1,000 per language, DE and EN. Four weight/cache configurations on the same clips. | WER by language; reused development inputs. |
| AMD development gate | 25 exposed cases, 568 reference words, including four internal comparison cases. | Completeness; empty output; Cyrillic on German inputs; no normalized change on the four comparison cases; at most 59 word errors. Aggregates only for this gate. |

Warm up before timing. Use a fresh server per recipe. The matched comparison reuses existing historical NVIDIA data. RX measurements were made with a 250 W power cap and background GPU services loaded. Different serving runtimes, weight/activation formats, cache and allocation policies qualify the interpretation.

**Finalization** is final text arrival minus nominal audio end, measured against the actual client audio-start clock. It includes sender scheduling lateness. This measures the delay to usable final text. Acoustic alignment would be required to estimate word lag. Require a successful final event for throughput and report incomplete or timed-out requests separately.

**Memory** is reported with its scope. AMD uses peak total card allocation, sampled during the full run. The NVIDIA 8.43 → 5.52 GiB result is model-loading allocation on its own reference, measured separately. Report baseline card memory, workload peak and model-load metrics with different column names.

**Limitations** include exposed quality cases, small run counts, heterogeneous runtime choices and closed-loop arrival patterns. A workload that waits for each response before starting the next session can hide overload under a fixed arrival rate. These experiments do not establish production or clinical readiness.

The fixture manifests contain FLEURS source rows, source revisions and checksums. The local preparation tool checks audio and reference text before producing a usable manifest. [Source dataset and attribution](https://huggingface.co/datasets/google/fleurs).
