#!/usr/bin/env python3
"""
Run fiber-c benchmarks, generating JSON and CSV result data files.

Will build the .wasm files, generate "run scripts" for each benchmark mode, and
then invoke the measurement harness in all selected combinations.

Also generates run_info/ which summarizes compiler and engine versions and
command-line options used for each.

Usage:  `analysis/bench.py --help`
        `analysis/bench.py` # runs all benchmarks on all engines by default
        `analysis/bench.py --benchmarks sieve1 itersum --engines d8 wasmtime -o results_dir`
            # runs selected benchmarks and engines, saves results to `bench_results/results_dir`
"""

import argparse
import yaml
import os
import subprocess
import json

config = yaml.safe_load(open("config.yml"))

all_benchmarks = config["BENCHMARKS_FIBER_C"]
switch_benchmarks = config["BENCHMARKS_FIBER_C_SWITCH"]

all_engines = config["ENGINES"]

# Runs per trial to get some statistical data. Odd to ensure the median is one of the values.
runs_per_trial = 11


def disabled(engine, benchmark, style):
    if engine == "spidermonkey" and benchmark == "c10m":
        return True
    return False


def generate_scripts():
    subprocess.check_call(["analysis/build.py"])


def run_benchmarks(benchmarks, engines, styles, filename, path, show_output=False):
    subprocess.check_call(
        [
            "hyperfine",
            "--warmup",
            "1",
            "--runs",
            str(runs_per_trial),
            "--export-json",
            f"bench_results/{path}/{filename}.json",
            "--export-csv",
            f"bench_results/{path}/{filename}.csv",
            "-L",
            "benchmark",
            ",".join(benchmarks),
            "-L",
            "engine",
            ",".join(engines),
            "-L",
            "style",
            ",".join(styles),
            "run-scripts/{benchmark}_{engine}_{style}.sh",
        ]
        + (["--show-output"] if show_output else [])
    )


def get_binary_sizes(benchmarks, filename, path):
    data = []
    for benchmark in benchmarks:
        wasmfx_size = os.path.getsize(f"out/{benchmark}_wasmfx.stripped.wasm")
        asyncify_size = os.path.getsize(f"out/{benchmark}_asyncify.stripped.wasm")
        entry = {
            "benchmark": benchmark,
            "wasmfx": wasmfx_size,
            "asyncify": asyncify_size,
        }
        data.append(entry)
    with open(f"bench_results/{path}/{filename}.json", "w") as f:
        json.dump(data, f)


def get_run_info(out_dir):
    subprocess.check_call(["python3", "run_info/compiler_info.py", out_dir])
    subprocess.check_call(["python3", "run_info/engine_info.py", out_dir])
    subprocess.check_call(["python3", "run_info/param_info.py", out_dir])


