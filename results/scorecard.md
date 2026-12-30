# Prediction Scorecard (Week 3) - Project I-1

- **Pre-sweep prediction commit (`P1-P4`):** `predictions/predictions.md` (`27ef978`, `2026-12-21 14:52:10 +0530`)
- **Held-out prediction commit (`p2p5_u40`):** `predictions/held_out_prediction.md` (`39badcf`, `2026-12-30 15:12:10 +0530`)
- **Week 2 12-run sweep commit:** `c4ec5de` (`2026-12-21 15:33:57 +0530`)
- **Held-out execution (`p2p5_u40`, 2.5 ns / 40%):** Run on pinned digest after `a9bccfc` (`2026-12-30 15:19:06 +0530`); saved in `results/held_out_results.csv`

## 1. Pre-Sweep Predictions (`P1-P4`) vs. Measured Results

| Prediction | What Was Predicted | Measured Evidence (CSV / Reports) | Verdict |
| :--- | :--- | :--- | :--- |
| **P1** (min passing period at 45% util; 10% target) | `2.4 ns` (`416.67 MHz`) | Held-out `p2p5_u40` (`2.5 ns / 40%`, `TIMING_MET`, `DRC=0`): `setup_wns=+0.162746 ns` -> `T_ach=2.337 ns`, `fmax=427.85 MHz` (**+2.68%** period / **-2.61%** Fmax error). Sweep `p3p0_u45`: `setup_wns=+0.580199 ns` -> `T_ach=2.420 ns`, `fmax=413.26 MHz` (**-0.82%** / **+0.82%**). Failing `p1p5_u45` (heavily buffered, `180` repair bufs): `setup_wns=-0.611876 ns` -> `T_ach=2.112 ns`, `fmax=473.51 MHz` (**+13.64%** / **-12.00%**). | **RIGHT (within 10% on passing/held-out points)**; note caveat below on `p1p5_u45` aggressive repair |
| **P2a** (stdcell area vs. clock period) | Nearly flat `20->6 ns` (`0%` to `+2%`), modest growth `+5%` to `+20%` at `3.0` and `1.5 ns` | `20->6 ns`: `+0.61%` (30%), `+0.60%` (45%), `-0.45%` (60%). `20->3.0 ns`: `+2.58%` (30%), `+3.20%` (45%), `+1.35%` (60%). `20->1.5 ns`: **`+40.06%`** (`7213.17 um^2`, 30%), **`+42.24%`** (`7061.77 um^2`, 45%), and `p1p5_u60` failed `DPL-0038` (`103.2%` util). | **PARTIALLY RIGHT** (direction and `20->6 ns` flat range right; **`1.5 ns` surge underestimated by ~2x**) |
| **P2b** (area vs. core utilization) | Mainly scales core/die area (`~15,200`, `~9,800`, `~7,600 um^2`); stdcell area changes `+/-2-5%` | `synth_cell_area=4561.88 um^2` across all runs. Measured `core_area`: `15033.2` (30%), `10983` (40% held-out), `9819.42` (45%), `7291.99` (60%). Final stdcell change `30%->60%`: `-2.79%` (`20 ns`), `-3.82%` (`6 ns`), `-3.96%` (`3 ns`). | **RIGHT** |
| **P3** (worst setup path owner at tightest period) | `uart_tx` (noting `uart_rx` as close contender); 19-bit `prescale_reg` carry-chain logic | First failing runs (`1.5 ns`): `p1p5_u30` = **`uart_rx`** (`prescale_reg[9]` -> `prescale_reg[15]`, `-0.60872 ns`); `p1p5_u45` = **`uart_rx`** (`prescale_reg[9]` -> `prescale_reg[17]`, `-0.611876 ns`). Tightest passing held-out `p2p5_u40` = **`uart_tx`** (`bit_cnt[0]` -> `prescale_reg[13]`, `+0.162746 ns`). | **WRONG on module owner at 1.5 ns (`uart_rx`, not `uart_tx`)**; **RIGHT on logic type (`prescale_reg` carry chain)** |
| **P4** (hold fixing at tightest period) | `No` (`0` dedicated hold buffers) | All 12 completed runs (including `p1p5_u30`, `p1p5_u45`, `p2p5_u40`) report `hold_buffer_cts=0`, `hold_buffer_grt=0`, and positive `hold_wns` (`+0.115739 ns` worst at `p1p5_u45`, `+0.351369 ns` at `p2p5_u40`). Note: `timing_repair_buffers` rose to `180-182` at `1.5 ns` for setup/slew/cap, separate from hold fixing. | **RIGHT** |

