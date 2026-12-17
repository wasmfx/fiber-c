#!/usr/bin/python3

import json
import matplotlib.pyplot as plt
import numpy as np
import sys

raw_data = []
for file in sys.argv[1:]:
    if file == "-":
        print("Reading stdin")
        raw_data += json.load(sys.stdin)
    else:
        print("Reading", file)
        with open(file) as f:
            raw_data += json.load(f)

print("from json")
print(raw_data)
data = {}
data["parameter_mode"] = [x["parameters"]["style"] for x in raw_data]
data["parameter_height"] = [x["parameters"]["height"] for x in raw_data]
data["parameter_engine"] = [x["parameters"]["engine"] for x in raw_data]
data["median"] = [x["median"] for x in raw_data]
data["p20"] = [x["p20_p80"][0] for x in raw_data]
data["p80"] = [x["p20_p80"][1] for x in raw_data]
print("dict")
print(data)
data = np.array(
    [
        (
            data["parameter_mode"][i],
            data["parameter_height"][i],
            data["parameter_engine"][i],
            data["median"][i],
            data["p20"][i],
            data["p80"][i],
        )
        for i in range(len(data["parameter_mode"]))
    ],
    dtype=[
        ("parameter_mode", "U10"),
        ("parameter_height", "i4"),
        ("parameter_engine", "U10"),
        ("median", "f"),
        ("p20", "f"),
        ("p80", "f"),
    ],
)
print("np array")
print(data)

for engine in ["d8", "wasmtime", "wizard"]:
    engine_data = data[data["parameter_engine"] == engine]
    asyncify_data = engine_data[engine_data["parameter_mode"] == "asyncify"][
        ["median", "p20", "p80", "parameter_height"]
    ]
    wasmfx_data = engine_data[engine_data["parameter_mode"] == "wasmfx"][
        ["median", "p20", "p80", "parameter_height"]
    ]

    plt.xticks([1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 20])
    plt.plot(
        asyncify_data["parameter_height"],
        asyncify_data["median"],
        label="asyncify",
        marker="o",
        color="green",
    )
    plt.errorbar(
        asyncify_data["parameter_height"],
        asyncify_data["median"],
        yerr=(
            asyncify_data["median"] - asyncify_data["p20"],
            asyncify_data["p80"] - asyncify_data["median"],
        ),
        fmt="",
        capsize=5,
        color="green",
    )

    plt.plot(
        wasmfx_data["parameter_height"],
        wasmfx_data["median"],
        label="wasmfx",
        marker="s",
        color="orange",
    )
    plt.errorbar(
        wasmfx_data["parameter_height"],
        wasmfx_data["median"],
        yerr=(
            asyncify_data["median"] - asyncify_data["p20"],
            asyncify_data["p80"] - asyncify_data["median"],
        ),
        fmt="",
        capsize=5,
        color="orange",
    )

    plt.title(engine)

    plt.figtext(0.03, 0.03, "Error bars are p20-p80")

    plt.legend(["asyncify", "wasmfx"], loc="upper right")

    print(f"Writing stackdepth_{engine}.png")
    plt.savefig(f"stackdepth_{engine}.png")
    print(f"Writing stackdepth_{engine}.pdf")
    plt.savefig(f"stackdepth_{engine}.pdf", format="pdf")
    plt.clf()
