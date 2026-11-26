#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
work=${1:?Usage: patches/build-vulkan.sh NEW_WORK_DIRECTORY}
upstream=${VOXTRAL_LLAMA_SOURCE:-https://github.com/ggml-org/llama.cpp.git}
revision=6b9c0cfcba5ef1e86c14f0d4925578e245274d95
mkdir "$work"
work=$(cd "$work" && pwd)
src=$work/source
git init -q "$src"
git -C "$src" fetch --quiet --depth 1 "$upstream" "$revision"
git -C "$src" checkout --quiet --detach FETCH_HEAD
git -C "$src" apply --check "$repo/patches/llama-realtime.patch"
git -C "$src" apply "$repo/patches/llama-realtime.patch"
cmake -S "$src" -B "$work/build" -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=ON \
  -DGGML_VULKAN=ON -DGGML_CUDA=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_UI=OFF -DLLAMA_USE_PREBUILT_UI=OFF
cmake --build "$work/build" --target llama-server llama-quantize -j "${VOXTRAL_BUILD_JOBS:-4}"
"${CXX:-c++}" -O2 -std=c++17 -fPIC -shared "$repo/patches/decoder_no_a8.cpp" \
  -I"$src/src" -I"$src/include" -I"$src/ggml/include" -ldl \
  -o "$work/build/bin/libvoxtral-no-a8.so"
