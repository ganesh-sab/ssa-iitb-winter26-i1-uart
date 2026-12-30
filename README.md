# Project I-1: Physical Design of a UART (Predict, Then Measure)

- **Project ID:** I-1 (Winter Semiconductor School 2026 - SSA IIT Bombay & Silicon Setu)
- **Author:** Ganesh Sabne
- **Platform:** SKY130 (`sky130hd`, default PDK) via Icarus Verilog and OpenROAD-flow-scripts

## Summary
End-to-end RTL-to-GDS physical design and PPA sweep of the fixed three-file AXI-Stream UART (`uart.v`, `uart_tx.v`, `uart_rx.v`). Week 1 establishes functional correctness across all six regression tests (F1-F6) and runs a baseline physical-design flow at `45%` core utilization and `20.0 ns` clock period. Week 2 commits pre-sweep predictions (`P1-P4`) before running a 12-point sweep (`20.0, 6.0, 3.0, 1.5 ns` x `30, 45, 60%`). Week 3 evaluates the held-out point (`2.5 ns / 40%`), scores predictions against measurements, saves critical-path excerpts, and plots area vs. clock period.

## Requirements & Tool Versions
All container versions are pinned in `VERSIONS.md` (no `:latest` tag):
- **Docker image:** `openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989`
- **OpenROAD:** `26Q4-3723-ge545fa7c8a`
- **Yosys:** `0.68`
- **Python (container):** `3.14.4`
- **Tool Setup & Fallback Note:** Crucible `openroad` is unavailable for `windows-x64`, and the WSL2 Crucible installer timed out downloading the agreement window (`IGNY-UI-003`). Per the project handbook fallback guidelines, OpenROAD-flow-scripts in Docker is used for the RTL-to-GDS flow.

## Reproduce Results

**RTL regression (F1-F6):**
```bash
iverilog -o /tmp/uart_sim.vvp rtl/uart.v rtl/uart_tx.v rtl/uart_rx.v tb/uart_tb.v
vvp /tmp/uart_sim.vvp
```

**Week 2 sweep (all 12 runs, pinned digest) and CSV regeneration:**
```bash
docker run --rm -v "$(pwd):/work" openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 bash /work/flow/run_sweep.sh
```
*(In Windows PowerShell, replace `$(pwd)` with `${PWD}`.)*

**Held-out point (`2.5 ns / 40%`, run only after `predictions/held_out_prediction.md` is committed):**
```bash
docker run --rm -v "$(pwd):/work" -e SWEEP_PERIODS="2.5" -e SWEEP_UTILS="40" -e SWEEP_OUT_ROOT="/work/results/held_out" -e SWEEP_OUT_CSV="/work/results/held_out_results.csv" openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 bash /work/flow/run_sweep.sh
```

## Results Summary (Week 2 Sweep: 12 Runs)
- **Pre-sweep predictions (`P1-P4`):** `predictions/predictions.md` (commit `27ef978`, `2026-12-21 14:52:10 +0530`)
- **Held-out prediction (`2.5 ns / 40%`):** `predictions/held_out_prediction.md` (committed before running `p2p5_u40`)
- **Raw sweep table:** `results/sweep_results.csv` (`flow_completed` and `timing_met` are tracked in separate columns)
- **Breakdown across the 12 runs:**
  - **9 / 12** completed flow and met timing (`flow_completed=YES`, `timing_met=YES`: `20.0`, `6.0`, and `3.0 ns` at `30%, 45%, 60%`; all `0` DRC errors)
  - **2 / 12** completed flow with setup timing violations (`flow_completed=YES`, `timing_met=NO`: `p1p5_u30` setup WNS `-0.60872 ns`, `p1p5_u45` setup WNS `-0.611876 ns`; both `drc_count=0`)
  - **1 / 12** flow failure (`flow_completed=NO`, `timing_met=NO`: `p1p5_u60` failed during `5_1_grt` with `[ERROR DPL-0038] Utilization greater than 100%, impossible to legalize`)

## Repository Map
- `rtl/` - Fixed ORFS UART Verilog source files (MIT licence headers intact; attributed in `THIRD_PARTY.md`)
- `tb/` - Self-checking Verilog testbench (`uart_tb.v`)
- `flow/` - OpenROAD configuration (`config.mk`), timing constraints (`constraint.sdc`), sweep runner (`run_sweep.sh`), and parser (`parse_results.py`)
- `predictions/` - Pre-sweep predictions (`predictions.md`, Week 2) and held-out prediction (`held_out_prediction.md`, Week 3)
- `results/` - RTL regression log (`rtl_regression.log`), `baseline_run/`, `sweep_results.csv`, critical-path/error excerpts (`excerpts/`), and one complete example sweep run (`sweep/p3p0_u45/` with `run_meta.csv`); redundant generated sweep folders are `.gitignore`d to keep the repository lightweight
- `report/` - Placeholder for the final report (<=2 pages) and KLayout screenshot (Week 4)
- `VERSIONS.md` - Pinned Docker digest and tool version record
- `LICENSE` / `THIRD_PARTY.md` - Apache-2.0 licence and third-party attributions

## Licence
- Code, RTL, scripts, and testbenches are licensed under Apache License 2.0 (`LICENSE`).
- Documentation, predictions, and figures are licensed under Creative Commons Attribution 4.0 (CC BY 4.0).

## Demo
- To be added in Week 4 (recording <= 5 minutes or live demo note).

## AI-Use Disclosure
- **Tool:** Google Gemini (no other AI tools were used).
- **Where AI assisted:**
  - `tb/uart_tb.v` - initial F1-F6 self-checking testbench draft.
  - `flow/config.mk`, `flow/constraint.sdc` - initial OpenROAD configuration and SDC templates.
  - `flow/run_sweep.sh`, `flow/parse_results.py` - sweep runner and CSV parser templates (including splitting `flow_completed` and `timing_met`).
  - `VERSIONS.md`, `report/README.md`, `README.md` - formatting, pinned-version documentation, and cleanup updates.
  - `predictions/predictions.md`, `predictions/held_out_prediction.md` - sanity-checking and structuring the pre-sweep and held-out prediction notes.
- **My role & verification:** I set up the local environment, ran all RTL simulations (`Icarus Verilog 12.0` in WSL2 Ubuntu) and all OpenROAD-flow-scripts Docker runs locally on the pinned image digest, reviewed every script before committing, and verified all reported numbers against raw tool outputs (`results/rtl_regression.log`, `results/sweep_results.csv`, `6_finish.rpt`, `make.log`, and `results/excerpts/`). This included confirming `0.2 * T` external delay scaling across all four periods and checking the `[INFO DPL-0009]` (`103.2%`) / `[ERROR DPL-0038]` failure log on `p1p5_u60`.
- **Predictions authorship:** Adjust this sentence only if needed to match your exact process: the Week 2 `P1-P4` reasoning (`0.2 * T` slack model yielding `P1 = 2.4 ns`) reflects my baseline analysis checked with Gemini, and the Week 3 `p2p5_u40` held-out ranges were drafted and reviewed with Gemini against the 12-run sweep data before running the held-out point.
