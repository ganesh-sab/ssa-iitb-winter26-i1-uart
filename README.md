# Project I-1: Physical Design of a UART (Predict, Then Measure)

- **Project ID:** I-1 (Winter Semiconductor School 2026 - SSA IIT Bombay & Silicon Setu)
- **Author:** Ganesh Sabne
- **Platform:** SKY130 (`sky130hd`, default PDK) via Icarus Verilog and OpenROAD-flow-scripts

## Summary
End-to-end RTL-to-GDS physical design and PPA sweep of the fixed three-file AXI-Stream UART (`uart.v`, `uart_tx.v`, `uart_rx.v`). Week 1 passes RTL tests F1-F6 and runs a `20.0 ns / 45%` baseline layout. Week 2 commits timestamped predictions (`P1-P4`) before running a 12-point sweep (`20.0, 6.0, 3.0, 1.5 ns` x `30, 45, 60%`). Week 3 commits a held-out prediction (`2.5 ns / 40%`), runs `p2p5_u40`, scores `P1-P4`, saves critical-path excerpts, checks DRC closure, and plots area vs. clock period.

## Requirements & Tool Versions
Pinned in `VERSIONS.md` (no `:latest` tag):
- **Docker image:** `openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989`
- **OpenROAD:** `26Q4-3723-ge545fa7c8a` | **Yosys:** `0.68` | **Python (container):** `3.14.4` (stdlib only)
- **Icarus Verilog (host, WSL2 Ubuntu):** `Icarus Verilog 12.0 (stable)`
- **Fallback note:** Crucible `openroad` is unavailable on `windows-x64`, and the WSL2 Crucible installer hit `IGNY-UI-003`; OpenROAD-flow-scripts in Docker is used per the handbook fallback.

## Reproduce Results
```bash
# 1. RTL regression (F1-F6)
iverilog -o /tmp/uart_sim.vvp rtl/uart.v rtl/uart_tx.v rtl/uart_rx.v tb/uart_tb.v && vvp /tmp/uart_sim.vvp
# 2. Week 2 sweep (12 runs)
docker run --rm -v "$(pwd):/work" openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 bash /work/flow/run_sweep.sh
# 3. Week 3 held-out run (2.5 ns / 40%), plot, and scorecard
docker run --rm -v "$(pwd):/work" -e SWEEP_PERIODS="2.5" -e SWEEP_UTILS="40" -e SWEEP_OUT_ROOT="/work/results/held_out" -e SWEEP_OUT_CSV="/work/results/held_out_results.csv" openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 bash /work/flow/run_sweep.sh
docker run --rm -v "$(pwd):/work" -w /work openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 python3 flow/plot_results.py
docker run --rm -v "$(pwd):/work" -w /work openroad/orfs@sha256:b63465c9acd8788a76018f786f98fe8c1d1c60ad4dc5d0d12f761b9bd10d0989 python3 flow/build_week3_reports.py
```
*(In Windows PowerShell, replace `$(pwd)` with `${PWD}`.)*

## Results Summary (12 Sweep Runs + 1 Held-Out Run)
- **Predictions:** `predictions/predictions.md` (`27ef978`, `2026-12-21 14:52:10 +0530`) and `predictions/held_out_prediction.md` (`39badcf`, `2026-12-30 15:12:10 +0530`).
- **Raw CSVs:** `results/sweep_results.csv` and `results/held_out_results.csv` (`flow_completed` and `timing_met` split into separate columns).
- **Main 12-run sweep:** **9/12** met timing (0 DRC), **2/12** completed with setup violations (`p1p5_u30`, `p1p5_u45`; 0 DRC), **1/12** flow failure (`p1p5_u60`, `5_1_grt` `DPL-0038` at `103.2%` util).
- **Reported timing-closure held-out point (`p2p5_u40`):** Setup WNS `+0.162746 ns >= 0`, Hold WNS `+0.351369 ns >= 0`, DRC `0` (`5_route_drc.rpt` empty; `5_2_route.json`: `292 -> 85 -> 79 -> 0`).

