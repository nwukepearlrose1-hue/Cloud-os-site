#!/usr/bin/env bash
# Measures 1 first request + 10 later requests (small, polite: 11 total). Prints the median of the later 10.
# Usage: bash tests/latency.sh https://latency-predictor.<you>.workers.dev
# Tip: leave the app idle for ~15+ minutes before running to observe a "first" request.
URL="${1:?Pass the base URL}"
BODY='{"concurrency":10,"payload_kb":100}'
times=()
for i in $(seq 1 11); do
  t=$(curl -s -o /dev/null -w "%{time_total}" -X POST "$URL/api/predict" \
        -H "Content-Type: application/json" -d "$BODY")
  ms=$(awk -v t="$t" 'BEGIN{printf "%.1f", t*1000}')
  echo "request $i: ${ms} ms"
  times+=("$ms")
  sleep 1
done
echo "first request: ${times[0]} ms"
printf '%s\n' "${times[@]:1}" | sort -n | awk '{a[NR]=$1} END{m=(NR%2)?a[(NR+1)/2]:(a[NR/2]+a[NR/2+1])/2; printf "median of later 10: %.1f ms\n", m}'