def run_suite(args):
    path = args.output
    benchmarks_to_run = args.benchmarks

    # make nice output directories
    os.makedirs(f"bench_results/{path}", exist_ok=True)
    os.makedirs(f"bench_results/{path}/charts/absolute_benchmarks", exist_ok=True)
    os.makedirs(f"bench_results/{path}/charts/absolute_engines", exist_ok=True)
    os.makedirs(f"bench_results/{path}/charts/relative", exist_ok=True)

    # generate the benchmarking scripts
    generate_scripts()

    # compile the wasm binaries for each benchmark (the buildscript does this for both switch and non-switch benchmarks in the same call)
    for benchmark in benchmarks_to_run:
        subprocess.check_call(["make", benchmark])

    # if running switch experiments, update benchmarks to include switch versions of the selected benchmarks
    #    e.g. if user selects "itersum", also add "itersum_switch"
    if args.switch:
        benchmarks_to_run = list(
            zip([b + "_switch" for b in benchmarks_to_run], benchmarks_to_run)
        )
        benchmarks_to_run = list(sum(benchmarks_to_run, ()))  # flatten list of tuples

    # get binary size data
    get_binary_sizes(benchmarks_to_run, "binary_sizes", path)

    # make binary size chart
    subprocess.check_call(
        [
            "analysis/plot_binary_sizes.py",
            f"bench_results/{path}/binary_sizes.json",
            "--benchmarks",
            *benchmarks_to_run,
            "-o",
            f"bench_results/{path}/charts",
        ]
    )

    if args.run:
        # run benchmarks to obtain runtime data
        for benchmark in benchmarks_to_run:
            for engine in args.engines:
                for style in ["asyncify", "wasmfx"]:
                    if not disabled(engine, benchmark, style):
                        run_benchmarks(
                            [benchmark],
                            [engine],
                            [style],
                            f"results_{benchmark}_{engine}_{style}",
                            path,
                            show_output=args.show_output,
                        )
        subprocess.check_call(["rm bench_results/results/*quantiles*.json"], shell=True)
        subprocess.check_call(["analysis/sweep_treesum.sh"])

    # get information about the compiler, engines, and args used for this run
    get_run_info(f"bench_results/{path}")

    # make runtime charts
    subprocess.check_call(
        [
            "analysis/plot_benchmarks.py",
            f"bench_results/{path}",
            "--benchmarks",
            *benchmarks_to_run,
            "--engines",
            *args.engines,
            "-o",
            f"bench_results/{path}/charts",
        ]
    )

    # Make extra charts for switch benchmarks
    if args.switch:
        # Put the extra charts in this directory
        os.makedirs(f"bench_results/{path}/charts/switch", exist_ok=True)
        # Run the switch-specific chart script on the wasmfx result file only
        subprocess.check_call(
            [
                "analysis/plot_benchmarks_switch.py",
                f"bench_results/{path}/results_wasmfx.json",
                "--benchmarks",
                *benchmarks_to_run,
                "--engines",
                *args.engines,
                "-o",
                f"bench_results/{path}/charts/switch",
            ]
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--benchmarks",
        nargs="*",
        help="List of benchmarks to run (sieve, itersum, treesum)",
        default=all_benchmarks,
    )
    parser.add_argument(
        "--engines",
        nargs="*",
        help="List of engines to run (d8, wasmtime, wizard)",
        default=all_engines,
    )
    parser.add_argument(
        "--switch",
        help="Run switch experiments as well (benchmarks must have a switch counterpart, e.g. itersum and itersum_switch)",
        default=False,
        action="store_true",
    )
    parser.add_argument(
        "--output",
        "-o",
        help="Subdirectory to save results to. Default is `results`, e.g. bench_results/results",
        default="results",
    )
    parser.add_argument(
        "--show-output",
        help="Ask hyperfine to --show-output, which helps for debugging",
        action="store_true",
    )
    parser.add_argument(
        "--run",
        type=bool,
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Do run the benchmarks; if false, just gather other info and plot existing data.",
    )
    args = parser.parse_args()

    # Some input validation
    if args.switch:
        if not set(args.benchmarks).issubset(set(switch_benchmarks)):
            raise ValueError(
                f"Error: invalid switch benchmark name(s). Valid options are: {', '.join(switch_benchmarks)}"
            )
        if not set(args.engines).issubset(set(["d8", "wizard", "wasmtime"])):
            raise ValueError(
                f"Error: invalid engine name(s). Valid options are: d8, wizard, wasmtime"
            )
    else:
        if not set(args.benchmarks).issubset(set(all_benchmarks)):
            raise ValueError(
                "Error: invalid benchmark names "
                f"{' '.join(set(args.benchmarks) - set(all_benchmarks))}"
                f". Valid options are: {', '.join(all_benchmarks)}"
            )
    if not set(args.engines).issubset(set(all_engines)):
        raise ValueError(
            f"Error: invalid engine name(s). Valid options are: {', '.join(all_engines)}"
        )

    run_suite(args)


if __name__ == "__main__":
    main()
