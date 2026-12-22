#!/bin/bash
setarch -R taskset -c 2 /opt/wasmfx/v8/v8/out/x64.release/d8 --experimental-wasm-wasmfx load.mjs -- $@
