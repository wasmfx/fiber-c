#!/bin/bash

HEIGHTS=1,2,3,4,5,7,9,11,13,15,17,19,20
# HEIGHTS=1,2 # test options

datafile=bench_results/results/treesum_wizard_wasmfx_sweep.json
hyperfine --warmup 1 --runs 11 -L engine wizard -L style wasmfx -L height $HEIGHTS "scripts/wizard.sh out/treesum_wasmfx.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

datafile=bench_results/results/treesum_wizard_asyncify_sweep.json
hyperfine --warmup 1 --runs 11 -L engine wizard -L style asyncify -L height $HEIGHTS "scripts/wizard.sh out/treesum_asyncify.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

datafile=bench_results/results/treesum_wasmtime_wasmfx_sweep.json
hyperfine --warmup 1 --runs 11 -L engine wasmtime -L style wasmfx -L height $HEIGHTS "scripts/wasmtime.sh out/treesum_wasmfx.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

datafile=bench_results/results/treesum_wasmtime_asyncify_sweep.json
hyperfine --warmup 1 --runs 11 -L engine wasmtime -L style asyncify -L height $HEIGHTS "scripts/wasmtime.sh out/treesum_asyncify.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

datafile=bench_results/results/treesum_d8_wasmfx_sweep.json
hyperfine --warmup 1 --runs 11 -L engine d8 -L style wasmfx -L height $HEIGHTS "scripts/d8.sh out/treesum_wasmfx.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

datafile=bench_results/results/treesum_d8_asyncify_sweep.json
hyperfine --warmup 1 --runs 11 -L engine d8 -L style asyncify -L height $HEIGHTS "scripts/d8.sh out/treesum_asyncify.wasm {height}" --export-json $datafile
analysis/get_hyperfine_stats.jq $datafile > ${datafile%.json}-quantiles.json

jq . -s bench_results/results/*quantiles*.json | analysis/plot_stackdepth_json.py -
