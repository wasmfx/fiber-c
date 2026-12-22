#!/bin/bash
setarch -R taskset -c 2 /opt/wasmfx/wasmfxtime/target/release/wasmtime run --allow-precompiled -W=stack-switching $@
