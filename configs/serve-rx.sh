#!/usr/bin/env bash
set -euo pipefail
bin=${1:?Usage: configs/serve-rx.sh BUILD_BIN MODEL_GGUF PROJECTOR_GGUF [SLOTS] [PORT]}
model=${2:?Set the decoder GGUF path}
projector=${3:?Set the BF16 audio projector path}
slots=${4:-16}
port=${5:-8047}
[[ $slots =~ ^[1-9][0-9]*$ ]] && ((slots <= 24)) || { echo 'Slots must be in [1,24]' >&2; exit 2; }
test -r "$model" && test -r "$projector" && test -r "$bin/libvoxtral-no-a8.so"
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=4
export VOXTRAL_ENCODER_MAX_FRAMES=64 VOXTRAL_ENCODER_BATCH_MAX=8
export VOXTRAL_PREFILL_PRIORITY=1 VOXTRAL_START_CACHE=1
export VOXTRAL_ENCODER_KV_TYPE=f16 VOXTRAL_ENCODER_DIRECT_KV=1 VOXTRAL_DECODER_NO_A8=1
export VOXTRAL_ENCODER_REUSE=0 VOXTRAL_FIXED_ADA=0 VOXTRAL_DECODE_MAX_STREAMS=0
export VOXTRAL_KERNEL_TILE=-1 VOXTRAL_KERNEL_SPLIT_K=0 VOXTRAL_KERNEL_TILE_ALL=0
export LD_PRELOAD="$bin/libvoxtral-no-a8.so"
export LD_LIBRARY_PATH="$bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
device=${VOXTRAL_VULKAN_DEVICE:-Vulkan0}
exec "$bin/llama-server" -m "$model" --mmproj "$projector" --device "$device" \
  --mmproj-device "$device" --host 127.0.0.1 --port "$port" --alias voxtral -ngl 99 \
  --fit off -c "$((slots * 512))" -np "$slots" -b 1024 -ub 1024 -fa on \
  -ctk f16 -ctv f16 --temp 0 --seed 11 -t 4 -tb 4
