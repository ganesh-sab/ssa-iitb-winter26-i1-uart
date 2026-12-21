# Pre-Sweep Predictions (P1 to P4) - Project I-1

- **Date:** 2026-12-21
- **Platform / PDK:** SKY130 (sky130hd) via OpenROAD-flow-scripts Docker
- **Time Unit:** 1ns (verified from results/baseline_run/logs/2_1_floorplan.json)
- **Baseline Run (20.0 ns, 45% target util):**
  - Setup WNS = +14.1815 ns, Hold WNS = +0.476983 ns, Clock skew = 0.00907 ns
  - Synth stdcell = 529 cells (4561.88 um^2), Final stdcell = 696 cells (4964.76 um^2), Core = 9819.42 um^2, Die = 10958.9 um^2 (50.56% util)
  - Wirelength = 10420 um, DRC errors = 0, Hold buffers = 0, Setup buffers = 0, Timing repair buffers = 45

## Sweep Matrix (4 x 3 = 12 Runs)
- **Clock periods (ns):** 20.0, 6.0, 3.0, 1.5
- **Core utilizations (%):** 30, 45, 60
- **Planned held-out point (Week 3, NOT executed yet):** 2.5 ns at 40% utilization

## P1: Smallest Passing Clock Period at 45% Utilization
- **Prediction:** 2.4 ns (~417 MHz)
- **Reasoning:** Baseline setup WNS is 14.1815 ns at 20.0 ns with 4.00 ns input external delay (0.2 * T). Subtracting the 4.00 ns external delay leaves ~1.82 ns of internal + setup delay on the baseline worst path (prescale[0] -> uart_tx_inst.prescale_reg[13]). With input delay scaling as 0.2 * T, that unoptimized path hits 0 slack near 1.82 / 0.8 = 2.27 ns. At tighter periods, resizer upsizing can trim some of that _1-cell delay, while internal 19-bit prescale_reg reg-to-reg logic (comparator/decrementer) and routing congestion can push the floor slightly up; 2.4 ns sits right at that crossover.

## P2: Final Design Area vs. Period and Utilization
- **vs. Clock Period:** Standard-cell area stays nearly flat from 20.0 ns to 6.0 ns (~0% to +2%), then grows modestly at 3.0 ns and 1.5 ns (roughly +5% to +20%) due to gate upsizing and setup buffering on the prescale carry chain.
- **vs. Core Utilization:** Changing utilization mainly changes die and core area (approx. ~15,200 um^2 core at 30%, ~9,800 um^2 at 45%, ~7,600 um^2 at 60%, scaling as synth_area / target_util). Standard-cell area changes only slightly (roughly +/-2% to 5%) due to tap-cell count scaling with core rows and minor buffering/routing overhead at denser 60% placement.

## P3: Worst Setup Path Owner at Tightest Period
- **Module:** uart_tx (note: uart_rx shares identical 19-bit prescale arithmetic and is a close contender)
- **Logic Type:** 19-bit prescale load/subtractor carry-chain arithmetic ((prescale << 3) - 1) from prescale input (or prescale_reg > 0 comparator / decrementer) into prescale_reg.

## P4: Hold Fixing at Tightest Period
- **Prediction:** No (0 dedicated hold buffers)
- **Reasoning:** On this small 79-FF design, CTS clock skew is only 0.009 ns and the shortest min path (uart_tx_inst.prescale_reg[7] self-loop) has +0.48 ns of hold slack. Even with tighter setup optimization, hold fixing should not need to insert hold buffers (note that slew/cap timing_repair_buffer cells are separate from hold-fixing buffers).
