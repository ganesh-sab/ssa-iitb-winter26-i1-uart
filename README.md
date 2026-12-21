# Project I-1: Physical Design of a UART (Predict, Then Measure)

- **Project ID:** I-1 (Winter Semiconductor School 2026 - SSA IIT Bombay & Silicon Setu)
- **Platform:** SKY130 (sky130hd, default PDK) via Icarus Verilog and OpenROAD-flow-scripts

## Summary
End-to-end RTL-to-GDS physical design and PPA sweep of the fixed three-file AXI-Stream UART (uart.v, uart_tx.v, uart_rx.v). Week 1 establishes functional correctness across all six regression tests (F1-F6) and sets up the baseline physical-design flow at 45% core utilization and a generous 20.0 ns clock period.

## Tool Setup & Fallback Note
- Crucible openroad is unavailable for windows-x64, and the WSL2 Crucible installer timed out downloading the agreement window (IGNY-UI-003). Per the project handbook fallback guidelines, OpenROAD-flow-scripts is used for the RTL-to-GDS flow.

## How to Run RTL Regression
``bash
iverilog -o /tmp/uart_sim.vvp rtl/uart.v rtl/uart_tx.v rtl/uart_rx.v tb/uart_tb.v
vvp /tmp/uart_sim.vvp
``

## Repository Map
- rtl/ - Fixed ORFS UART Verilog source files (MIT licence headers intact; attributed in THIRD_PARTY.md)
- tb/ - Self-checking Verilog testbench (uart_tb.v)
- flow/ - OpenROAD configuration (config.mk) and timing constraints (constraint.sdc)
- predictions/ - Pre-sweep predictions (Week 2)
- results/ - RTL regression log (rtl_regression.log) and baseline flow outputs
- report/ - Final report and KLayout screenshot

## Licence & AI Disclosure
- Code, RTL, scripts, and testbenches are licensed under Apache License 2.0; documentation and figures under CC BY 4.0.
- AI coding assistance was used to draft the F1-F6 testbench and flow configuration templates; all code and logs were verified locally.

## Week-2 Sweep (4 Periods x 3 Utilizations = 12 Runs)
- **Pre-sweep predictions (committed before the sweep):** `predictions/predictions.md`
- **Raw results table:** `results/sweep_results.csv` (11/12 passed; `p1p5_u60` failed during `5_1_grt` with `[ERROR DPL-0038] Utilization greater than 100%, impossible to legalize` after reaching 103.2% utilization)
- **Reproduce all 12 runs and rebuild the CSV in one command:**
```bash
docker run --rm -v "$(pwd):/work" openroad/orfs:latest bash /work/flow/run_sweep.sh
```
