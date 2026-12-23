#!/bin/sh
# Compile the encoder. Needs clang with the wasm32 target and wasm-ld.
clang --target=wasm32 -O3 -msimd128 -ffast-math -nostdlib -fno-builtin-memset -Wl,--no-entry -Wl,--export-memory -Wl,-z,stack-size=65536 -o public/engine.wasm engine/encoder.c && ls -l public/engine.wasm
