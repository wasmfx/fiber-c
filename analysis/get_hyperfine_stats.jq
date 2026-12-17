#!/usr/bin/jq -f

# Gets p20 and p80 from the list of absolute times; ASSUMES there are 11 samples in the list.
# Also gets the median, and preserves the parameters.
.results.[] | {median: .median, p20_p80: (.times | sort | [.[2], .[8]]), parameters: .parameters}