### Important Nuances on `P1`
- The `P1` derivation (`2.4 ns`) assumed baseline-like light resizing and used `0.2 * T` scaling on the baseline I/O-to-register path (`prescale[0] -> prescale_reg[13]`). At `3.0 ns`, `2.5 ns`, and `1.5 ns`, the critical path moved to **internal reg-to-reg** paths.
- No sweep point was placed strictly between `2.5 ns` and `1.5 ns`, so `T_ach` values above come from OpenSTA slack (`T - setup_wns`). Under light repair (`p3p0_u45`, `p2p5_u40`), error is `< 2.7%` (meets the `10%` target). Under aggressive setup repair at `1.5 ns`, OpenROAD cut `T_ach` to `2.112 ns` (`473.51 MHz`, `+12-14%` away from `P1`) at the cost of `+42.2%` cell area and `180` timing-repair buffers.

## 2. Held-Out Point (`p2p5_u40`, 2.5 ns / 40%) Specific Predictions

| Metric | Predicted (`predictions/held_out_prediction.md`) | Measured (`results/held_out_results.csv`) | Verdict |
| :--- | :--- | :--- | :--- |
| Flow & Timing / DRC | `YES / YES` (`TIMING_MET`), `drc_count=0` | `YES / YES` (`TIMING_MET`), `drc_count=0` | **RIGHT** |
| Setup WNS | `+0.02 ns` to `+0.20 ns` | `+0.162746 ns` (`setup_tns=0`, `427.85 MHz`) | **RIGHT** |
| Hold WNS & Hold Buffers | `+0.35 ns` to `+0.46 ns`, `0` hold buffers | `+0.351369 ns`, `hold_buffer_cts=0`, `hold_buffer_grt=0` | **RIGHT** |
| Core Area / Die Area | `11,000-11,450 um^2` / `12,200-12,700 um^2` | `10,983 um^2` (`-0.15%` below lower bound) / `12,274.4 um^2` | **PARTIALLY RIGHT (core 17 um^2 low; die exact)** |
| Final Stdcell Area / Util | `5,150-5,600 um^2` / `46%-51%` | `5,325.11 um^2` / `48.48%` | **RIGHT** |
| Buffering | `0-3` setup bufs, `58-90` repair bufs | `0` setup bufs, `72` `timing_repair_buffers` | **RIGHT** |
| Worst Setup Path Module | `uart_rx` (`uart_tx` close contender) | `uart_tx` (`bit_cnt[0]` -> `prescale_reg[13]`) | **WRONG (module flip)** |

## 3. DRC & Timing Closure Check on Reported Point (`p2p5_u40`)
- **Setup WNS:** `+0.162746 ns >= 0` (`setup_tns = 0`, `results/held_out_results.csv`, `6_finish.rpt`)
- **Hold WNS:** `+0.351369 ns >= 0` (`results/held_out_results.csv`, `6_report.json`)
- **DRC errors:** `0` (`5_route_drc.rpt` is empty; `5_2_route.json`: `detailedroute__route__drc_errors=0, detailedroute__route__drc_errors__iter:0=292, detailedroute__route__drc_errors__iter:1=85, detailedroute__route__drc_errors__iter:2=79, detailedroute__route__drc_errors__iter:3=0`)
- **External delay check:** `0.50    0.50 ^ input external delay` (`= 0.2 * 2.5 ns`, verified in `results/held_out/p2p5_u40/reports/6_finish.rpt`)
