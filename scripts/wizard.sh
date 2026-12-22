#!/bin/bash
setarch -R taskset -c 2 /opt/wasmfx/wizard-engine/bin/wizeng.x86-64-linux --ext:stack-switching --mode=dyn $@
