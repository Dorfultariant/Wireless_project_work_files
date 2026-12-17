#!/usr/bin/env bash
set -euo pipefail

# Initial vars which can be overriden with ie: "DURATION=60s ./run_experiments.sh"
SIM="${SIM:-pw-wifi}"
OUT="${OUT:-experiment_results}"
DURATION="${DURATION:-10}"
RATE="${RATE:-20}"
PACKET_SIZE="${PACKET_SIZE:-1024}"
BASE_NODES="${BASE_NODES:-50}"
BASE_RADIUS="${BASE_RADIUS:-25}"
BASE_POWER="${BASE_POWER:-16}"

mkdir -p "$OUT"
# NOTE: Copiloted:
header='run;num_stas;radius_m;tx_power_dbm;packet_rate;packet_size;duration_s;packets_sent;packets_received;pdr;plr;phy_ok;phy_error;phy_error_ratio;throughput_mbps'

# Oneshot simulation run with params
run_one() {
  local experiment="$1" nodes="$2" radius="$3" power="$4" run="$5"
  local args="${SIM} --numStas=${nodes} --radius=${radius} --txPower=${power} --packetArrivalRate=${RATE} --packetSize=${PACKET_SIZE} --duration=${DURATION} --seed=1 --run=${run}"
  local output row

  if ! output=$(./waf --run "$args" 2>&1); then
    printf '%s\n' "$output" >&2
    return 1
  fi
  
  # NOTE: Copiloted:
  # Waf prints build messages. Select only the numeric, 14-field CSV row.
  row=$(printf '%s\n' "$output" | awk -F';' '
    NF == 15 && $1 ~ /^[0-9]+$/ && $2 ~ /^[0-9.]+$/ {
      print
      found++
    }
    END {if (found != 1) exit 1}
  ') || {
    printf 'Expected one 15-field result row. Output:\n%s\n' "$output" >&2
    return 1
  }

  # NOTE: Copiloted:
  printf '%s\n' "$row" >> "$OUT/${experiment}.csv"
}

# NOTE: Copiloted:
printf '%s\n' "$header" > "$OUT/sensor_count.csv"
printf '%s\n' "$header" > "$OUT/coverage.csv"
printf '%s\n' "$header" > "$OUT/transmit_power.csv"

# NOTE:This section was split to multiple bash scripts, so the simulations could be run in parallel without threading the actual simulation
# The simulation like this takes over 1.5 hours to run through, with the highest time taken with the sensor_count changes.
# Seed 1 run X 
for run in 1 2 3 4 5; do
  # Change in node amounts
  for nodes in 10 25 50 100 150 200; do
    run_one sensor_count "$nodes" "$BASE_RADIUS" "$BASE_POWER" "$run"
  done
  
  # change in coverage (distance variation between sensors-AP)
  for radius in 10 25 50 75 100; do
    run_one coverage "$BASE_NODES" "$radius" "$BASE_POWER" "$run"
  done
  
  # change in signal strength (coverage) (transmission power)
  for power in 0 5 10 15 20; do
    run_one transmit_power "$BASE_NODES" "$BASE_RADIUS" "$power" "$run"
  done
done
