# Reproduction

Use Linux, Python 3.12 and separate output directories. The AMD build requires a C++ toolchain, CMake, Vulkan headers/loader, glslc and drivers with cooperative-matrix support on gfx1201. Install the measurement and public data tools in a virtual environment.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r benchmarks/requirements.txt -r benchmarks/requirements-fleurs.txt
mkdir -p runs
python benchmarks/prepare_fleurs.py --fixture timing-24 --out runs/timing
python benchmarks/prepare_fleurs.py --fixture short-32 --out runs/short
```

Preparation downloads pinned FLEURS shards and validates WAV and text hashes. The first 8 and 16 entries in the short index equal the historical paced cohorts. The larger `quality-2000` and synthetic `long-32` indices are also available.

## AMD RX 9070 XT

Download the reference at [ggml-org](https://huggingface.co/ggml-org/Voxtral-Mini-4B-Realtime-2602-GGUF). Use [GGUF revision `0b0f7ac`](https://huggingface.co/ggml-org/Voxtral-Mini-4B-Realtime-2602-GGUF/tree/0b0f7ac97a2bc290053ec2339b70227c59ae6386). Compare both files to [the manifest](../models/amd-manifest.json). Set local paths and use an unused build directory.

```bash
patches/build-vulkan.sh runs/rx-build
configs/serve-rx.sh runs/rx-build/build/bin "$DECODER_GGUF" "$PROJECTOR_GGUF" 8 8047
```

The local launcher enables fair prefix scheduling, encoder batching and cache, direct F16 encoder K/V and the No-A8 interposer. It leaves power settings alone. The measured RX ran at 250 W. Choose the corresponding Vulkan device using `VOXTRAL_VULKAN_DEVICE`.

## NVIDIA RTX 5070 Ti

Install the NVIDIA serving integration using the [published model card](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120) and its pinned runtime instructions. The runtime release is [v0.2.0 at commit `06602c5`](https://huggingface.co/lspohn/Voxtral-Mini-4B-Realtime-2602-NVFP4-vLLM-SM120/tree/v0.2.0). Use SM120, FP8 E4M3 K/V, the selected context budget and model alias `voxtral`. The BF16 control reconstruction and NVIDIA-specific benchmarks are documented in the same serving release.

## Shared measurements

Run a warm-up and then a separate timed run. For NVIDIA substitute the vLLM URL and `--backend vllm`. The commands below are a compact repeatable check. The historical comparisons used the schedules in [Methodology](METHODOLOGY.md).

```bash
python benchmarks/realtime.py runs/timing/manifest.jsonl --backend llama \
  --url "ws://127.0.0.1:8047/v1/realtime?intent=transcription" --streams 8 --out runs/warmup.json
python benchmarks/realtime.py runs/timing/manifest.jsonl --backend llama \
  --url "ws://127.0.0.1:8047/v1/realtime?intent=transcription" --streams 8 --out runs/timed.json
python benchmarks/realtime.py runs/short/manifest.jsonl --backend llama \
  --url "ws://127.0.0.1:8047/v1/realtime?intent=transcription" --streams 8 --count 8 --paced --out runs/paced.json
```

Keep failed attempts in the request journal. Benchmark source additions are a portable reconstruction. Label fresh results with the actual hardware, library versions, power settings, scheduling and GPU telemetry. Compare results only within compatible workload and memory definitions.

The portable Vulkan build served the upstream Q8 reference and both selective GGUFs in a [single-clip test](../results/portable-rx-smoke.json). This checks model loading, streaming finalization and precision policy on the RX 9070 XT.