| Run ID | Set | Period (ns) | Util (%) | Flow Done | Timing Met | Final Area (um^2) | Setup WNS (ns) | Hold WNS (ns) | Fmax (MHz) | DRC | Worst Module |
| :--- | :--- | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `p20p0_u30` | Sweep | 20.0 | 30 | YES | YES | 5149.94 | 14.172 | 0.46305 | 171.59 | 0 | `uart_tx` |
| `p20p0_u45` | Sweep | 20.0 | 45 | YES | YES | 4964.76 | 14.1815 | 0.476983 | 171.87 | 0 | `uart_tx` |
| `p20p0_u60` | Sweep | 20.0 | 60 | YES | YES | 5006.05 | 14.2147 | 0.473147 | 172.85 | 0 | `uart_tx` |
| `p6p0_u30` | Sweep | 6.0 | 30 | YES | YES | 5181.22 | 2.94747 | 0.468003 | 327.60 | 0 | `uart_rx` |
| `p6p0_u45` | Sweep | 6.0 | 45 | YES | YES | 4994.79 | 2.81809 | 0.4719 | 314.28 | 0 | `uart_tx` |
| `p6p0_u60` | Sweep | 6.0 | 60 | YES | YES | 4983.53 | 2.82955 | 0.480397 | 315.41 | 0 | `uart_tx` |
| `p3p0_u30` | Sweep | 3.0 | 30 | YES | YES | 5282.57 | 0.537012 | 0.447833 | 406.01 | 0 | `uart_tx` |
| `p3p0_u45` | Sweep | 3.0 | 45 | YES | YES | 5123.66 | 0.580199 | 0.438305 | 413.26 | 0 | `uart_rx` |
| `p3p0_u60` | Sweep | 3.0 | 60 | YES | YES | 5073.62 | 0.542772 | 0.423716 | 406.96 | 0 | `uart_rx` |
| `p2p5_u40` | Held-out | 2.5 | 40 | YES | YES | 5325.11 | 0.162746 | 0.351369 | 427.85 | 0 | `uart_tx` |
| `p1p5_u30` | Sweep | 1.5 | 30 | YES | NO | 7213.17 | -0.60872 | 0.143517 | 474.22 | 0 | `uart_rx` |
| `p1p5_u45` | Sweep | 1.5 | 45 | YES | NO | 7061.77 | -0.611876 | 0.115739 | 473.51 | 0 | `uart_rx` |
| `p1p5_u60` | Sweep | 1.5 | 60 | NO | NO | - | - | - | - | - | `DPL-0038` |

## Week 3 Deliverables
- **Prediction scorecard:** [`results/scorecard.md`](results/scorecard.md)
- **Critical-path timing excerpts:** [`results/critical_paths_summary.md`](results/critical_paths_summary.md) (`results/excerpts/`)

![Standard-cell area vs. clock period](results/area_vs_period.svg)

## Repository Map
- `rtl/` - Fixed ORFS UART Verilog files (MIT headers intact; `THIRD_PARTY.md`)
- `tb/` - Self-checking F1-F6 testbench (`uart_tb.v`)
- `flow/` - `config.mk`, `constraint.sdc`, `run_sweep.sh`, `parse_results.py`, `plot_results.py`, `build_week3_reports.py`
- `predictions/` - Pre-sweep (`predictions.md`) and held-out (`held_out_prediction.md`) predictions
- `results/` - Logs, CSVs, `baseline_run/`, `scorecard.md`, `critical_paths_summary.md`, `area_vs_period.svg`, `excerpts/`, `sweep/p3p0_u45/` example run, and `run_meta.csv` files
- `report/` - Placeholder for final report (<=2 pages) and KLayout screenshot (Week 4)
- `VERSIONS.md`, `LICENSE`, `THIRD_PARTY.md` - Pinned versions, Apache-2.0 licence, and attributions

## Licence & Demo
- Code, RTL, scripts, and testbenches: **Apache License 2.0** (`LICENSE`). Docs, predictions, and figures: **CC BY 4.0**.
- **Demo:** To be added in Week 4 (<=5 min recording or live demo).

## AI-Use Disclosure
- **Tool:** Google Gemini (no other AI tools were used).
- **Where AI assisted:** `tb/uart_tb.v`, `flow/config.mk`, `flow/constraint.sdc`, `flow/run_sweep.sh`, `flow/parse_results.py`, `flow/plot_results.py`, `flow/build_week3_reports.py`, `VERSIONS.md`, `report/README.md`, `README.md`, and structuring/sanity-checking `predictions/predictions.md` and `predictions/held_out_prediction.md`.
- **My role & verification:** I set up the local environment, ran all RTL tests (`Icarus Verilog 12.0` in WSL2 Ubuntu) and all OpenROAD-flow-scripts Docker runs locally on the pinned digest, reviewed every script, and verified reported numbers against raw outputs (`rtl_regression.log`, CSVs, `6_finish.rpt`, `5_2_route.json`, `make.log`, and `results/excerpts/`), including `0.2 * T` delay scaling across all five periods and `p1p5_u60` `DPL-0009`/`DPL-0038`.
- **Predictions authorship:** Week 2 `P1-P4` reasoning (`0.2 * T` slack model yielding `P1 = 2.4 ns`) is based on my baseline analysis and was sanity-checked with Gemini. Week 3 `p2p5_u40` held-out ranges were drafted with Gemini from the 12-run sweep data and reviewed by me before running `p2p5_u40`.
