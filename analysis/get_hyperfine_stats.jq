#!/usr/bin/jq -f

.results.[] | {median: .median, p20_p80: (.times | sort | [.[2], .[8]]), parameters: .parameters}
