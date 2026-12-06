#!/usr/bin/env bash
# Runs the 10 required API test cases (5 valid, 5 invalid) and prints a table.
# Usage: bash tests/api_tests.sh https://latency-predictor.<you>.workers.dev
#        bash tests/api_tests.sh http://localhost:8787      (local, during `npx wrangler dev`)
URL="${1:?Pass the base URL, e.g. http://localhost:8787}"

run() { # id, description, expected status, body
  local id="$1" desc="$2" expected="$3" body="$4"
  local resp status
  resp=$(curl -s -w $'\n%{http_code}' -X POST "$URL/api/predict" \
           -H "Content-Type: application/json" --data-raw "$body")
  status="${resp##*$'\n'}"
  resp="${resp%$'\n'*}"
  local verdict="PASS"; [ "$status" = "$expected" ] || verdict="FAIL"
  printf '%-3s | %-22s | %-42s | exp %s | got %s | %s | %s\n' \
         "$id" "$desc" "$body" "$expected" "$status" "$verdict" "$resp"
}

echo "ID  | Case                   | Request body                               | Expected | Actual | Result | Response"
run V1 "valid low"              200 '{"concurrency":1,"payload_kb":1}'
run V2 "valid typical"          200 '{"concurrency":10,"payload_kb":100}'
run V3 "valid mid"              200 '{"concurrency":50,"payload_kb":500}'
run V4 "valid decimals"         200 '{"concurrency":75.5,"payload_kb":250.25}'
run V5 "valid high"             200 '{"concurrency":100,"payload_kb":1000}'
run I1 "missing field"          400 '{"concurrency":10}'
run I2 "wrong type (string)"    400 '{"concurrency":"ten","payload_kb":100}'
run I3 "out of range"           400 '{"concurrency":500,"payload_kb":100}'
run I4 "malformed JSON"         400 '{"concurrency":10,'
run I5 "wrong shape (array)"    400 '[10,100]'
