#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -uo pipefail

PERIODS=(${SWEEP_PERIODS:-20.0 6.0 3.0 1.5})
UTILS=(${SWEEP_UTILS:-30 45 60})

WORK_DIR="/work"
ORFS_FLOW="/OpenROAD-flow-scripts/flow"
OUT_ROOT="${SWEEP_OUT_ROOT:-${WORK_DIR}/results/sweep}"
OUT_CSV="${SWEEP_OUT_CSV:-${WORK_DIR}/results/sweep_results.csv}"
META_CSV="${OUT_ROOT}/run_meta.csv"

source /OpenROAD-flow-scripts/env.sh
cd "${ORFS_FLOW}"

mkdir -p designs/src/uart designs/sky130hd/uart "${OUT_ROOT}"
cp "${WORK_DIR}"/rtl/*.v designs/src/uart/
cp "${WORK_DIR}"/flow/config.mk "${WORK_DIR}"/flow/constraint.sdc designs/sky130hd/uart/

echo "run_id,period,utilization,exit_code,wall_clock_sec,fail_reason" > "${META_CSV}"

for p in "${PERIODS[@]}"; do
  for u in "${UTILS[@]}"; do
    p_tag="${p//./p}"
    run_id="p${p_tag}_u${u}"
    run_out="${OUT_ROOT}/${run_id}"
    echo "========================================"
    echo "Starting ${run_id} (period=${p} ns, util=${u}%)"
    echo "========================================"

    rm -rf "logs/sky130hd/uart/${run_id}" "reports/sky130hd/uart/${run_id}" "results/sky130hd/uart/${run_id}"
    rm -rf "${run_out}"
    mkdir -p "${run_out}/logs" "${run_out}/reports"

    start_ts=$(date +%s)
    export CLK_PERIOD="${p}"
    make -j1 DESIGN_CONFIG=./designs/sky130hd/uart/config.mk CLK_PERIOD="${p}" CORE_UTILIZATION="${u}" FLOW_VARIANT="${run_id}" > "${run_out}/make.log" 2>&1
    rc=$?
    end_ts=$(date +%s)
    elapsed=$((end_ts - start_ts))

    if [ -d "logs/sky130hd/uart/${run_id}" ]; then
      cp -r "logs/sky130hd/uart/${run_id}/"* "${run_out}/logs/" 2>/dev/null || true
    fi
    if [ -d "reports/sky130hd/uart/${run_id}" ]; then
      find "reports/sky130hd/uart/${run_id}" -maxdepth 1 -type f \( -name "*.rpt" -o -name "*.txt" -o -name "*.log" \) -exec cp {} "${run_out}/reports/" \;
    fi

    fail_reason=""
    if [ "${rc}" -ne 0 ]; then
      fail_reason=$(grep -E "\[ERROR " "${run_out}/make.log" | tail -n 1 | tr -d "\r," | tr "\"" " " | cut -c1-120 || true)
      if [ -z "${fail_reason}" ]; then
        fail_reason=$(tail -n 1 "${run_out}/make.log" | tr -d "\r," | tr "\"" " " | cut -c1-120 || true)
      fi
      echo "FLOW FAILED ${run_id} (rc=${rc}, ${elapsed}s): ${fail_reason}"
    else
      echo "FLOW COMPLETED ${run_id} (${elapsed}s) -- see CSV timing_met for slack pass/fail"
    fi

    echo "${run_id},${p},${u},${rc},${elapsed},\"${fail_reason}\"" >> "${META_CSV}"
  done
done

python3 "${WORK_DIR}/flow/parse_results.py" "${META_CSV}" "${OUT_ROOT}" "${OUT_CSV}"
echo "Done. Results written to ${OUT_CSV}"
